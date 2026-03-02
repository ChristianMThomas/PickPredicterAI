"""
SportPredictor — loads a trained LogisticRegression model from S3 at startup.
Falls back to a home-advantage heuristic if the model is unavailable, so the
service stays up before the model has been trained.
"""

import io
import logging
import os
from typing import Optional

import joblib

logger = logging.getLogger(__name__)

# Feature order must match train.py
FEATURES = ["home_win_rate", "away_win_rate", "home_avg_score", "away_avg_score"]


class SportPredictor:
    def __init__(self):
        self._model = None
        self._load_from_s3()

    def _load_from_s3(self):
        bucket = os.environ.get("AWS_S3_BUCKET", "pick-predict-ai-assets")
        key = "models/predictor.pkl"
        try:
            import boto3
            s3 = boto3.client("s3")
            buf = io.BytesIO()
            s3.download_fileobj(bucket, key, buf)
            buf.seek(0)
            self._model = joblib.load(buf)
            logger.info("Loaded ML model from s3://%s/%s", bucket, key)
        except Exception as exc:
            logger.warning(
                "Could not load model from S3 (%s). Using home-advantage heuristic.", exc
            )
            self._model = None

    def predict(
        self,
        home_win_rate: Optional[float],
        away_win_rate: Optional[float],
        home_avg_score: Optional[float],
        away_avg_score: Optional[float],
    ) -> tuple[str, float]:
        """
        Returns (predicted_winner, confidence) where predicted_winner is 'home' or 'away'.
        """
        if self._model is not None:
            try:
                X = [[
                    home_win_rate or 0.5,
                    away_win_rate or 0.5,
                    home_avg_score or 0.0,
                    away_avg_score or 0.0,
                ]]
                proba = self._model.predict_proba(X)[0]
                # Class 0 = away, class 1 = home (set during training)
                home_prob = float(proba[1])
                if home_prob >= 0.5:
                    return "home", home_prob
                else:
                    return "away", float(proba[0])
            except Exception as exc:
                logger.warning("Model inference failed: %s. Using heuristic.", exc)

        # Heuristic fallback: slight home advantage
        return "home", 0.55

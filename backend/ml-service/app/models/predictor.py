"""
PropPredictor — loads a trained GradientBoostingClassifier from local path or S3.
Falls back to a 55% OVER heuristic if the model is unavailable.
Feature order must match train.py and features.py.
"""

import io
import logging
import os
from typing import Optional

import joblib

logger = logging.getLogger(__name__)

FEATURE_COLS = [
    "pts_last3_avg",
    "pts_last5_avg",
    "pts_last10_avg",
    "reb_last5_avg",
    "ast_last5_avg",
    "min_last5_avg",
    "stat_last5_avg",
    "stat_last5_std",
    "is_home",
    "rest_days",
    "opp_def_rating",
    "is_injured_teammate",
    "line_vs_avg",
]


class PropPredictor:
    def __init__(self):
        self._model = None
        local_path = os.environ.get("MODEL_PATH", "models/prizepick_model.pkl")
        if os.path.exists(local_path):
            try:
                self._model = joblib.load(local_path)
                logger.info("Loaded model from %s", local_path)
            except Exception as exc:
                logger.warning("Failed to load local model: %s", exc)
        if self._model is None:
            self._load_from_s3()

    def _load_from_s3(self):
        bucket = os.environ.get("AWS_S3_BUCKET", "pick-predict-ai-assets")
        key = "models/prizepick_model.pkl"
        try:
            import boto3
            s3 = boto3.client("s3")
            buf = io.BytesIO()
            s3.download_fileobj(bucket, key, buf)
            buf.seek(0)
            self._model = joblib.load(buf)
            logger.info("Loaded model from s3://%s/%s", bucket, key)
        except Exception as exc:
            logger.warning("Could not load model from S3 (%s). Using heuristic.", exc)
            self._model = None

    def predict(self, features: dict) -> dict:
        """
        Run inference for one player prop.
        `features` must contain all keys in FEATURE_COLS.
        Returns over_probability, under_probability, recommendation, confidence.
        """
        if self._model is not None:
            try:
                import pandas as pd
                X = pd.DataFrame([features])[FEATURE_COLS]
                proba = self._model.predict_proba(X)[0]
                over_prob = float(proba[1])
                under_prob = float(proba[0])
                return {
                    "over_probability":  round(over_prob, 4),
                    "under_probability": round(under_prob, 4),
                    "recommendation":    "OVER" if over_prob > 0.55 else "UNDER",
                    "confidence":        round(max(over_prob, under_prob), 4),
                }
            except Exception as exc:
                logger.warning("Model inference failed: %s. Using heuristic.", exc)

        # Heuristic fallback — use line_vs_avg (player_avg - line) with a
        # sigmoid so the direction and magnitude of the line actually matter.
        import math
        line_vs_avg = features.get("line_vs_avg", 0.0)
        std         = max(features.get("stat_last5_std", 3.0), 1.0)
        z           = line_vs_avg / std          # z-score: how far avg is from line
        over_prob   = round(1.0 / (1.0 + math.exp(-z)), 4)
        under_prob  = round(1.0 - over_prob, 4)
        return {
            "over_probability":  over_prob,
            "under_probability": under_prob,
            "recommendation":    "OVER" if over_prob >= 0.5 else "UNDER",
            "confidence":        round(max(over_prob, under_prob), 4),
        }

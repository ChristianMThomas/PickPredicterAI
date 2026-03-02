"""
Offline training script — NOT run inside the Docker container.
Run locally or on EC2 after enough games have gone to 'final' status.

Usage:
    pip install scikit-learn joblib boto3 psycopg2-binary sqlalchemy
    export DB_HOST=... DB_USER=... DB_PASSWORD=... DB_NAME=...
    export AWS_REGION=us-east-1 AWS_S3_BUCKET=pick-predict-ai-assets
    python train.py
"""

import io
import os

import boto3
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sqlalchemy import create_engine, text

DB_URL = (
    f"postgresql+psycopg2://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
    f"@{os.environ.get('DB_HOST', 'localhost')}:5432/{os.environ.get('DB_NAME', 'pickpredict')}"
)

FEATURES = ["home_win_rate", "away_win_rate", "home_avg_score", "away_avg_score"]
S3_BUCKET = os.environ.get("AWS_S3_BUCKET", "pick-predict-ai-assets")
S3_KEY = "models/predictor.pkl"


def load_training_data():
    engine = create_engine(DB_URL)
    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT g.home_win_rate, g.away_win_rate, g.home_avg_score, g.away_avg_score,
                       CASE WHEN g.home_score > g.away_score THEN 1 ELSE 0 END AS home_won
                FROM games g
                WHERE g.status = 'final'
                  AND g.home_score IS NOT NULL
                  AND g.away_score IS NOT NULL
                  AND g.home_win_rate IS NOT NULL
            """)
        ).fetchall()
    return rows


def main():
    print("Loading training data...")
    rows = load_training_data()

    if len(rows) < 20:
        print(f"Only {len(rows)} finished games — need at least 20 to train. Aborting.")
        return

    X = [[r.home_win_rate, r.away_win_rate, r.home_avg_score, r.away_avg_score] for r in rows]
    y = [r.home_won for r in rows]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)

    acc = accuracy_score(y_test, model.predict(X_test))
    print(f"Test accuracy: {acc:.3f}  (n_train={len(X_train)}, n_test={len(X_test)})")

    # Serialize and upload to S3
    buf = io.BytesIO()
    joblib.dump(model, buf)
    buf.seek(0)

    s3 = boto3.client("s3")
    s3.upload_fileobj(buf, S3_BUCKET, S3_KEY)
    print(f"Model uploaded to s3://{S3_BUCKET}/{S3_KEY}")


if __name__ == "__main__":
    main()

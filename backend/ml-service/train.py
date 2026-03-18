"""
Offline training script — run locally after downloading nba_betting_data.csv from Kaggle.
Fetches player game logs via nba_api, builds features, trains GradientBoostingClassifier,
and saves models/prizepick_model.pkl.

Usage:
    cd backend/ml-service
    python train.py                  # uses nba_api + Kaggle CSV if present
    python train.py --seasons 2023-24 2024-25
"""

import argparse
import io
import os
import time
import logging

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

from app.features import FEATURE_COLS, STAT_MAP, compute_rest_days

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

MODEL_DIR  = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "prizepick_model.pkl")
KAGGLE_CSV = "nba_betting_data.csv"


# ── Kaggle CSV — extract team defensive ratings ────────────────────────────

def load_team_def_ratings(csv_path: str) -> dict:
    """
    Parse the Kaggle NBA betting CSV and compute each team's average
    points allowed (defensive rating proxy).
    Returns dict: {'LAL': 115.2, ...}
    """
    if not os.path.exists(csv_path):
        logger.warning("Kaggle CSV not found at %s — using default def ratings.", csv_path)
        return {}

    df = pd.read_csv(csv_path)
    logger.info("Loaded Kaggle CSV: %d rows, columns: %s", len(df), list(df.columns))

    # Try to identify score columns (varies by dataset version)
    col_map = {c.lower(): c for c in df.columns}
    home_score_col = col_map.get("home_score") or col_map.get("pts_home") or col_map.get("home_pts")
    away_score_col = col_map.get("away_score") or col_map.get("pts_away") or col_map.get("away_pts")
    home_team_col  = col_map.get("home_team") or col_map.get("team_home") or col_map.get("home")
    away_team_col  = col_map.get("away_team") or col_map.get("team_away") or col_map.get("away")

    if not all([home_score_col, away_score_col, home_team_col, away_team_col]):
        logger.warning("Could not identify score/team columns in CSV. Using default def ratings.")
        return {}

    # Points allowed by home team = away score; points allowed by away team = home score
    home_conceded = df[[home_team_col, away_score_col]].rename(
        columns={home_team_col: "team", away_score_col: "pts_allowed"}
    )
    away_conceded = df[[away_team_col, home_score_col]].rename(
        columns={away_team_col: "team", home_score_col: "pts_allowed"}
    )

    combined = pd.concat([home_conceded, away_conceded], ignore_index=True)
    combined["pts_allowed"] = pd.to_numeric(combined["pts_allowed"], errors="coerce")
    ratings = combined.groupby("team")["pts_allowed"].mean().dropna().round(2).to_dict()
    logger.info("Built def ratings for %d teams from Kaggle CSV.", len(ratings))
    return ratings


# ── nba_api — pull player game logs ───────────────────────────────────────

def fetch_player_logs(seasons: list, max_players: int = 150) -> pd.DataFrame:
    """
    Pull game logs for active NBA players via nba_api.
    Returns a flat DataFrame with player_id, game_date, pts, reb, ast, min, opponent, is_home.
    """
    from nba_api.stats.endpoints import playergamelog
    from nba_api.stats.static import players as nba_players

    active = nba_players.get_active_players()[:max_players]
    all_rows = []

    for i, player in enumerate(active):
        pid = player["id"]
        logger.info("[%d/%d] Fetching %s...", i + 1, len(active), player["full_name"])

        for season in seasons:
            try:
                logs = playergamelog.PlayerGameLog(
                    player_id=pid, season=season, timeout=30
                )
                df = logs.get_data_frames()[0]
                if df.empty:
                    continue

                df["player_id"]   = pid
                df["player_name"] = player["full_name"]
                df["season"]      = season
                df["game_date"]   = pd.to_datetime(df["GAME_DATE"])
                df["pts"]         = pd.to_numeric(df.get("PTS", 0), errors="coerce").fillna(0)
                df["reb"]         = pd.to_numeric(df.get("REB", 0), errors="coerce").fillna(0)
                df["ast"]         = pd.to_numeric(df.get("AST", 0), errors="coerce").fillna(0)
                df["min"]         = pd.to_numeric(
                    df.get("MIN", "0").astype(str).str.split(":").str[0], errors="coerce"
                ).fillna(0)
                df["is_home"]     = (~df["MATCHUP"].str.contains("@")).astype(int)
                df["opponent"]    = df["MATCHUP"].str.extract(r"(?:vs\.|@)\s+(.+)$")[0].str.strip()

                all_rows.append(df[["player_id", "player_name", "season", "game_date",
                                    "pts", "reb", "ast", "min", "is_home", "opponent"]])
                time.sleep(0.6)
            except Exception as exc:
                logger.warning("Failed for player %s season %s: %s", pid, season, exc)

    if not all_rows:
        return pd.DataFrame()

    return pd.concat(all_rows, ignore_index=True).sort_values(["player_id", "game_date"])


# ── Feature matrix from game logs ─────────────────────────────────────────

def build_training_data(logs_df: pd.DataFrame, def_ratings: dict) -> pd.DataFrame:
    """
    For each player game, build the feature vector where:
    - Features are computed from the player's PRIOR games (no leakage)
    - 'line' is the player's rolling 5-game average for the stat (proxy for PrizePicks line)
    - label = did player beat their own rolling average? (hit_over: 0/1)

    This approach doesn't require historical prop lines — rolling avg is the best
    available proxy when real lines aren't available.
    """
    records = []

    for player_id, group in logs_df.groupby("player_id"):
        group = group.sort_values("game_date").reset_index(drop=True)
        player_name = group["player_name"].iloc[0]

        for prop_type, stat_col in STAT_MAP.items():
            if stat_col not in group.columns:
                continue

            for i in range(10, len(group)):  # need at least 10 prior games
                row       = group.iloc[i]
                history   = group.iloc[:i]

                pts_s  = history["pts"]
                reb_s  = history["reb"] if "reb" in history else pd.Series([0.0])
                ast_s  = history["ast"] if "ast" in history else pd.Series([0.0])
                min_s  = history["min"] if "min" in history else pd.Series([30.0])
                stat_s = history[stat_col]

                stat5_avg = float(stat_s.tail(5).mean())
                stat5_std = float(stat_s.tail(5).std()) if len(stat_s) >= 2 else 0.0
                line      = round(stat5_avg, 1)  # proxy line = rolling 5-game avg

                # Rest days
                prev_date = history["game_date"].iloc[-1]
                rest = (row["game_date"] - prev_date).days
                rest = max(1, min(rest, 10))

                opp = str(row.get("opponent", ""))
                opp_def_rating = def_ratings.get(opp, 112.0)

                feat = {
                    "pts_last3_avg":       float(pts_s.tail(3).mean()),
                    "pts_last5_avg":       float(pts_s.tail(5).mean()),
                    "pts_last10_avg":      float(pts_s.tail(10).mean()),
                    "reb_last5_avg":       float(reb_s.tail(5).mean()),
                    "ast_last5_avg":       float(ast_s.tail(5).mean()),
                    "min_last5_avg":       float(min_s.tail(5).mean()),
                    "stat_last5_avg":      stat5_avg,
                    "stat_last5_std":      0.0 if np.isnan(stat5_std) else stat5_std,
                    "is_home":             int(row["is_home"]),
                    "rest_days":           rest,
                    "opp_def_rating":      opp_def_rating,
                    "is_injured_teammate": 0,  # not available in offline training
                    "line_vs_avg":         stat5_avg - line,  # always 0 for proxy line; used when real lines added
                    "hit_over":            int(float(row[stat_col]) > line),
                    "player_id":           player_id,
                    "player_name":         player_name,
                    "prop_type":           prop_type,
                    "game_date":           row["game_date"],
                }
                records.append(feat)

    return pd.DataFrame(records)


# ── Model training ─────────────────────────────────────────────────────────

def train(df: pd.DataFrame) -> Pipeline:
    df = df.dropna(subset=FEATURE_COLS + ["hit_over"])

    X = df[FEATURE_COLS]
    y = df["hit_over"]

    logger.info("Training on %d samples (%d OVER, %d UNDER)", len(df),
                int(y.sum()), int((1 - y).sum()))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("model", GradientBoostingClassifier(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=4,
            subsample=0.8,
            random_state=42,
        )),
    ])

    cv_scores = cross_val_score(pipeline, X_train, y_train, cv=5, scoring="accuracy")
    logger.info("CV Accuracy: %.3f ± %.3f", cv_scores.mean(), cv_scores.std())

    pipeline.fit(X_train, y_train)

    preds = pipeline.predict(X_test)
    logger.info("Test Accuracy: %.3f", accuracy_score(y_test, preds))
    print(classification_report(y_test, preds, target_names=["UNDER", "OVER"]))

    return pipeline


def upload_to_s3(model_path: str):
    bucket = os.environ.get("AWS_S3_BUCKET", "pick-predict-ai-assets")
    key = "models/prizepick_model.pkl"
    import boto3
    buf = io.BytesIO()
    joblib.dump(joblib.load(model_path), buf)
    buf.seek(0)
    boto3.client("s3").upload_fileobj(buf, bucket, key)
    logger.info("Uploaded to s3://%s/%s", bucket, key)


# ── Entry point ────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seasons", nargs="+", default=["2022-23", "2023-24"],
                        help="NBA seasons to pull (e.g. 2022-23 2023-24)")
    parser.add_argument("--max-players", type=int, default=150,
                        help="Max number of active players to fetch (default 150)")
    parser.add_argument("--upload-s3", action="store_true",
                        help="Upload model to S3 after training")
    args = parser.parse_args()

    os.makedirs(MODEL_DIR, exist_ok=True)

    # 1. Build team defensive ratings from Kaggle CSV
    def_ratings = load_team_def_ratings(KAGGLE_CSV)

    # 2. Fetch player game logs
    logger.info("Fetching player logs for seasons: %s", args.seasons)
    logs_df = fetch_player_logs(seasons=args.seasons, max_players=args.max_players)

    if logs_df.empty:
        logger.error("No game logs fetched. Aborting.")
        return

    logger.info("Fetched %d game-log rows across %d players.",
                len(logs_df), logs_df["player_id"].nunique())

    # 3. Build feature matrix
    logger.info("Building training features...")
    train_df = build_training_data(logs_df, def_ratings)
    logger.info("Feature matrix: %d rows", len(train_df))

    if len(train_df) < 500:
        logger.warning("Very few training samples (%d). Model quality may be low.", len(train_df))

    # 4. Train
    model = train(train_df)

    # 5. Save
    joblib.dump(model, MODEL_PATH)
    logger.info("Model saved to %s", MODEL_PATH)

    if args.upload_s3:
        upload_to_s3(MODEL_PATH)


if __name__ == "__main__":
    main()

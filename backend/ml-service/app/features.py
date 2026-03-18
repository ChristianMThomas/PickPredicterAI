"""
Feature engineering — builds the 13-feature vector consumed by PropPredictor.
Feature names must stay in sync with FEATURE_COLS in predictor.py and train.py.
"""

import pandas as pd
import numpy as np
from typing import Optional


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

STAT_MAP = {
    "points":   "pts",
    "rebounds": "reb",
    "assists":  "ast",
}


def compute_rolling_averages(df: pd.DataFrame, stat_col: str, windows: list = [3, 5, 10]) -> pd.DataFrame:
    """Add rolling average columns for a stat. Uses shift(1) to avoid data leakage."""
    df = df.sort_values("game_date").copy()
    for w in windows:
        df[f"{stat_col}_last{w}_avg"] = (
            df[stat_col].shift(1).rolling(w, min_periods=1).mean()
        )
    return df


def compute_rest_days(df: pd.DataFrame) -> pd.DataFrame:
    """Add rest_days column = days since last game (clipped 1–10)."""
    df = df.sort_values("game_date").copy()
    df["rest_days"] = df["game_date"].diff().dt.days.fillna(2).clip(1, 10)
    return df


def add_opponent_defense_rating(df: pd.DataFrame, def_ratings: dict) -> pd.DataFrame:
    """
    Join opponent defensive rating (avg pts allowed per game).
    def_ratings: {'LAL': 115.2, 'GSW': 112.4, ...}
    Fills missing teams with league average ~112.
    """
    df = df.copy()
    df["opp_def_rating"] = df["opponent"].map(def_ratings).fillna(112.0)
    return df


def build_features_for_player(
    history: pd.DataFrame,
    prop_type: str,
    line: float,
    is_home: int = 1,
    rest_days: int = 2,
    opp_def_rating: float = 112.0,
    is_injured_teammate: int = 0,
) -> Optional[dict]:
    """
    Build the feature dict for a single prediction request.
    `history` = player's prior game log DataFrame with columns: pts, reb, ast, min (sorted by date).
    Returns None if not enough history (< 3 games).
    """
    if len(history) < 3:
        return None

    stat_col = STAT_MAP.get(prop_type, "pts")
    stat_series = history[stat_col] if stat_col in history.columns else history["pts"]

    stat_last5_avg = float(stat_series.tail(5).mean()) if len(stat_series) >= 1 else 0.0
    stat_last5_std = float(stat_series.tail(5).std()) if len(stat_series) >= 2 else 0.0

    return {
        "pts_last3_avg":        float(history["pts"].tail(3).mean()),
        "pts_last5_avg":        float(history["pts"].tail(5).mean()),
        "pts_last10_avg":       float(history["pts"].tail(10).mean()),
        "reb_last5_avg":        float(history["reb"].tail(5).mean()) if "reb" in history.columns else 0.0,
        "ast_last5_avg":        float(history["ast"].tail(5).mean()) if "ast" in history.columns else 0.0,
        "min_last5_avg":        float(history["min"].tail(5).mean()) if "min" in history.columns else 30.0,
        "stat_last5_avg":       stat_last5_avg,
        "stat_last5_std":       stat_last5_std if not np.isnan(stat_last5_std) else 0.0,
        "is_home":              is_home,
        "rest_days":            rest_days,
        "opp_def_rating":       opp_def_rating,
        "is_injured_teammate":  is_injured_teammate,
        "line_vs_avg":          stat_last5_avg - line,
    }


def build_feature_matrix(logs_df: pd.DataFrame, props_df: pd.DataFrame) -> pd.DataFrame:
    """
    Build the full labeled training DataFrame from player logs + prop lines.
    Each output row = one player prop with features + hit_over label.

    logs_df columns: player_id, game_date, pts, reb, ast, min
    props_df columns: player_id, game_date, prop_type, line, actual_value (optional)
    """
    records = []

    for _, prop_row in props_df.iterrows():
        player_id = prop_row["player_id"]
        game_date = pd.to_datetime(prop_row["game_date"])
        prop_type = prop_row["prop_type"]
        line = prop_row["line"]

        history = logs_df[
            (logs_df["player_id"] == player_id) &
            (pd.to_datetime(logs_df["game_date"]) < game_date)
        ].sort_values("game_date").tail(10)

        feats = build_features_for_player(
            history=history,
            prop_type=prop_type,
            line=line,
            is_home=int(prop_row.get("is_home", 1)),
            rest_days=int(prop_row.get("rest_days", 2)),
            opp_def_rating=float(prop_row.get("opp_def_rating", 112.0)),
            is_injured_teammate=int(prop_row.get("is_injured_teammate", 0)),
        )

        if feats is None:
            continue

        feats["player_id"] = player_id
        feats["game_date"] = game_date
        feats["prop_type"] = prop_type
        feats["line"]      = line

        actual = prop_row.get("actual_value")
        if pd.notna(actual):
            feats["hit_over"] = int(float(actual) > float(line))

        records.append(feats)

    return pd.DataFrame(records)

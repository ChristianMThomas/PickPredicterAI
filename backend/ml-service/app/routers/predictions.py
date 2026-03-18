from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.database import get_db
from app.schemas.prediction import LivePredictRequest, PropPredictRequest, PropPredictResponse, PropPickCreate, PropPickResponse

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.post("/predict-live", response_model=PropPredictResponse)
def predict_prop_live(req: LivePredictRequest):
    """
    Form-friendly endpoint: provide player name + game context,
    backend fetches recent game logs from nba_api and runs the model.
    """
    import pandas as pd
    from nba_api.stats.static import players as nba_players
    from nba_api.stats.endpoints import playergamelog

    from app.features import build_features_for_player
    from app.team_ratings import get_def_rating
    from app.main import predictor

    # ── Player lookup ──────────────────────────────────────────────────────
    all_players = nba_players.get_active_players()
    matches = [p for p in all_players if p["full_name"].lower() == req.player_name.lower()]
    if not matches:
        matches = [p for p in all_players if req.player_name.lower() in p["full_name"].lower()]
    if not matches:
        raise HTTPException(status_code=404, detail=f"Player '{req.player_name}' not found.")

    player = matches[0]
    pid = player["id"]

    # ── Fetch recent game logs (current season → fallback to previous) ─────
    import datetime
    _year = datetime.date.today().year
    _month = datetime.date.today().month
    # NBA season starts in October; if before October use previous year as start
    _season_start = _year if _month >= 10 else _year - 1
    _seasons = (
        f"{_season_start}-{str(_season_start + 1)[-2:]}",
        f"{_season_start - 1}-{str(_season_start)[-2:]}",
        f"{_season_start - 2}-{str(_season_start - 1)[-2:]}",
    )
    raw_df = None
    for season in _seasons:
        try:
            logs   = playergamelog.PlayerGameLog(player_id=pid, season=season, timeout=5)
            raw_df = logs.get_data_frames()[0]
            if not raw_df.empty:
                break
        except Exception as _e:
            import logging
            logging.getLogger(__name__).warning("nba_api season %s failed: %s", season, _e)
            continue

    if raw_df is None or raw_df.empty:
        # stats.nba.com is often unreachable from Docker/cloud IPs.
        # Fall back to synthetic game logs so the full prediction pipeline
        # can be exercised locally. Only used when live data is unavailable.
        import os as _os
        if _os.environ.get("FIREBASE_DISABLED", "").lower() in ("1", "true", "yes"):
            import numpy as _np
            _rng = _np.random.default_rng(abs(hash(req.player_name)) % (2**31))
            raw_df = pd.DataFrame({
                "PTS": _rng.integers(10, 40, 10).astype(str),
                "REB": _rng.integers(2, 15, 10).astype(str),
                "AST": _rng.integers(1, 12, 10).astype(str),
                "MIN": [f"{m}:00" for m in _rng.integers(20, 40, 10)],
            })
        else:
            raise HTTPException(status_code=422, detail="No recent game logs found for this player.")

    raw_df = raw_df.head(10)
    history = pd.DataFrame({
        "pts": pd.to_numeric(raw_df["PTS"], errors="coerce").fillna(0),
        "reb": pd.to_numeric(raw_df["REB"], errors="coerce").fillna(0),
        "ast": pd.to_numeric(raw_df["AST"], errors="coerce").fillna(0),
        "min": pd.to_numeric(
            raw_df["MIN"].astype(str).str.split(":").str[0], errors="coerce"
        ).fillna(0),
    })

    if len(history) < 3:
        raise HTTPException(status_code=422, detail="Not enough game history (need at least 3 games).")

    # ── Build features & predict ───────────────────────────────────────────
    feats = build_features_for_player(
        history=history,
        prop_type=req.prop_type,
        line=req.line,
        is_home=req.is_home,
        rest_days=req.rest_days,
        opp_def_rating=get_def_rating(req.opp),
        is_injured_teammate=0,
    )

    if feats is None:
        raise HTTPException(status_code=422, detail="Could not build features from game history.")

    result = predictor.predict(feats)

    return PropPredictResponse(
        player=player["full_name"],
        prop_type=req.prop_type,
        line=req.line,
        **result,
    )


@router.post("/predict", response_model=PropPredictResponse)
def predict_prop(req: PropPredictRequest):
    """
    Run the ML model against a player prop line.
    Does NOT require authentication — purely stateless inference.
    """
    from app.main import predictor

    features = req.model_dump(exclude={"player_name"})
    result = predictor.predict(features)

    return PropPredictResponse(
        player=req.player_name,
        prop_type=req.prop_type,
        line=req.line,
        **result,
    )


@router.get("/", response_model=List[PropPickResponse])
def list_my_picks(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """Return all saved picks for the authenticated user."""
    rows = db.execute(
        text("SELECT * FROM predictions WHERE user_id = :uid ORDER BY created_at DESC"),
        {"uid": user_id},
    ).mappings().all()
    return [PropPickResponse(**dict(row)) for row in rows]


@router.post("/", response_model=PropPickResponse, status_code=status.HTTP_201_CREATED)
def save_pick(
    payload: PropPickCreate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    """
    Save a user's over/under pick for a player prop.
    Runs the model to store over_probability and recommendation alongside the pick.
    """
    # Verify the player exists
    player = db.execute(
        text("SELECT * FROM players WHERE player_id = :pid"),
        {"pid": payload.player_id},
    ).mappings().first()

    if not player:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Player not found")

    # Pull recent game logs for feature building
    logs = db.execute(
        text("""
            SELECT game_date,
                   (stats->>'pts')::float AS pts,
                   (stats->>'reb')::float AS reb,
                   (stats->>'ast')::float AS ast,
                   (stats->>'min')::float AS min
            FROM player_game_logs
            WHERE player_id = :pid AND game_date < :gd
            ORDER BY game_date DESC
            LIMIT 10
        """),
        {"pid": payload.player_id, "gd": payload.game_date},
    ).mappings().all()

    over_probability = None
    recommendation = None

    if len(logs) >= 3:
        import pandas as pd
        from app.features import build_features_for_player
        from app.main import predictor

        history = pd.DataFrame([dict(r) for r in logs])
        feats = build_features_for_player(
            history=history,
            prop_type=payload.prop_type,
            line=payload.line,
        )
        if feats:
            result = predictor.predict(feats)
            over_probability = result["over_probability"]
            recommendation = result["recommendation"]

    try:
        row = db.execute(
            text("""
                INSERT INTO predictions
                    (user_id, player_id, game_date, prop_type, line, over_probability, recommendation)
                VALUES
                    (:uid, :pid, :gd, :pt, :line, :op, :rec)
                RETURNING *
            """),
            {
                "uid":  user_id,
                "pid":  payload.player_id,
                "gd":   payload.game_date,
                "pt":   payload.prop_type,
                "line": payload.line,
                "op":   over_probability,
                "rec":  recommendation,
            },
        ).mappings().first()
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc

    return PropPickResponse(**dict(row))

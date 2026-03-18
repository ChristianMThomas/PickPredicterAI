"""
Players router — player lookup, game logs, and quick-predict by player name.
"""

import time
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.prediction import PlayerResponse, PropPredictResponse

router = APIRouter(prefix="/players", tags=["players"])


@router.get("/", response_model=List[PlayerResponse])
def list_players(
    search: Optional[str] = Query(None, description="Partial name search"),
    db: Session = Depends(get_db),
):
    """List players in the DB, optionally filtering by name."""
    if search:
        rows = db.execute(
            text("SELECT * FROM players WHERE name ILIKE :q ORDER BY name"),
            {"q": f"%{search}%"},
        ).mappings().all()
    else:
        rows = db.execute(
            text("SELECT * FROM players ORDER BY name LIMIT 200")
        ).mappings().all()
    return [PlayerResponse(**dict(r)) for r in rows]


@router.get("/{player_id}/logs")
def player_logs(
    player_id: int,
    limit: int = Query(10, ge=1, le=82),
    db: Session = Depends(get_db),
):
    """Return recent game logs for a player from the DB."""
    rows = db.execute(
        text("""
            SELECT game_date, season, opponent, is_home, stats
            FROM player_game_logs
            WHERE player_id = :pid
            ORDER BY game_date DESC
            LIMIT :lim
        """),
        {"pid": player_id, "lim": limit},
    ).mappings().all()
    return {"player_id": player_id, "logs": [dict(r) for r in rows]}


@router.get("/{player_id}/predict/{prop_type}")
def predict_for_player(
    player_id: int,
    prop_type: str,
    line: float = Query(..., description="Prop line, e.g. 24.5"),
    is_home: int = Query(1),
    rest_days: int = Query(2),
    opp_def_rating: float = Query(112.0),
    is_injured_teammate: int = Query(0),
    db: Session = Depends(get_db),
):
    """
    Convenience endpoint: look up the player's last 10 game logs from the DB
    and run the model — no need to pass raw stats manually.
    """
    if prop_type not in ("points", "rebounds", "assists"):
        raise HTTPException(status_code=400, detail="prop_type must be points, rebounds, or assists")

    player = db.execute(
        text("SELECT name FROM players WHERE player_id = :pid"),
        {"pid": player_id},
    ).mappings().first()

    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    logs = db.execute(
        text("""
            SELECT game_date,
                   (stats->>'pts')::float AS pts,
                   (stats->>'reb')::float AS reb,
                   (stats->>'ast')::float AS ast,
                   (stats->>'min')::float AS min
            FROM player_game_logs
            WHERE player_id = :pid
            ORDER BY game_date DESC
            LIMIT 10
        """),
        {"pid": player_id},
    ).mappings().all()

    if len(logs) < 3:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Not enough game history (need at least 3 games).",
        )

    import pandas as pd
    from app.features import build_features_for_player
    from app.main import predictor

    history = pd.DataFrame([dict(r) for r in logs])
    feats = build_features_for_player(
        history=history,
        prop_type=prop_type,
        line=line,
        is_home=is_home,
        rest_days=rest_days,
        opp_def_rating=opp_def_rating,
        is_injured_teammate=is_injured_teammate,
    )

    if feats is None:
        raise HTTPException(status_code=422, detail="Could not build features from game history.")

    result = predictor.predict(feats)

    return PropPredictResponse(
        player=player["name"],
        prop_type=prop_type,
        line=line,
        **result,
    )

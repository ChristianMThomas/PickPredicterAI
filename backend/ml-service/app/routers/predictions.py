from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.database import get_db
from app.schemas.prediction import PredictionCreate, PredictionResponse

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.get("/", response_model=List[PredictionResponse])
def list_predictions(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        text("SELECT * FROM predictions WHERE user_id = :uid ORDER BY created_at DESC"),
        {"uid": user_id},
    ).mappings().all()
    return [PredictionResponse(**dict(row)) for row in rows]


@router.post("/", response_model=PredictionResponse, status_code=status.HTTP_201_CREATED)
def create_prediction(
    payload: PredictionCreate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    # Verify game exists and get stats for confidence scoring
    game = db.execute(
        text("SELECT * FROM games WHERE id = :gid"),
        {"gid": str(payload.game_id)},
    ).mappings().first()

    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")

    if game["status"] != "scheduled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only predict scheduled games",
        )

    # Get ML prediction confidence
    from app.main import predictor  # avoid circular import
    _, confidence = predictor.predict(
        home_win_rate=float(game["home_win_rate"]) if game["home_win_rate"] else None,
        away_win_rate=float(game["away_win_rate"]) if game["away_win_rate"] else None,
        home_avg_score=float(game["home_avg_score"]) if game["home_avg_score"] else None,
        away_avg_score=float(game["away_avg_score"]) if game["away_avg_score"] else None,
    )

    try:
        row = db.execute(
            text("""
                INSERT INTO predictions (user_id, game_id, predicted_winner, confidence)
                VALUES (:uid, :gid, :winner, :conf)
                RETURNING *
            """),
            {
                "uid": user_id,
                "gid": str(payload.game_id),
                "winner": payload.predicted_winner,
                "conf": confidence,
            },
        ).mappings().first()
        db.commit()
    except Exception as exc:
        db.rollback()
        if "uq_predictions_user_game" in str(exc):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="You already have a prediction for this game",
            ) from exc
        raise

    return PredictionResponse(**dict(row))

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, field_validator


class GameResponse(BaseModel):
    id: UUID
    external_id: str
    sport: str
    home_team: str
    away_team: str
    game_time: datetime
    status: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    home_win_rate: Optional[Decimal] = None
    away_win_rate: Optional[Decimal] = None
    home_avg_score: Optional[Decimal] = None
    away_avg_score: Optional[Decimal] = None

    model_config = {"from_attributes": True}


class PredictionCreate(BaseModel):
    game_id: UUID
    predicted_winner: str

    @field_validator("predicted_winner")
    @classmethod
    def must_be_home_or_away(cls, v: str) -> str:
        if v not in ("home", "away"):
            raise ValueError("predicted_winner must be 'home' or 'away'")
        return v


class PredictionResponse(BaseModel):
    id: UUID
    user_id: UUID
    game_id: UUID
    predicted_winner: str
    confidence: Optional[Decimal] = None
    is_correct: Optional[bool] = None
    created_at: datetime

    model_config = {"from_attributes": True}

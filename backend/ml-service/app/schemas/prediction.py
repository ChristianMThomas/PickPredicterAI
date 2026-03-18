from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, field_validator


# ── Game schedule (kept for compatibility) ─────────────────────────────────

class GameResponse(BaseModel):
    id:          UUID
    external_id: str
    sport:       str
    home_team:   str
    away_team:   str
    game_time:   datetime
    status:      str
    home_score:  Optional[int] = None
    away_score:  Optional[int] = None

    model_config = {"from_attributes": True}


# ── Player ─────────────────────────────────────────────────────────────────

class PlayerResponse(BaseModel):
    player_id:    int
    name:         str
    sport:        str
    team:         Optional[str] = None
    position:     Optional[str] = None
    external_ids: Optional[dict] = None

    model_config = {"from_attributes": True}


# ── Prop prediction request / response ────────────────────────────────────

class LivePredictRequest(BaseModel):
    """Simple form input — backend fetches stats from nba_api automatically."""
    player_name: str
    prop_type:   str    # 'points', 'rebounds', 'assists'
    line:        float
    is_home:     int    # 1 = home, 0 = away
    rest_days:   int    # days since last game (1–10)
    opp:         str    # team abbreviation, e.g. 'GSW'

    @field_validator("prop_type")
    @classmethod
    def valid_prop_type(cls, v: str) -> str:
        if v not in ("points", "rebounds", "assists"):
            raise ValueError("prop_type must be 'points', 'rebounds', or 'assists'")
        return v


class PropPredictRequest(BaseModel):
    player_name:          str
    prop_type:            str        # 'points', 'rebounds', 'assists'
    line:                 float
    pts_last3_avg:        float
    pts_last5_avg:        float
    pts_last10_avg:       float
    reb_last5_avg:        float
    ast_last5_avg:        float
    min_last5_avg:        float
    stat_last5_avg:       float
    stat_last5_std:       float
    is_home:              int        # 1 = home, 0 = away
    rest_days:            int
    opp_def_rating:       float
    is_injured_teammate:  int        # 1 = key teammate out
    line_vs_avg:          float      # stat_last5_avg - line

    @field_validator("prop_type")
    @classmethod
    def valid_prop_type(cls, v: str) -> str:
        if v not in ("points", "rebounds", "assists"):
            raise ValueError("prop_type must be 'points', 'rebounds', or 'assists'")
        return v


class PropPredictResponse(BaseModel):
    player:            str
    prop_type:         str
    line:              float
    over_probability:  float
    under_probability: float
    recommendation:    str
    confidence:        float
    disclaimer:        str = (
        "For educational purposes only. "
        "This does not constitute gambling advice. Please gamble responsibly."
    )


# ── User prop pick (saved by authenticated user) ───────────────────────────

class PropPickCreate(BaseModel):
    player_id:   int
    game_date:   date
    prop_type:   str
    line:        float

    @field_validator("prop_type")
    @classmethod
    def valid_prop_type(cls, v: str) -> str:
        if v not in ("points", "rebounds", "assists"):
            raise ValueError("prop_type must be 'points', 'rebounds', or 'assists'")
        return v


class PropPickResponse(BaseModel):
    id:               UUID
    user_id:          str
    player_id:        Optional[int] = None
    game_date:        Optional[date] = None
    prop_type:        Optional[str] = None
    line:             Optional[Decimal] = None
    over_probability: Optional[Decimal] = None
    recommendation:   Optional[str] = None
    actual_value:     Optional[Decimal] = None
    was_correct:      Optional[bool] = None
    created_at:       datetime

    model_config = {"from_attributes": True}

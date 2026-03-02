import os
from typing import List, Optional
from uuid import UUID, uuid4
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.prediction import GameResponse

router = APIRouter(prefix="/games", tags=["games"])

SYNC_SECRET = os.environ.get("SYNC_SECRET", "")


@router.get("/", response_model=List[GameResponse])
def list_games(
    sport: Optional[str] = Query(None, description="Filter by sport, e.g. 'NBA'"),
    game_status: Optional[str] = Query(None, alias="status", description="Filter by status"),
    db: Session = Depends(get_db),
):
    query = "SELECT * FROM games WHERE 1=1"
    params: dict = {}

    if sport:
        query += " AND sport = :sport"
        params["sport"] = sport
    if game_status:
        query += " AND status = :status"
        params["status"] = game_status

    query += " ORDER BY game_time ASC"
    rows = db.execute(text(query), params).mappings().all()
    return [GameResponse(**dict(row)) for row in rows]


@router.post("/sync", status_code=status.HTTP_200_OK)
def sync_games(
    x_sync_secret: str = Header(..., alias="X-Sync-Secret"),
    db: Session = Depends(get_db),
):
    """
    Admin endpoint: upsert game data from TheSportsDB.
    Protected by X-Sync-Secret header (not JWT).
    In production, call this via a cron job or manually.
    """
    if not SYNC_SECRET or x_sync_secret != SYNC_SECRET:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid sync secret")

    # Placeholder — real implementation calls TheSportsDB API and upserts rows.
    # Replace with actual sync logic when integrating TheSportsDB.
    return {"synced": 0, "message": "Sync endpoint ready. Implement TheSportsDB fetch here."}

"""
Props router — today's prop lines from The Odds API + player lookup.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter(prefix="/props", tags=["props"])


@router.get("/today")
def todays_props(db: Session = Depends(get_db)):
    """
    Return today's prop lines stored in the DB.
    These are populated by the scheduler's live_props_sync job.
    """
    from datetime import date
    today = date.today()

    rows = db.execute(
        text("""
            SELECT pl.id, p.name AS player_name, p.team,
                   pl.prop_type, pl.line, pl.bookmaker,
                   pl.over_odds, pl.under_odds, pl.snapshot_time
            FROM prop_lines pl
            JOIN players p ON p.player_id = pl.player_id
            WHERE pl.game_date = :today
            ORDER BY p.name, pl.prop_type
        """),
        {"today": today},
    ).mappings().all()

    return {"date": today.isoformat(), "count": len(rows), "props": [dict(r) for r in rows]}


@router.get("/today/live")
def fetch_live_props():
    """
    Pull fresh prop lines directly from The Odds API (uses API quota).
    Returns raw parsed rows — does not write to DB.
    """
    from app.ingest import fetch_todays_props, parse_props_to_rows
    raw = fetch_todays_props()
    if not raw:
        return {"message": "No NBA games found or Odds API key not set.", "props": []}
    df = parse_props_to_rows(raw)
    return {"count": len(df), "props": df.to_dict(orient="records")}

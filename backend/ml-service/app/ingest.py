"""
Data ingestion — pulls from nba_api, Balldontlie, and The Odds API.
Called by the scheduler and sync endpoints.
"""

import os
import time
import logging
from typing import Optional

import requests
import pandas as pd
from nba_api.stats.endpoints import playergamelog
from nba_api.stats.static import players as nba_players

logger = logging.getLogger(__name__)

BDL_API_KEY = os.getenv("BALLDONTLIE_API_KEY", "")
ODDS_API_KEY = os.getenv("ODDS_API_KEY", "")

BDL_BASE  = "https://api.balldontlie.io/v1"
ODDS_BASE = "https://api.the-odds-api.com/v4"

BDL_HEADERS  = {"Authorization": BDL_API_KEY}


# ── nba_api ────────────────────────────────────────────────────────────────

def get_player_game_logs(player_id: int, season: str = "2024-25") -> pd.DataFrame:
    """Pull full game log for one player from stats.nba.com."""
    try:
        logs = playergamelog.PlayerGameLog(
            player_id=player_id,
            season=season,
            timeout=30,
        )
        df = logs.get_data_frames()[0]
        time.sleep(1)  # respect rate limit
        return df
    except Exception as exc:
        logger.error("Error fetching logs for player %s: %s", player_id, exc)
        return pd.DataFrame()


def get_all_active_players() -> list:
    """Return list of all active NBA players with IDs."""
    return nba_players.get_active_players()


def search_player(name: str) -> Optional[dict]:
    """Find a player by name (case-insensitive, partial match)."""
    name_lower = name.lower()
    all_players = nba_players.get_active_players()
    for p in all_players:
        if name_lower in p["full_name"].lower():
            return p
    return None


# ── Balldontlie ────────────────────────────────────────────────────────────

def bdl_get_players(search: str = "") -> list:
    """Search players via Balldontlie API."""
    params = {"per_page": 25}
    if search:
        params["search"] = search
    try:
        r = requests.get(f"{BDL_BASE}/players", headers=BDL_HEADERS, params=params, timeout=10)
        r.raise_for_status()
        return r.json().get("data", [])
    except Exception as exc:
        logger.error("Balldontlie players error: %s", exc)
        return []


def bdl_get_game_logs(player_id: int, season: int = 2024) -> list:
    """Pull player stats from Balldontlie for a given season."""
    results = []
    cursor = None
    while True:
        params = {"player_ids[]": player_id, "seasons[]": season, "per_page": 100}
        if cursor:
            params["cursor"] = cursor
        try:
            r = requests.get(f"{BDL_BASE}/stats", headers=BDL_HEADERS, params=params, timeout=10)
            r.raise_for_status()
            data = r.json()
            results.extend(data.get("data", []))
            cursor = data.get("meta", {}).get("next_cursor")
            if not cursor:
                break
            time.sleep(0.3)
        except Exception as exc:
            logger.error("Balldontlie stats error: %s", exc)
            break
    return results


def bdl_get_todays_games() -> list:
    """Get today's NBA games from Balldontlie."""
    from datetime import date
    today = date.today().isoformat()
    try:
        r = requests.get(
            f"{BDL_BASE}/games",
            headers=BDL_HEADERS,
            params={"dates[]": today, "per_page": 25},
            timeout=10,
        )
        r.raise_for_status()
        return r.json().get("data", [])
    except Exception as exc:
        logger.error("Balldontlie games error: %s", exc)
        return []


# ── The Odds API ───────────────────────────────────────────────────────────

def odds_get_nba_events() -> list:
    """Get upcoming NBA game event IDs from The Odds API."""
    try:
        r = requests.get(
            f"{ODDS_BASE}/sports/basketball_nba/events",
            params={"apiKey": ODDS_API_KEY},
            timeout=10,
        )
        r.raise_for_status()
        return r.json()
    except Exception as exc:
        logger.error("Odds API events error: %s", exc)
        return []


def odds_get_player_props(
    event_id: str,
    markets: str = "player_points,player_rebounds,player_assists",
) -> dict:
    """Get player prop lines for one game from The Odds API."""
    try:
        r = requests.get(
            f"{ODDS_BASE}/sports/basketball_nba/events/{event_id}/odds",
            params={
                "apiKey":     ODDS_API_KEY,
                "markets":    markets,
                "regions":    "us",
                "oddsFormat": "american",
            },
            timeout=10,
        )
        r.raise_for_status()
        return r.json()
    except Exception as exc:
        logger.error("Odds API props error for event %s: %s", event_id, exc)
        return {}


def fetch_todays_props() -> list:
    """Return all player prop data for today's NBA games."""
    events = odds_get_nba_events()
    all_props = []
    for event in events:
        props = odds_get_player_props(event["id"])
        if props:
            all_props.append(props)
        time.sleep(0.5)
    return all_props


def parse_props_to_rows(raw_props: list) -> pd.DataFrame:
    """
    Flatten raw Odds API response into a DataFrame with columns:
    player_name, prop_type, line, bookmaker, over_odds, under_odds, game_date
    """
    rows = []
    from datetime import datetime
    for game in raw_props:
        game_date = game.get("commence_time", "")[:10]
        for bookmaker in game.get("bookmakers", []):
            bk_name = bookmaker.get("key", "")
            for market in bookmaker.get("markets", []):
                mkt = market.get("key", "")  # player_points, player_rebounds, player_assists
                prop_map = {
                    "player_points":   "points",
                    "player_rebounds": "rebounds",
                    "player_assists":  "assists",
                }
                prop_type = prop_map.get(mkt)
                if not prop_type:
                    continue
                # Each outcome pair is over/under for one player
                outcomes = market.get("outcomes", [])
                player_lines: dict = {}
                for o in outcomes:
                    name = o.get("description", o.get("name", ""))
                    side = o.get("name", "").lower()  # "Over" or "Under"
                    point = o.get("point")
                    price = o.get("price")
                    if name not in player_lines:
                        player_lines[name] = {"line": point}
                    if "over" in side:
                        player_lines[name]["over_odds"] = price
                    elif "under" in side:
                        player_lines[name]["under_odds"] = price

                for player_name, vals in player_lines.items():
                    rows.append({
                        "player_name": player_name,
                        "prop_type":   prop_type,
                        "line":        vals.get("line"),
                        "bookmaker":   bk_name,
                        "over_odds":   vals.get("over_odds"),
                        "under_odds":  vals.get("under_odds"),
                        "game_date":   game_date,
                    })
    return pd.DataFrame(rows)

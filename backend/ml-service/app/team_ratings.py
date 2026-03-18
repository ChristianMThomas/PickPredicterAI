"""
Approximate 2024-25 NBA team defensive ratings (avg points allowed per game).
Used as opp_def_rating feature at inference time.
Update at the start of each new season.
"""

TEAM_DEF_RATINGS: dict[str, float] = {
    "ATL": 115.2,
    "BOS": 107.5,
    "BKN": 117.3,
    "CHA": 116.8,
    "CHI": 113.4,
    "CLE": 108.9,
    "DAL": 110.2,
    "DEN": 111.8,
    "DET": 116.1,
    "GSW": 112.7,
    "HOU": 110.5,
    "IND": 114.6,
    "LAC": 111.3,
    "LAL": 113.9,
    "MEM": 114.2,
    "MIA": 111.7,
    "MIL": 113.1,
    "MIN": 108.4,
    "NOP": 115.9,
    "NYK": 109.8,
    "OKC": 107.9,
    "ORL": 109.3,
    "PHI": 114.4,
    "PHX": 115.1,
    "POR": 118.2,
    "SAC": 114.8,
    "SAS": 117.6,
    "TOR": 116.4,
    "UTA": 116.9,
    "WAS": 119.1,
}

DEFAULT_DEF_RATING = 112.0


def get_def_rating(team_abbr: str) -> float:
    return TEAM_DEF_RATINGS.get(team_abbr.upper(), DEFAULT_DEF_RATING)

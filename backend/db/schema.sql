-- PickPredictAI — authoritative schema
-- Authentication handled by Firebase; user identity = Firebase UID (up to 128 chars).

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ------------------------------------------------------------
-- games  (game schedule reference — kept for historical compat)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS games (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    external_id VARCHAR(50) NOT NULL UNIQUE,
    sport       VARCHAR(50) NOT NULL,
    home_team   VARCHAR(100) NOT NULL,
    away_team   VARCHAR(100) NOT NULL,
    game_time   TIMESTAMPTZ NOT NULL,
    status      VARCHAR(20)  NOT NULL DEFAULT 'scheduled',
    home_score  INTEGER,
    away_score  INTEGER,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_games_sport     ON games(sport);
CREATE INDEX IF NOT EXISTS idx_games_status    ON games(status);
CREATE INDEX IF NOT EXISTS idx_games_game_time ON games(game_time);

-- ------------------------------------------------------------
-- players
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS players (
    player_id    SERIAL      PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    sport        VARCHAR(10)  NOT NULL DEFAULT 'NBA',
    team         VARCHAR(50),
    position     VARCHAR(10),
    external_ids JSONB,       -- {'nba_api_id': 123, 'bdl_id': 456}
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_players_name  ON players(name);
CREATE INDEX IF NOT EXISTS idx_players_sport ON players(sport);

-- ------------------------------------------------------------
-- player_game_logs  (box-score rows per player per game)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS player_game_logs (
    id          SERIAL      PRIMARY KEY,
    player_id   INT         NOT NULL REFERENCES players(player_id) ON DELETE CASCADE,
    game_date   DATE        NOT NULL,
    season      VARCHAR(10),           -- '2024-25'
    sport       VARCHAR(10) NOT NULL DEFAULT 'NBA',
    opponent    VARCHAR(50),
    is_home     BOOLEAN,
    stats       JSONB,                 -- {'pts': 28, 'reb': 7, 'ast': 5, 'min': 34}
    source      VARCHAR(50),           -- 'nba_api', 'balldontlie'
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_player_game UNIQUE (player_id, game_date)
);

CREATE INDEX IF NOT EXISTS idx_player_game_logs_player_date ON player_game_logs(player_id, game_date);

-- ------------------------------------------------------------
-- prop_lines  (live + historical prop lines from Odds API)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS prop_lines (
    id            SERIAL       PRIMARY KEY,
    player_id     INT          NOT NULL REFERENCES players(player_id) ON DELETE CASCADE,
    game_date     DATE         NOT NULL,
    prop_type     VARCHAR(50)  NOT NULL,   -- 'points', 'rebounds', 'assists'
    line          DECIMAL(5,1) NOT NULL,
    bookmaker     VARCHAR(50),             -- 'draftkings', 'fanduel', 'betmgm'
    over_odds     INT,                     -- American odds e.g. -115
    under_odds    INT,
    snapshot_time TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_prop_lines_player_date ON prop_lines(player_id, game_date);

-- ------------------------------------------------------------
-- injury_reports
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS injury_reports (
    id          SERIAL      PRIMARY KEY,
    player_id   INT         NOT NULL REFERENCES players(player_id) ON DELETE CASCADE,
    status      VARCHAR(20),   -- 'OUT', 'GTD', 'QUESTIONABLE', 'AVAILABLE'
    reason      VARCHAR(200),
    report_date DATE,
    source      VARCHAR(50),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_injury_reports_player ON injury_reports(player_id, report_date);

-- ------------------------------------------------------------
-- predictions  (user prop picks + model output)
-- user_id = Firebase UID — no FK; Firebase is source of truth
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS predictions (
    id               UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id          VARCHAR(128) NOT NULL,
    player_id        INT          REFERENCES players(player_id) ON DELETE SET NULL,
    game_date        DATE,
    prop_type        VARCHAR(50),           -- 'points', 'rebounds', 'assists'
    line             DECIMAL(5,1),
    over_probability DECIMAL(5,4),
    recommendation   VARCHAR(10)  CHECK (recommendation IN ('OVER', 'UNDER')),
    actual_value     DECIMAL(6,1),          -- filled after game
    was_correct      BOOLEAN,               -- filled after game
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_predictions_user_id ON predictions(user_id);
CREATE INDEX IF NOT EXISTS idx_predictions_player_date ON predictions(player_id, game_date);

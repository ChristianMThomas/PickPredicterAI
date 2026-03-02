-- PickPredictAI — authoritative schema
-- Run once against a fresh database (RDS or local dev postgres).
-- JPA ddl-auto=none; FastAPI uses raw SQL; all entities derive column names from here.

CREATE EXTENSION IF NOT EXISTS "pgcrypto";  -- for gen_random_uuid()

-- ------------------------------------------------------------
-- users
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ------------------------------------------------------------
-- refresh_tokens
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS refresh_tokens (
    id           UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id      UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash   VARCHAR(255) NOT NULL UNIQUE,   -- BCrypt hash of UUID token
    expires_at   TIMESTAMPTZ NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_refresh_tokens_user_id   ON refresh_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_refresh_tokens_expires_at ON refresh_tokens(expires_at);

-- ------------------------------------------------------------
-- games
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS games (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    external_id     VARCHAR(50) NOT NULL UNIQUE,  -- TheSportsDB event ID
    sport           VARCHAR(50) NOT NULL,          -- e.g. 'NBA', 'NFL'
    home_team       VARCHAR(100) NOT NULL,
    away_team       VARCHAR(100) NOT NULL,
    game_time       TIMESTAMPTZ NOT NULL,
    status          VARCHAR(20)  NOT NULL DEFAULT 'scheduled',  -- scheduled | live | final
    home_score      INTEGER,
    away_score      INTEGER,
    -- Pre-computed stats consumed by ML model at prediction time
    home_win_rate   NUMERIC(5,4),   -- 0.0000–1.0000
    away_win_rate   NUMERIC(5,4),
    home_avg_score  NUMERIC(6,2),
    away_avg_score  NUMERIC(6,2),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_games_sport  ON games(sport);
CREATE INDEX IF NOT EXISTS idx_games_status ON games(status);
CREATE INDEX IF NOT EXISTS idx_games_game_time ON games(game_time);

-- ------------------------------------------------------------
-- predictions
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS predictions (
    id               UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id          UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    game_id          UUID        NOT NULL REFERENCES games(id) ON DELETE CASCADE,
    predicted_winner VARCHAR(10) NOT NULL CHECK (predicted_winner IN ('home', 'away')),
    confidence       NUMERIC(5,4),               -- model confidence 0.0000–1.0000
    is_correct       BOOLEAN,                    -- set after game goes final
    created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_predictions_user_game UNIQUE (user_id, game_id)
);

CREATE INDEX IF NOT EXISTS idx_predictions_user_id ON predictions(user_id);
CREATE INDEX IF NOT EXISTS idx_predictions_game_id ON predictions(game_id);

-- ------------------------------------------------------------
-- Sample seed data (dev only — safe to run multiple times due to ON CONFLICT)
-- ------------------------------------------------------------
INSERT INTO games (external_id, sport, home_team, away_team, game_time, status,
                   home_win_rate, away_win_rate, home_avg_score, away_avg_score)
VALUES
    ('TSDB_001', 'NBA', 'Los Angeles Lakers', 'Golden State Warriors',
     now() + interval '2 days', 'scheduled', 0.5500, 0.5800, 112.30, 115.10),
    ('TSDB_002', 'NFL', 'Kansas City Chiefs', 'Buffalo Bills',
     now() + interval '5 days', 'scheduled', 0.6200, 0.5900, 27.40, 26.80)
ON CONFLICT (external_id) DO NOTHING;

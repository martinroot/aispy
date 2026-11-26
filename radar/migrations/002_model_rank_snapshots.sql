-- 002_model_rank_snapshots.sql — ежедневные снимки рейтинга моделей (Э0.5)
-- Таблица ежедневных снимков лидерборда моделей (view=day, публичный endpoint OpenRouter).
-- idempotent: CREATE TABLE IF NOT EXISTS.
CREATE TABLE IF NOT EXISTS model_rank_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_date TEXT NOT NULL,          -- дата (YYYY-MM-DD), к которой относится снимок
    captured_at  TEXT NOT NULL,           -- когда записан снимок (ISO)
    model_permaslug TEXT NOT NULL,
    variant       TEXT,
    count         INTEGER,
    total_prompt_tokens INTEGER,
    total_completion_tokens INTEGER,
    UNIQUE(snapshot_date, model_permaslug)
);
CREATE INDEX IF NOT EXISTS idx_mrs_date ON model_rank_snapshots(snapshot_date DESC);

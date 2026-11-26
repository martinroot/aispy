-- 004_landing_events.sql — аналитика событий микро-лендингов кандидатов (Э3.1)
-- Каждый клик по CTA микро-лендинга пишет строку события: какой кандидат, какое CTA,
-- когда, откуда (referrer/user-agent-префикс). idempotent.
CREATE TABLE IF NOT EXISTS landing_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    app_id INTEGER NOT NULL,
    event TEXT NOT NULL,          -- cta_click:<label> | view | demo_start | contact_submit
    created_at TEXT DEFAULT (datetime('now')),
    referrer TEXT,
    ua TEXT
);
CREATE INDEX IF NOT EXISTS idx_landing_events_app ON landing_events(app_id, created_at);

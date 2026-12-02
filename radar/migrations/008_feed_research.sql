CREATE TABLE IF NOT EXISTS feed_research (
    app_id INTEGER PRIMARY KEY,
    short_description TEXT NOT NULL,
    details_json TEXT NOT NULL,
    researched_at TEXT NOT NULL,
    engine TEXT NOT NULL
);

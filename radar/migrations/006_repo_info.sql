-- 006_repo_info.sql — метаданные публичных репозиториев сервисов (страница «Проекты»)
-- Заполняется tools/enrich_repos.py. idempotent.
CREATE TABLE IF NOT EXISTS repo_info (
    app_id INTEGER PRIMARY KEY,
    host TEXT,
    owner TEXT,
    repo TEXT,
    full_name TEXT,
    owner_type TEXT,
    repo_description TEXT,
    homepage TEXT,
    language TEXT,
    license TEXT,
    topics_json TEXT NOT NULL DEFAULT '[]',
    stars INTEGER,
    forks INTEGER,
    open_issues INTEGER,
    archived INTEGER,
    pushed_at TEXT,
    created_at TEXT,
    fetch_status TEXT,
    fetched_at TEXT,
    FOREIGN KEY(app_id) REFERENCES services(app_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS idx_repo_info_stars ON repo_info(stars DESC);
CREATE INDEX IF NOT EXISTS idx_repo_info_host ON repo_info(host);

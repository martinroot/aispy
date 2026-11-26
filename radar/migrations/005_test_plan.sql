-- 005_test_plan.sql — pre-registration теста кандидата (Э3.2): ровно одна строка на app_id.
-- Записывается ДО запуска трафика: baseline (текущая метрика), аудитория, выборка,
-- цена, порог успеха и дата решения. idempotent, upsert по app_id.
CREATE TABLE IF NOT EXISTS test_plan (
    app_id INTEGER PRIMARY KEY,
    baseline TEXT,
    audience TEXT,
    sample_size TEXT,
    price TEXT,
    success_threshold TEXT,
    decision_date TEXT,
    updated_at TEXT DEFAULT (datetime('now'))
);
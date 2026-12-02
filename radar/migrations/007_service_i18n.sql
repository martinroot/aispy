CREATE TABLE IF NOT EXISTS service_i18n (
    app_id INTEGER NOT NULL,
    lang TEXT NOT NULL,
    source_text TEXT,
    description TEXT NOT NULL,
    engine TEXT NOT NULL DEFAULT 'manual',
    translated_at TEXT NOT NULL,
    PRIMARY KEY (app_id, lang)
);
CREATE INDEX IF NOT EXISTS idx_service_i18n_lang ON service_i18n(lang);

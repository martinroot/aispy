-- =====================================================================
-- 001_split_selection_operator_monetization.sql
-- Э0.1: Развести три разных понятия в таблице services:
--   1) selection_flag     (0/1)   — факт попадания в отбор (ставится ТОЛЬКО правилом)
--   2) operator_rating    (1..5)  — только ручная оценка оператора
--   3) monetization_score (0..100)— отдельная оценка монетизации
-- Идемпотентность: этот файл запускается Python-применителем, который
-- проверяет PRAGMA table_info(services) и выполняет каждый ALTER 
-- ТОЛЬКО если колонка ещё не существует. Повторный запуск — no-op.
-- =====================================================================

ALTER TABLE services ADD COLUMN
    selection_flag INTEGER NOT NULL DEFAULT 0
    CHECK (selection_flag IN (0,1));

ALTER TABLE services ADD COLUMN
    operator_rating INTEGER
    CHECK (operator_rating BETWEEN 1 AND 5);

ALTER TABLE services ADD COLUMN
    monetization_score INTEGER
    CHECK (monetization_score BETWEEN 0 AND 100);
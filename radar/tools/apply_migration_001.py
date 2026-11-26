#!/usr/bin/env python3
"""Применитель миграции 001 на рабочую radar.sqlite3 (идемпотентно).
Читает migrations/001_split_selection_operator_monetization.sql, добавляет
каждую колонку в services ТОЛЬКО если её ещё нет (сверка по PRAGMA).
Запуск: sg www-data -c "python3 tools/apply_migration_001.py"
"""
import os, re, sqlite3, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'radar.sqlite3')
MIG = os.path.join(ROOT, 'migrations', '001_split_selection_operator_monetization.sql')

def main():
    con = sqlite3.connect(DB, timeout=30)
    con.execute('PRAGMA busy_timeout=20000')
    existing = {r[1] for r in con.execute('PRAGMA table_info(services)')}
    sql = open(MIG).read()
    # извлекаем только ALTER ... ADD COLUMN ... (с CHECK) каждой колонки
    added = []
    for m in re.finditer(r'ALTER TABLE services\s+ADD COLUMN\s+(\w+)\s+(.*?);', sql, re.S | re.I):
        col, ddl = m.group(1), m.group(2).strip()
        if col in existing:
            print(f'skip {col} (exists)')
            continue
        con.execute(f'ALTER TABLE services ADD COLUMN {col} {ddl}')
        added.append(col)
    con.commit()
    cols = [r[1] for r in con.execute('PRAGMA table_info(services)')]
    missing = [c for c in ('selection_flag', 'operator_rating', 'monetization_score') if c not in cols]
    print('added:', added or 'none')
    print('services now has:', ', '.join(cols))
    print('missing:', missing or 'none')
    return 1 if missing else 0

if __name__ == '__main__':
    sys.exit(main())

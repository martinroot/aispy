#!/usr/bin/env python3
"""Применитель миграции 002 на рабочую radar.sqlite3 (идемпотентно).
Создаёт таблицу model_rank_snapshots (ежедневные снимки рейтинга моделей).
Запуск: sg www-data -c "python3 tools/apply_migration_002.py"
"""
import os, sqlite3, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'radar.sqlite3')
MIG = os.path.join(ROOT, 'migrations', '002_model_rank_snapshots.sql')

def main():
    con = sqlite3.connect(DB, timeout=30)
    con.execute('PRAGMA busy_timeout=20000')
    tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if 'model_rank_snapshots' in tables:
        print('skip model_rank_snapshots (exists)')
        added = 'none'
    else:
        con.executescript(open(MIG).read())
        added = 'model_rank_snapshots'
    con.commit()
    cols = [r[1] for r in con.execute('PRAGMA table_info(model_rank_snapshots)')] if 'model_rank_snapshots' in tables or added != 'none' else []
    print('added:', added)
    print('model_rank_snapshots cols:', ', '.join(cols))
    print('integrity:', con.execute('PRAGMA integrity_check').fetchone()[0])
    return 0

if __name__ == '__main__':
    sys.exit(main())

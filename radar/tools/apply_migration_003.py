#!/usr/bin/env python3
"""Применитель миграции 003 на рабочую radar.sqlite3 (идемпотентно).
Добавляет services.pipeline_status (статус идеи в пайплайне оператора, Э2.3).
Запуск: sg www-data -c "python3 tools/apply_migration_003.py"
"""
import os, sqlite3, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'radar.sqlite3')
MIG = os.path.join(ROOT, 'migrations', '003_pipeline_status.sql')

def main():
    con = sqlite3.connect(DB, timeout=30)
    con.execute('PRAGMA busy_timeout=20000')
    cols = {r[1] for r in con.execute('PRAGMA table_info(services)')}
    if 'pipeline_status' in cols:
        print('skip pipeline_status (exists)')
        added = 'none'
    else:
        con.executescript(open(MIG).read())
        added = 'pipeline_status'
    con.commit()
    cols2 = [r[1] for r in con.execute('PRAGMA table_info(services)')]
    print('added:', added)
    print('services has pipeline_status:', 'pipeline_status' in cols2)
    print('integrity:', con.execute('PRAGMA integrity_check').fetchone()[0])
    return 0

if __name__ == '__main__':
    sys.exit(main())

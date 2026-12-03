#!/usr/bin/env python3
"""Force re-research every project that has a GitHub repository (4 workers)."""
from __future__ import annotations

import concurrent.futures
import json
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from radar.feed_research import research_service

DB = str(ROOT / 'data' / 'radar.sqlite3')


def main():
    con = sqlite3.connect(DB, timeout=30)
    con.execute("""CREATE TABLE IF NOT EXISTS feed_research (
        app_id INTEGER PRIMARY KEY, short_description TEXT NOT NULL,
        details_json TEXT NOT NULL, researched_at TEXT NOT NULL, engine TEXT NOT NULL)""")
    ids = [r[0] for r in con.execute("""SELECT DISTINCT app_id FROM repo_info
                                       WHERE full_name IS NOT NULL AND full_name <> ''
                                       ORDER BY app_id""")]
    con.close()
    print('repos', len(ids), flush=True)

    def work(app_id):
        local = sqlite3.connect(DB, timeout=30)
        local.row_factory = sqlite3.Row
        local.execute('PRAGMA busy_timeout=30000')
        try:
            result = research_service(local, app_id)
            if result.get('ok'):
                details = result['details']
                local.execute("""INSERT OR REPLACE INTO feed_research
                                 (app_id, short_description, details_json, researched_at, engine)
                                 VALUES (?,?,?,?,?)""",
                              (app_id, result['short_description'],
                               json.dumps(details, ensure_ascii=False),
                               details['researched_at'], details['engine']))
                local.commit()
            return app_id, bool(result.get('ok')), len(result.get('short_description', ''))
        except Exception as exc:
            return app_id, False, str(exc)[:100]
        finally:
            local.close()

    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for app_id, ok, size in pool.map(work, ids):
            done += 1
            if done % 25 == 0 or not ok:
                print(f'{done}/{len(ids)} app={app_id} ok={ok} size={size}', flush=True)
    print('DONE', done, flush=True)


if __name__ == '__main__':
    main()

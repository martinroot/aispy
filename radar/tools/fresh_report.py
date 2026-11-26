#!/usr/bin/env python3
"""Дайджест свежих проектов радара (для Telegram/чата и ручного просмотра).

Отсеивает шум (eval/bench/rollout/бенчмарк-обвязки), оставляет продукты с собственным
доменом и реальным трафиком. Запуск:
    runuser -u www-data -- .venv/bin/python tools/fresh_report.py [--days 30] [--top 8]
"""
from __future__ import annotations

import argparse
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'radar.sqlite3')

NOISE = re.compile(r'(eval|bench|baseline|rollout|study|pilot|demo|test|sample|annotat|screening|'
                   r'harness|ablation|sweep|trace|sandbox|playground|tmp|staging|dev[_-]|ci[_-]|'
                   r'node-?\d|fleet|worker)', re.I)
SKIP_HOSTS = ('github.com', 'gitlab.com', 'replit', 'lovable', 'vercel.app', '.local', 'localhost')


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB, timeout=20)
    con.row_factory = sqlite3.Row
    return con


def site_of(row) -> str:
    return (row['main_url'] or row['origin_url'] or '').strip()


def is_product(row) -> bool:
    if NOISE.search(row['title'] or ''):
        return False
    url = site_of(row)
    if not url.startswith('http'):
        return False
    host = re.sub(r'^https?://', '', url).split('/')[0].lower()
    if any(s in host for s in SKIP_HOSTS) or '.' not in host:
        return False
    return True


def fmt(n: float) -> str:
    for unit, div in (('T', 1e12), ('B', 1e9), ('M', 1e6), ('K', 1e3)):
        if n >= div:
            return f'{n / div:.1f}{unit}'
    return str(int(n))


def query(con, days: int, limit: int = 200):
    return con.execute("""
        SELECT s.app_id, s.title, s.openrouter_created_at created, s.main_url, s.origin_url,
               s.description, s.categories_json,
               COALESCE(MAX(o.total_requests),0) req, COALESCE(MAX(o.total_tokens),0) tok,
               COUNT(mh.model_permaslug) models,
               r.full_name repo, r.stars, r.language, r.owner_type
        FROM services s
        LEFT JOIN observations o ON o.app_id = s.app_id
        LEFT JOIN model_hits mh ON mh.app_id = s.app_id
        LEFT JOIN repo_info r ON r.app_id = s.app_id
        WHERE s.openrouter_created_at >= date('now', ?)
        GROUP BY s.app_id HAVING req > 0
        ORDER BY tok DESC LIMIT ?
    """, (f'-{days} day', limit)).fetchall()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--days', type=int, default=30)
    parser.add_argument('--top', type=int, default=8)
    args = parser.parse_args()

    con = connect()
    fresh = [r for r in query(con, args.days) if is_product(r)]
    week = [r for r in fresh if (r['created'] or '') >= con.execute(
        "SELECT date('now','-7 day')").fetchone()[0]]

    print(f'НОВЫЕ ПРОЕКТЫ · база {con.execute("SELECT COUNT(*) FROM services").fetchone()[0]} сервисов · '
          f'созданы за {args.days} дней: продуктов {len(fresh)} (из них за неделю {len(week)})')
    print()
    for r in fresh[:args.top]:
        cats = []
        try:
            import json
            cats = json.loads(r['categories_json'] or '[]')[:2]
        except Exception:
            pass
        print(f'• {r["title"][:44]}  ({fmt(r["tok"])} ток, {fmt(r["req"])} запр, моделей {r["models"]})')
        print(f'  создан {(r["created"] or "")[:10]} · {site_of(r)[:64]}'
              + (f' · {" / ".join(cats)}' if cats else ''))
        if r['repo'] and r['stars'] is not None:
            print(f'  код: {r["repo"]} ★{r["stars"]} {r["language"] or ""}')
        if (r['description'] or '').strip():
            print(f'  {(r["description"] or "").strip()[:120]}')
        print()

    if week:
        print(f'ЗА НЕДЕЛЮ: {len(week)} новых продуктов. Быстрее всех набирают: ' +
              ', '.join(f'{r["title"][:22]} ({fmt(r["tok"])})' for r in week[:5]))
    con.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())

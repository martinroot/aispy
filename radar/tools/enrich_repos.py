#!/usr/bin/env python3
"""Обогащение сервисов радара метаданными их публичных репозиториев.

Кандидаты — сервисы, у которых source_code_url/origin_url/main_url указывает на
известный хост с исходниками (github.com, gitlab.com, codeberg.org, bitbucket.org).
Для GitHub тянем метаданные через публичный REST API (лимит 60 запросов/час без
токена), результат кладём в repo_info. Остальные хосты разбираем из URL без API.

Запуск (крон/таймер, по умолчанию не более 50 запросов за прогон):
  runuser -u www-data -- .venv/bin/python tools/enrich_repos.py [--limit 50] [--refresh-days 7]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'radar.sqlite3')
MIG = os.path.join(ROOT, 'migrations', '006_repo_info.sql')
UA = 'aispy-radar/1.0 (+https://milfvibe.online/aispy)'
HOSTS = ('github.com', 'gitlab.com', 'codeberg.org', 'bitbucket.org')
RETRY_STATUSES = ('http 403', 'http 429', 'http 5')  # лимит/сбой, а не «репозитория нет»


def github_token() -> str:
    """Токен берём из окружения или из .env проекта (в коде не храним)."""
    token = os.getenv('GITHUB_TOKEN', '').strip()
    if token:
        return token
    try:
        with open(os.path.join(ROOT, '.env'), encoding='utf-8') as fh:
            for line in fh:
                line = line.strip()
                if line.startswith('GITHUB_TOKEN='):
                    return line.split('=', 1)[1].strip().strip('"\'')
    except OSError:
        pass
    return ''

SCHEMA = """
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
"""


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB, timeout=30)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=20000')
    con.executescript(SCHEMA)
    con.commit()
    return con


def parse_repo(url: str):
    """('github', owner, repo) из ссылки на репозиторий или None."""
    if not url:
        return None
    u = url.strip()
    if not u.startswith(('http://', 'https://')):
        u = 'https://' + u
    u = re.sub(r'\.git$', '', u.split('?')[0].split('#')[0]).rstrip('/')
    m = re.match(r'https?://(?:www\.)?([^/]+)/([^/]+)(?:/([^/]+))?', u)
    if not m:
        return None
    host, first, second = m.group(1).lower(), m.group(2), m.group(3)
    host_key = next((h for h in HOSTS if host.endswith(h)), None)
    if not host_key:
        return None
    if not second:
        return None  # ссылка на сам хост или профиль, не на репозиторий
    skip = {'tree', 'blob', 'issues', 'pull', 'releases', 'wiki'}
    if second in skip:
        return None
    return host_key, first, re.sub(r'\.git$', '', second)


def candidates(con, refresh_days: int, limit: int):
    cutoff = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=refresh_days)).isoformat()
    rows = con.execute(
        """
        SELECT s.app_id, s.title, s.description, s.origin_url, s.main_url, s.source_code_url,
               r.fetched_at, r.stars
        FROM services s LEFT JOIN repo_info r USING(app_id)
        WHERE (r.app_id IS NULL OR r.fetched_at IS NULL OR r.fetched_at < ?
               OR r.fetch_status LIKE 'http 403%' OR r.fetch_status LIKE 'http 429%'
               OR r.fetch_status LIKE 'http 5%')
        ORDER BY COALESCE(r.stars, 0) DESC, s.app_id ASC
        """,
        (cutoff,),
    ).fetchall()
    out, seen = [], set()
    for row in rows:
        for field in ('source_code_url', 'origin_url', 'main_url'):
            parsed = parse_repo(row[field])
            if parsed:
                if parsed[:3] in seen:
                    break
                seen.add(parsed[:3])
                out.append((row['app_id'], row['title'], parsed))
                break
    return out[:limit]


def github_meta(owner: str, repo: str, token: str = ''):
    url = f'https://api.github.com/repos/{owner}/{repo}'
    headers = {
        'User-Agent': UA,
        'Accept': 'application/vnd.github+json',
    }
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        payload = json.loads(resp.read().decode('utf-8', 'ignore'))
        remaining = resp.headers.get('X-RateLimit-Remaining')
    lic = (payload.get('license') or {}).get('spdx_id') or ''
    if lic in ('NOASSERTION',):
        lic = ''
    owner_obj = payload.get('owner') or {}
    return {
        'host': 'github.com',
        'owner': owner_obj.get('login') or owner,
        'repo': payload.get('name') or repo,
        'full_name': payload.get('full_name') or f'{owner}/{repo}',
        'owner_type': owner_obj.get('type') or '',
        'repo_description': (payload.get('description') or '')[:500],
        'homepage': payload.get('homepage') or '',
        'language': payload.get('language') or '',
        'license': lic,
        'topics_json': json.dumps(payload.get('topics') or [], ensure_ascii=False),
        'stars': payload.get('stargazers_count'),
        'forks': payload.get('forks_count'),
        'open_issues': payload.get('open_issues_count'),
        'archived': 1 if payload.get('archived') else 0,
        'pushed_at': payload.get('pushed_at') or '',
        'created_at': payload.get('created_at') or '',
        'fetch_status': 'ok',
        'fetched_at': utc_now(),
    }, remaining


def store(con, app_id: int, data: dict) -> None:
    cols = ('host', 'owner', 'repo', 'full_name', 'owner_type', 'repo_description', 'homepage',
            'language', 'license', 'topics_json', 'stars', 'forks', 'open_issues', 'archived',
            'pushed_at', 'created_at', 'fetch_status', 'fetched_at')
    data = dict(data)
    if not data.get('topics_json'):
        data['topics_json'] = '[]'  # колонка NOT NULL: у не-GitHub хостов тем нет
    values = [data.get(c) for c in cols]
    con.execute(
        f"INSERT INTO repo_info (app_id, {', '.join(cols)}) VALUES (?{', ?' * len(cols)}) "
        f"ON CONFLICT(app_id) DO UPDATE SET " + ', '.join(f'{c}=excluded.{c}' for c in cols),
        [app_id] + values,
    )
    con.commit()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=50, help='сколько репозиториев обработать за прогон')
    parser.add_argument('--refresh-days', type=int, default=7, help='перезапрашивать записи старше N дней')
    args = parser.parse_args()

    con = connect()
    token = github_token()
    print('GitHub токен:', 'есть' if token else 'нет (лимит 60 запросов/час)')
    todo = candidates(con, args.refresh_days, max(1, args.limit))
    print(f'кандидатов к обогащению: {len(todo)}')
    done = failed = api_calls = 0
    for app_id, title, (host, owner, repo) in todo:
        if host == 'github.com':
            try:
                data, remaining = github_meta(owner, repo, token)
                api_calls += 1
                store(con, app_id, data)
                done += 1
                print(f'  ok  {data["full_name"]} ★{data["stars"]} {data["language"]}')
                if remaining is not None and int(remaining) <= 1:
                    print('  лимит GitHub API исчерпан, останавливаюсь до следующего прогона')
                    break
            except urllib.error.HTTPError as exc:
                api_calls += 1
                failed += 1
                store(con, app_id, {'host': host, 'owner': owner, 'repo': repo,
                                    'fetch_status': f'http {exc.code}', 'fetched_at': utc_now()})
                print(f'  err {owner}/{repo}: {exc.code}')
            except Exception as exc:  # сеть/таймаут — не трогаем запись, повторим в следующий прогон
                failed += 1
                print(f'  err {owner}/{repo}: {exc}')
            time.sleep(0.4)
        else:
            store(con, app_id, {'host': host, 'owner': owner, 'repo': repo,
                                'full_name': f'{owner}/{repo}', 'fetch_status': 'parsed',
                                'fetched_at': utc_now()})
            done += 1
            print(f'  ok  {owner}/{repo} ({host}, без API)')
    stats = con.execute("SELECT COUNT(*) total, SUM(fetch_status='ok') ok, SUM(stars IS NOT NULL) with_stars FROM repo_info").fetchone()
    print(f'итог прогона: обновлено {done}, ошибок {failed}, запросов к API {api_calls}')
    print(f'в repo_info: {stats["total"]} записей, с метаданными {stats["ok"]}, со звёздами {stats["with_stars"]}')
    con.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())

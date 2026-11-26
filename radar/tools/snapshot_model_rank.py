#!/usr/bin/env python3
"""Ежедневный снимок рейтинга моделей OpenRouter (Э0.5).
- Тянет публичный дневной лидерборд моделей (view=day).
- Пишет в БД model_rank_snapshots (см. миграцию 002).
- Кладёт датированные CSV/JSON в web-сервируемый /cache/ и печатает ссылку на скачивание.
Запуск: sg www-data -c "python3 tools/snapshot_model_rank.py"
"""
import json, os, sqlite3, sys, datetime, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'radar.sqlite3')
CACHE = '/var/www/milfvibe.online/aispy/cache'
URL = 'https://openrouter.ai/api/frontend/v1/rankings/models?view=day'

def main():
    req = urllib.request.Request(URL, headers={'Accept': 'application/json', 'User-Agent': 'radar-snapshot'})
    with urllib.request.urlopen(req, timeout=45) as r:
        payload = json.loads(r.read().decode('utf-8'))
    rows = payload.get('data') or []
    if not rows:
        print('ERR: пустой ответ', file=sys.stderr); return 1
    snap_date = str(rows[0].get('date', '')[:10])            # YYYY-MM-DD из первого элемента
    captured = datetime.datetime.now(datetime.timezone.utc).isoformat()
    snap_date = snap_date or captured[:10]

    # компактные строки (главные поля лидерборда)
    out = [{'date': snap_date, 'model_permaslug': r.get('model_permaslug'),
            'variant': r.get('variant'), 'count': r.get('count'),
            'total_prompt_tokens': r.get('total_prompt_tokens'),
            'total_completion_tokens': r.get('total_completion_tokens')} for r in rows]

    # БД: upsert (дата+slug уникальны)
    con = sqlite3.connect(DB, timeout=30)
    con.execute('PRAGMA busy_timeout=20000')
    tables = {t[0] for t in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if 'model_rank_snapshots' not in tables:
        con.executescript(open(os.path.join(ROOT, 'migrations', '002_model_rank_snapshots.sql')).read())
    con.execute('DELETE FROM model_rank_snapshots WHERE snapshot_date=?', (snap_date,))
    con.executemany(
        'INSERT OR REPLACE INTO model_rank_snapshots (snapshot_date, captured_at, model_permaslug, variant, count, total_prompt_tokens, total_completion_tokens) '
        'VALUES (?,?,?,?,?,?,?)',
        [(snap_date, captured, r['model_permaslug'], r['variant'], r['count'],
          r['total_prompt_tokens'], r['total_completion_tokens']) for r in out])
    con.commit()
    n_db = con.execute('SELECT COUNT(*) FROM model_rank_snapshots WHERE snapshot_date=?', (snap_date,)).fetchone()[0]
    dates = [d[0] for d in con.execute('SELECT DISTINCT snapshot_date FROM model_rank_snapshots ORDER BY snapshot_date DESC').fetchall()]
    con.close()

    # файлы в web-сервируемый /cache/ (nginx отдаёт static)
    os.makedirs(CACHE, exist_ok=True)
    base = os.path.join(CACHE, f'model_rank_{snap_date}')
    with open(base + '.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    with open(base + '.csv', 'w', encoding='utf-8-sig') as f:  # BOM для Excel
        f.write('date;model_permaslug;variant;count;total_prompt_tokens;total_completion_tokens\n')
        for r in out:
            f.write(f"{r['date']};{r['model_permaslug']};{r['variant']};{r['count']};{r['total_prompt_tokens']};{r['total_completion_tokens']}\n")

    print(f"Снимок {snap_date}: {len(out)} моделей → БД {n_db} строк, дат в таблице: {len(dates)}")
    print(f"CSV : https://milfvibe.online/aispy/cache/model_rank_{snap_date}.csv")
    print(f"JSON: https://milfvibe.online/aispy/cache/model_rank_{snap_date}.json")
    return 0

if __name__ == '__main__':
    sys.exit(main())

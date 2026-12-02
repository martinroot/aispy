#!/usr/bin/env python3
"""AI Spy: мост между api.php и radar.sqlite3.
Вход: argv[1] = JSON {action, params}; выход: JSON на stdout. Работает от www-data."""
import sys, json, sqlite3, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = str(ROOT / 'data' / 'radar.sqlite3')
ENV = str(ROOT / '.env')

sys.path.insert(0, str(ROOT))
from radar.discovery import metrics_payload, model_index_payload, normalize_window, i18n_payload
from radar.translate import translate_batch, i18n_sources, save_i18n, translation_stats
from radar.feed_research import research_service

# «Новые»: отсеиваем исследовательский шум (eval/бенчмарк-обвязки) и чужие хостинги
_FRESH_NOISE = re.compile(r'(eval|bench|baseline|rollout|study|pilot|demo|test|sample|annotat|'
                          r'screening|harness|ablation|sweep|trace|sandbox|playground|tmp|staging|'
                          r'dev[_-]|ci[_-]|node-?\d|fleet|worker)', re.I)
_FRESH_SKIP_HOSTS = ('github.com', 'gitlab.com', 'replit', 'lovable', 'vercel.app', '.local', 'localhost')


def connect():
    con = sqlite3.connect(DB, timeout=20)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=15000')
    cols = {r[1] for r in con.execute('PRAGMA table_info(research)')}
    if 'aistar' not in cols:
        con.execute('ALTER TABLE research ADD COLUMN aistar INTEGER')
    if 'aistar_why' not in cols:
        con.execute('ALTER TABLE research ADD COLUMN aistar_why TEXT')
    if 'aistar_breakdown' not in cols:
        con.execute("ALTER TABLE research ADD COLUMN aistar_breakdown TEXT")
    if 'op_stars' not in cols:
        con.execute('ALTER TABLE research ADD COLUMN op_stars INTEGER')
    if 'hidden' not in cols:
        con.execute('ALTER TABLE research ADD COLUMN hidden INTEGER NOT NULL DEFAULT 0')
    con.execute("""CREATE TABLE IF NOT EXISTS service_i18n (
        app_id INTEGER NOT NULL, lang TEXT NOT NULL, source_text TEXT,
        description TEXT NOT NULL, engine TEXT NOT NULL DEFAULT 'manual',
        translated_at TEXT NOT NULL, PRIMARY KEY (app_id, lang))""")
    con.execute('CREATE INDEX IF NOT EXISTS idx_service_i18n_lang ON service_i18n(lang)')
    con.execute("""CREATE TABLE IF NOT EXISTS feed_research (
        app_id INTEGER PRIMARY KEY, short_description TEXT NOT NULL,
        details_json TEXT NOT NULL, researched_at TEXT NOT NULL, engine TEXT NOT NULL)""")
    con.commit()
    return con


def out(data, code=200):
    # фронт всегда ждёт {"data": [...]}; без словаря оборачиваем
    if not isinstance(data, dict):
        data = {'data': data}
    if code != 200:
        data = {'error': data.get('error', 'error'), 'http': code}
    print(json.dumps(data, ensure_ascii=False))
    sys.exit(0)


def main():
    req = json.loads(sys.argv[1])
    action, p = req['action'], req.get('params', {})
    con = connect()
    q = (p.get('q') or '').strip()

    if action == 'base':
        w, pr = '', []
        if q:
            w = 'WHERE (s.title LIKE ? OR s.description LIKE ? OR s.origin_url LIKE ?)'
            pr = [f'%{q}%'] * 3
        rows = con.execute(f"""
            SELECT s.app_id, s.title, s.description, s.main_url, s.origin_url, s.source_code_url,
                   s.categories_json, s.first_seen_at, s.last_seen_at, s.openrouter_created_at, s.is_new,
                   ri.full_name AS repo_full_name, ri.language AS repo_language, ri.stars AS repo_stars,
                   ri.repo_description AS repo_description,
                   fr.short_description AS researched_description,
                   CASE WHEN fr.app_id IS NULL THEN '' ELSE 'ok' END AS research_status,
                   COALESCE(MAX(o.total_tokens),0) AS tokens,
                   COALESCE(MAX(o.total_requests),0) AS reqs,
                   (r.status='ok') AS researched
            FROM services s
            LEFT JOIN observations o USING(app_id)
            LEFT JOIN research r USING(app_id)
            LEFT JOIN repo_info ri USING(app_id)
            LEFT JOIN feed_research fr USING(app_id)
            {w} GROUP BY s.app_id ORDER BY s.first_seen_at DESC
            LIMIT {max(10, min(int(p.get('limit', 500)), 50000))}
            OFFSET {max(0, int(p.get('offset', 0)))}""", pr).fetchall()
        total = con.execute(f"SELECT COUNT(*) c FROM services s {w}", pr).fetchone()['c']
        out({'data': [dict(r) for r in rows], 'total': total})

    elif action == 'researched':
        # очередь оператора: AI-оценённые проекты, ждущие разбора
        view = p.get('view', 'pending')  # pending | done | hidden | needai | all
        sort = p.get('sort', 'stars')
        m = {'stars': 'aistar', 'date': 'r.researched_at', 'confidence': 'r.confidence', 'tokens': 'tokens'}
        col = m.get(sort, 'aistar')
        direction = 'ASC' if str(p.get('dir', 'desc')).lower() == 'asc' else 'DESC'
        base = "WHERE r.status='ok'"
        vw = {
            'pending': " AND r.aistar IS NOT NULL AND r.op_stars IS NULL AND r.hidden=0",
            'top300': " AND r.is_best=1 AND r.op_stars IS NULL AND r.hidden=0",
            'needai': " AND r.aistar IS NULL AND r.hidden=0",
            'done': " AND r.op_stars IS NOT NULL",
            'hidden': " AND r.hidden=1",
            'all': "",
        }[view]
        w, pr = base + vw, []
        if q:
            w += ' AND (s.title LIKE ? OR r.main_feature LIKE ? OR r.summary LIKE ?)'
            pr = [f'%{q}%'] * 3
        rows = con.execute(f"""
            SELECT s.app_id, s.title, s.main_url, s.origin_url, s.favicon_url, s.first_seen_at,
                   s.selection_flag, s.operator_rating, s.monetization_score, s.pipeline_status,
                   r.main_feature, r.core_idea, r.monetization, r.replicability, r.confidence,
                   r.summary, r.researched_at, r.model, r.aistar, r.aistar_why, r.aistar_breakdown,
                   r.op_stars, r.hidden, r.is_best,
                   r.sources_json AS rl_sources,
                   COALESCE(MAX(o.total_tokens),0) AS tokens,
                   COALESCE(MAX(o.total_requests),0) AS reqs
            FROM research r JOIN services s USING(app_id) LEFT JOIN observations o USING(app_id)
            {w} GROUP BY s.app_id ORDER BY {col} {direction}, r.confidence {direction}, s.app_id ASC
            LIMIT {max(10, min(int(p.get('limit', 500)), 50000))}
            OFFSET {max(0, int(p.get('offset', 0)))}""", pr).fetchall()
        total = con.execute(f"""
            SELECT COUNT(DISTINCT r.app_id) AS c
            FROM research r JOIN services s USING(app_id) {w}
        """, pr).fetchone()['c']
        counts = dict(con.execute("""
            SELECT SUM(CASE WHEN aistar IS NOT NULL AND op_stars IS NULL AND hidden=0 THEN 1 ELSE 0 END) pending,
                   SUM(CASE WHEN op_stars IS NOT NULL THEN 1 ELSE 0 END) done,
                   SUM(CASE WHEN hidden=1 THEN 1 ELSE 0 END) hidden,
                   SUM(CASE WHEN aistar IS NULL AND hidden=0 THEN 1 ELSE 0 END) needai
            FROM research WHERE status='ok'""").fetchone())
        data = []
        for r in rows:
            r = dict(r)
            srcs = json.loads(r.pop('rl_sources') or '[]')
            r['sources'] = srcs
            # наличие публичной цены: ищем её признаки в монетизации/источниках
            bl = (r.get('origin_url') or r.get('main_url') or '').lower()
            mon = (r.get('monetization') or '').lower()
            r['has_price'] = 1 if any(k in mon for k in (
                'платно', 'платн', 'подписк', 'тариф', 'стоимост', 'цена', 'pricing', 'paid',
                '$', 'usd', 'eur', '₽', 'покупк', 'пожертв', 'subscription', 'price', 'тариф', 'paywall',
                'за подписку', 'плата', 'заплатить', 'оплат')) or 'pricing' in bl or 'price' in bl or 'plans' in bl else 0
            data.append(r)
        out({'data': data, 'counts': counts, 'total': total,
             'offset': max(0, int(p.get('offset', 0))), 'limit': max(10, min(int(p.get('limit', 500)), 50000))})

    elif action == 'catalog':
        # каталог = проекты, разобранные оператором (op_stars), скрытые не показываем
        sort = p.get('sort', 'stars')
        m = {'stars': 'op_stars', 'tokens': 'tokens', 'date': 'r.researched_at'}
        col = m.get(sort, 'op_stars')
        direction = 'ASC' if str(p.get('dir', 'desc')).lower() == 'asc' else 'DESC'
        w = "WHERE r.status='ok' AND r.op_stars IS NOT NULL AND r.hidden=0"
        pr = []
        if q:
            w += ' AND (s.title LIKE ? OR r.main_feature LIKE ?)'
            pr = [f'%{q[:80]}%'] * 2
        rows = con.execute(f"""
            SELECT s.app_id, s.title, s.main_url, s.favicon_url, s.description,
                   r.main_feature, r.monetization, r.aistar, r.aistar_why, r.aistar_breakdown,
                   r.op_stars, r.confidence, r.researched_at,
                   COALESCE(MAX(o.total_tokens),0) AS tokens
            FROM research r JOIN services s USING(app_id) LEFT JOIN observations o USING(app_id)
            {w} GROUP BY s.app_id ORDER BY {col} {direction}, tokens {direction}
            LIMIT {max(10, min(int(p.get('limit', 300)), 50000))}""", pr).fetchall()
        total = con.execute(
            "SELECT COUNT(*) c FROM research r JOIN services s USING(app_id) WHERE r.status='ok' AND r.op_stars IS NOT NULL AND r.hidden=0").fetchone()['c']
        out({'data': [dict(r) for r in rows], 'total': total})

    elif action == 'export':
        # выгрузка нужных полей (не весь row): view = pending|top300|done|catalog|all
        view = p.get('view', 'top300')
        if view == 'catalog':
            w = "WHERE r.status='ok' AND r.op_stars IS NOT NULL AND r.hidden=0"
        else:
            vw = {
                'pending': " AND r.aistar IS NOT NULL AND r.op_stars IS NULL AND r.hidden=0",
                'top300': " AND r.is_best=1 AND r.op_stars IS NULL AND r.hidden=0",
                'needai': " AND r.aistar IS NULL AND r.hidden=0",
                'done': " AND r.op_stars IS NOT NULL",
                'hidden': " AND r.hidden=1",
                'all': "",
            }.get(view, " AND r.aistar IS NOT NULL AND r.op_stars IS NULL AND r.hidden=0")
            w = "WHERE r.status='ok'" + vw
        rows = con.execute(f"""
            SELECT s.app_id, s.title, s.slug, s.main_url, s.origin_url,
                   r.main_feature, r.core_idea, r.monetization, r.replicability,
                   r.confidence, r.summary, r.researched_at, r.model, r.aistar, r.aistar_why,
                   r.aistar_breakdown, r.op_stars, r.is_best,
                   r.sources_json AS rl_sources,
                   COALESCE(MAX(o.total_tokens),0) AS tokens,
                   COALESCE(MAX(o.total_requests),0) AS reqs
            FROM research r JOIN services s USING(app_id) LEFT JOIN observations o USING(app_id)
            {w} GROUP BY s.app_id ORDER BY r.aistar DESC, r.confidence DESC""").fetchall()
        data = []
        for r in rows:
            r = dict(r)
            srcs = json.loads(r.pop('rl_sources') or '[]')
            bl = (r.get('origin_url') or r.get('main_url') or '').lower()
            mon = (r.get('monetization') or '').lower()
            has_price = 1 if any(k in mon for k in (
                'платно', 'подписк', 'тариф', 'стоимост', 'цена', 'pricing', 'paid',
                '$', 'usd', 'eur', '₽', 'покупк', 'пожертв', 'subscription', 'price', 'paywall',
                'за подписку', 'плата', 'заплатить', 'оплат')) or 'pricing' in bl or 'price' in bl or 'plans' in bl else 0
            data.append({
                'title': r['title'], 'origin_url': r.get('origin_url') or r.get('main_url') or '',
                'source_url': srcs[0] if srcs else (r.get('origin_url') or r.get('main_url') or ''),
                'main_feature': r['main_feature'], 'monetization': r['monetization'],
                'replicability': r['replicability'], 'has_price': has_price,
                'confidence': r['confidence'], 'aistar': r['aistar'], 'aistar_why': r['aistar_why'],
                'tokens': r['tokens'], 'reqs': r['reqs'],
                'researched_at': r['researched_at'], 'model': r['model'],
                'is_best': r['is_best'], 'op_stars': r['op_stars'],
            })
        out({'data': data, 'total': len(data)})

    elif action == 'public_service':
        sid = int(p.get('id', 0))
        row = con.execute("""SELECT app_id, title, description, main_url, origin_url,
            source_code_url, favicon_url, categories_json, openrouter_created_at,
            first_seen_at, last_seen_at, is_new
            FROM services WHERE app_id=?""", (sid,)).fetchone()
        if not row:
            out({'error': 'not found'}, 404)
        svc = dict(row)
        repo = con.execute("""SELECT full_name, owner, repo, repo_description, homepage,
            language, license, topics_json, stars, forks, archived, pushed_at
            FROM repo_info WHERE app_id=? AND fetch_status IN ('ok','parsed')""", (sid,)).fetchone()
        svc['repo'] = dict(repo) if repo else None
        svc['models'] = [dict(r) for r in con.execute(
            'SELECT model_slug, rank, total_requests, total_tokens, last_seen_at FROM model_hits WHERE app_id=? ORDER BY total_tokens DESC', (sid,))]
        svc['observations'] = [dict(r) for r in con.execute(
            'SELECT observed_at, total_tokens, total_requests, rank FROM observations WHERE app_id=? ORDER BY observed_at ASC LIMIT 200', (sid,))]
        out(svc)

    elif action == 'service':
        sid = int(p.get('id', 0))
        row = con.execute("""SELECT s.*, r.status AS research_status, r.site_title, r.site_description,
            r.main_feature, r.core_idea, r.target_audience, r.monetization, r.replicability,
            r.confidence, r.summary, r.sources_json, r.researched_at, r.model, r.aistar, r.aistar_why,
            r.aistar_breakdown, r.op_stars, r.hidden, r.error
            FROM services s LEFT JOIN research r USING(app_id) WHERE s.app_id=?""", (sid,)).fetchone()
        if not row:
            out({'error': 'not found'}, 404)
        svc = dict(row)
        svc['sources'] = json.loads(svc.pop('sources_json') or '[]')
        svc['test_plan'] = None
        tpr = con.execute("SELECT baseline, audience, sample_size, price, success_threshold, decision_date FROM test_plan WHERE app_id=?", (sid,)).fetchone()
        if tpr:
            svc['test_plan'] = dict(zip(['baseline', 'audience', 'sample_size', 'price', 'success_threshold', 'decision_date'], tpr))
        svc['models'] = [dict(r) for r in con.execute(
            'SELECT model_slug, rank, total_requests, total_tokens, last_seen_at FROM model_hits WHERE app_id=? ORDER BY total_tokens DESC', (sid,))]
        svc['observations'] = [dict(r) for r in con.execute(
            'SELECT observed_at, total_tokens, total_requests, rank FROM observations WHERE app_id=? ORDER BY observed_at ASC LIMIT 200', (sid,))]
        out(svc)

    elif action == 'oprate':  # оценка оператора: 1-5, 0 = сброс
        sid = int(p.get('id', 0))
        stars = max(0, min(5, int(p.get('stars', 0))))
        con.execute('UPDATE research SET op_stars=? WHERE app_id=?', (stars or None, sid))
        con.commit()
        out({'ok': True, 'id': sid, 'op_stars': stars or None})

    elif action == 'evals':  # три отдельных оценки: в отборе / рейтинг / монетизация (services)
        sid = int(p.get('id', 0))
        cur = con.execute("SELECT COUNT(*) FROM services WHERE app_id=?", (sid,)).fetchone()[0]
        if not cur:
            out({'error': 'not found'}, 404)
        sel = 1 if p.get('selection') == '1' else 0
        try:
            rate = int(p.get('rating', 0))
            rate = max(1, min(5, rate)) if rate else None
        except (TypeError, ValueError):
            rate = None
        try:
            mon = int(p.get('monetization', -1))
            mon = max(0, min(100, mon)) if mon >= 0 else None
        except (TypeError, ValueError):
            mon = None
        con.execute('UPDATE services SET selection_flag=?, operator_rating=?, monetization_score=? WHERE app_id=?',
                    (sel, rate, mon, sid))
        con.commit()
        out({'ok': True, 'id': sid, 'selection_flag': sel, 'operator_rating': rate, 'monetization_score': mon})

    elif action == 'pipe':  # статус идеи в пайплайне оператора (Э2.3): жёсткие лимиты
        sid = int(p.get('id', 0))
        status = str(p.get('status', '')).strip()  # ''|inbox|validation|mvp
        if status not in ('', 'inbox', 'validation', 'mvp'):
            out({'error': f'bad status: {status}'}, 400)
        cur = con.execute("SELECT COUNT(*) FROM services WHERE app_id=?", (sid,)).fetchone()[0]
        if not cur:
            out({'error': 'not found'}, 404)
        # полная выборка текущих лимитов
        counts = dict(con.execute("""
            SELECT COALESCE(pipeline_status,'') st, COUNT(*) c FROM services
            WHERE pipeline_status IS NOT NULL AND pipeline_status != '' GROUP BY st""").fetchall())
        cur_st = con.execute("SELECT COALESCE(pipeline_status,'') FROM services WHERE app_id=?", (sid,)).fetchone()[0]
        # пересчёт лимитов так, будто target уже применён (не считаем сам sid дважды)
        c = dict(counts)
        if cur_st and cur_st in c:
            c[cur_st] = max(0, c[cur_st] - 1)
        if status:
            c[status] = c.get(status, 0) + 1
        # жёсткие лимиты (решает сервер)
        if sum(c.values()) > 10:
            out({'error': f'лимит: не больше 10 идей на проверку (сейчас {sum(c.values())-1}+1)'}, 409)
        if c.get('validation', 0) > 2:
            out({'error': 'лимит: не больше 2 идей в validation одновременно'}, 409)
        if c.get('mvp', 0) > 1:
            out({'error': 'лимит: не больше 1 идеи в MVP одновременно'}, 409)
        con.execute('UPDATE services SET pipeline_status=? WHERE app_id=?',
                    (status if status else None, sid))
        con.commit()
        out({'ok': True, 'id': sid, 'pipeline_status': status, 'counts': dict(counts)})

    elif action == 'hide':  # скрыть/вернуть проект
        sid = int(p.get('id', 0))
        hid = 1 if int(p.get('hidden', 1)) else 0
        con.execute('UPDATE research SET hidden=? WHERE app_id=?', (hid, sid))
        con.commit()
        out({'ok': True, 'id': sid, 'hidden': hid})

    elif action == 'stats':
        daily = [dict(r) for r in con.execute("""
            SELECT date(observed_at) d, SUM(total_tokens) tokens, SUM(total_requests) reqs
            FROM observations WHERE period='day' AND source='marketplace'
            GROUP BY d ORDER BY d DESC LIMIT 60""")][::-1]
        top = [dict(r) for r in con.execute("""
            SELECT s.app_id, s.title, SUM(o.total_tokens) tokens FROM observations o
            JOIN services s USING(app_id) WHERE o.period='day' AND o.source='marketplace'
            GROUP BY o.app_id ORDER BY tokens DESC LIMIT 10""")]
        models = [dict(r) for r in con.execute("""
            SELECT model_permaslug, SUM(total_tokens) tokens FROM model_hits
            GROUP BY model_permaslug ORDER BY tokens DESC LIMIT 12""")]
        totals = dict(con.execute("""SELECT (SELECT COUNT(*) FROM services) services,
            (SELECT COUNT(*) FROM research WHERE status='ok') researched,
            (SELECT COUNT(*) FROM research WHERE status='ok' AND aistar IS NOT NULL AND op_stars IS NULL AND hidden=0) pending,
            (SELECT COUNT(*) FROM research WHERE op_stars IS NOT NULL AND hidden=0) catalog,
            (SELECT COUNT(*) FROM research WHERE status='ok' AND aistar IS NOT NULL AND aistar>=4) hot""").fetchone())
        out({'daily': daily, 'top': top, 'models': models, 'totals': totals})

    elif action == 'metrics':
        out(metrics_payload(con, normalize_window(p.get('window'))))

    elif action == 'model_index':
        out(model_index_payload(con))

    elif action == 'i18n':
        out(i18n_payload(con, p.get('lang')))

    elif action == 'translate_feed':
        out(translate_batch(con, p.get('lang'), p.get('limit', 10), p.get('offset', 0)))

    elif action == 'i18n_sources':
        out(i18n_sources(con, p.get('lang'), p.get('limit', 20), p.get('offset', 0)))

    elif action == 'save_i18n':
        out(save_i18n(con, p.get('lang'), p.get('items')))

    elif action == 'translate_stats':
        out(translation_stats(con))

    elif action == 'feed_research':
        sid = int(p.get('id', 0))
        cached = con.execute("""SELECT short_description, details_json, researched_at, engine
                                FROM feed_research WHERE app_id=?
                                  AND julianday('now')-julianday(researched_at) < 0.00694""",
                             (sid,)).fetchone()
        if not p.get('force') and cached:
            out({'ok': True, 'cached': True, 'id': sid,
                 'short_description': cached['short_description'],
                 'details': json.loads(cached['details_json'])})
        result = research_service(con, sid)
        if result.get('ok'):
            details = result['details']
            con.execute("""INSERT OR REPLACE INTO feed_research
                           (app_id, short_description, details_json, researched_at, engine)
                           VALUES (?,?,?,?,?)""",
                        (sid, result['short_description'], json.dumps(details, ensure_ascii=False),
                         details['researched_at'], details['engine']))
            con.commit()
        out(result)

    elif action == 'feed_research_view':
        sid = int(p.get('id', 0))
        row = con.execute("SELECT short_description, details_json, researched_at, engine "
                          "FROM feed_research WHERE app_id=?", (sid,)).fetchone()
        if not row:
            out({'status': 'none', 'app_id': sid})
        out({'status': 'ok', 'app_id': sid,
             'short_description': row['short_description'],
             'details': json.loads(row['details_json']),
             'researched_at': row['researched_at'], 'engine': row['engine']})

    elif action == 'oss':
        # страница «Проекты»: сервисы с открытым репозиторием + метаданные репозитория
        sort_map = {
            'stars': 'COALESCE(r.stars, -1)',
            'requests': 'reqs',
            'recent': 'r.pushed_at',
            'seen': 's.first_seen_at',
            'name': 's.title',
        }
        sort_col = sort_map.get((p.get('sort') or 'stars').lower(), 'COALESCE(r.stars, -1)')
        direction = 'ASC' if str(p.get('dir', 'desc')).lower() == 'asc' else 'DESC'
        w, pr = "WHERE r.fetch_status IN ('ok','parsed') AND COALESCE(r.owner,'') <> ''", []
        if q:
            w += (" AND (s.title LIKE ? OR s.description LIKE ? OR r.repo_description LIKE ?"
                  " OR r.full_name LIKE ?)")
            pr = [f'%{q}%'] * 4
        if p.get('lang'):
            w += ' AND r.language = ?'
            pr.append(str(p['lang']))
        if p.get('host'):
            w += ' AND r.host = ?'
            pr.append(str(p['host']))
        limit = max(10, min(int(p.get('limit', 60)), 500))
        offset = max(0, int(p.get('offset', 0)))
        sql = f"""
            SELECT s.app_id, s.title, s.description, s.categories_json, s.origin_url, s.main_url,
                   s.favicon_url, s.first_seen_at, s.last_seen_at,
                   r.host, r.owner, r.repo, r.full_name, r.owner_type, r.repo_description,
                   r.homepage, r.language, r.license, r.topics_json, r.stars, r.forks,
                   r.open_issues, r.archived, r.pushed_at, r.created_at, r.fetch_status, r.fetched_at,
                   COALESCE(MAX(o.total_requests),0) AS reqs,
                   COALESCE(MAX(o.total_tokens),0) AS tokens
            FROM services s JOIN repo_info r USING(app_id)
            LEFT JOIN observations o USING(app_id)
            {w} GROUP BY s.app_id ORDER BY {sort_col} {direction}, reqs DESC
            LIMIT {limit} OFFSET {offset}"""
        rows = [dict(r) for r in con.execute(sql, pr)]
        for r in rows:
            try:
                r['categories'] = json.loads(r.get('categories_json') or '[]')
            except (ValueError, TypeError):
                r['categories'] = []
            try:
                r['topics'] = json.loads(r.pop('topics_json') or '[]')
            except (ValueError, TypeError):
                r['topics'] = []
        total = con.execute(
            f"""SELECT COUNT(*) c FROM services s JOIN repo_info r USING(app_id) {w}""",
            pr).fetchone()['c']
        langs = [r[0] for r in con.execute("""
            SELECT language FROM repo_info WHERE COALESCE(language,'')<>''
            GROUP BY language ORDER BY COUNT(*) DESC LIMIT 25""")]
        hosts = [dict(r) for r in con.execute("""
            SELECT host, COUNT(*) c FROM repo_info WHERE fetch_status IS NOT NULL
            GROUP BY host ORDER BY c DESC""")]
        enriched = dict(con.execute("""SELECT COUNT(*) total,
            SUM(fetch_status='ok') enriched, SUM(stars IS NOT NULL) with_stars FROM repo_info""").fetchone())
        out({'data': rows, 'total': total, 'languages': langs, 'hosts': hosts, 'coverage': enriched})

    elif action == 'fresh':
        # «Новые»: свежие приложения с признаками продукта (без eval/бенчмарк-обвязок)
        def _is_product(row):
            if _FRESH_NOISE.search(row['title'] or ''):
                return False
            url = (row['main_url'] or row['origin_url'] or '').strip()
            if not url.startswith('http'):
                return False
            host = re.sub(r'^https?://', '', url).split('/')[0].lower()
            if any(s in host for s in _FRESH_SKIP_HOSTS) or '.' not in host:
                return False
            return True

        days = max(1, min(int(p.get('days') or 30), 365))
        limit = max(10, min(int(p.get('limit') or 60), 500))
        rows = [dict(r) for r in con.execute("""
            SELECT s.app_id, s.title, s.openrouter_created_at AS created, s.main_url, s.origin_url,
                   s.description, s.categories_json, s.first_seen_at,
                   COALESCE(MAX(o.total_requests),0) AS req,
                   COALESCE(MAX(o.total_tokens),0) AS tokens,
                   COUNT(mh.model_permaslug) AS models,
                   r.full_name AS repo, r.stars, r.language, r.owner_type
            FROM services s
            LEFT JOIN observations o ON o.app_id = s.app_id
            LEFT JOIN model_hits mh ON mh.app_id = s.app_id
            LEFT JOIN repo_info r ON r.app_id = s.app_id
            WHERE s.openrouter_created_at >= date('now', ?)
            GROUP BY s.app_id HAVING req > 0 ORDER BY tokens DESC LIMIT 400""",
            (f'-{days} day',))]
        products = []
        for r in rows:
            if not _is_product(r):
                continue
            try:
                r['categories'] = json.loads(r.pop('categories_json') or '[]')
            except (ValueError, TypeError):
                r['categories'] = []
            products.append(r)
        week_start = con.execute("SELECT date('now','-7 day')").fetchone()[0]
        week = [r for r in products if (r['created'] or '') >= week_start]
        out({'data': products[:limit], 'total': len(products), 'days': days,
             'new_this_week': len(week), 'scanned_at': con.execute("SELECT MAX(last_seen_at) FROM services").fetchone()[0]})

    elif action == 'rank':
        ids = [int(x) for x in (p.get('ids') or []) if str(x).strip().lstrip('-').isdigit()]
        # жёсткий лимит: явный ids или параметр limit; сервер сам больше не берёт без limita
        try:
            req_limit = max(1, min(int(p.get('limit') or 6), 6))
        except (TypeError, ValueError):
            req_limit = 6
        if not ids:
            ids = [r['app_id'] for r in con.execute(
                f"SELECT app_id FROM research WHERE status='ok' AND aistar IS NULL AND hidden=0 LIMIT {req_limit}")]
        ids = ids[:req_limit]
        if not ids:
            out({'ok': True, 'ranked': 0, 'note': 'все уже отранжированы'})
        key = ''
        try:
            env = open(ENV).read()
            mkey = re.search(r'^OPENROUTER_API_KEY=(\S+)', env, re.M)
            key = mkey.group(1) if mkey else ''
        except OSError:
            pass
        if not key:
            out({'error': 'нет OPENROUTER_API_KEY'}, 500)
        results = []
        skipped = []
        giant_ids = {}
        # батчи по 15: reasoning-модель тратит токены на «раздумья»,
        # большой батч душит бюджет и content приходит пустым
        for start in range(0, len(ids), 6):
            batch = ids[start:start + 6]
            done = set()
            for attempt in range(2):  # ретрай по непрорейтнутым (умещаемся в fastcgi 120s)
                ph = ','.join('?' * len(batch))
                items = [dict(r) for r in con.execute(f"""
                    SELECT s.app_id, s.title, s.description, r.site_description,
                           r.main_feature, r.core_idea, r.target_audience, r.monetization,
                           r.summary,
                           (SELECT COALESCE(SUM(total_tokens),0) FROM observations o WHERE o.app_id=s.app_id) tokens
                    FROM research r JOIN services s USING(app_id)
                    WHERE r.status='ok' AND s.app_id IN ({ph})""", batch)]
                todo = [r for r in items if r['app_id'] not in done]
                if not todo:
                    break
                # жёсткий серверный кап: платформы-гиганты не бывают «бриллиантами»
                GIANTS = ('roblox', 'claude code', 'chatgpt', 'openai', 'anthropic', 'google',
                          'github', 'gitlab', 'steam', 'wix', 'shopify', 'slack', 'notion',
                          'microsoft', 'meta ', 'discord', 'telegram', 'notion ai', 'canva')
                for it in todo:
                    t = (it.get('title') or '').lower()
                    if any(g in t for g in GIANTS):
                        giant_ids[it['app_id']] = True
                        it['monetization'] = '[КАП: гигант-платформа, не кандидат на клон] ' + (it.get('monetization') or '')
                payload = json.dumps([{
                    'id': r['app_id'], 'name': r['title'],
                    'description': ((r['description'] or r['site_description'] or '')[:250]),
                    'main_feature': (r['main_feature'] or '')[:250],
                    'core_idea': (r['core_idea'] or '')[:150],
                    'audience': (r['target_audience'] or '')[:120],
                    'monetization': (r['monetization'] or '')[:150],
                    'research_summary': (r['summary'] or '')[:200],
                    'usage_tokens': int(r['tokens'] or 0)} for r in todo], ensure_ascii=False)
                prompt = (
                    "Ты жёсткий венчурный аналитик. ЗАДАЧА: найти «бриллианты» — AI-сервисы, которые наша "
                    "маленькая команда может РЕАЛЬНО воспроизвести как SaaS и заработать. Это НЕ конкурс "
                    "«крутых проектов»: Google и Roblox не кандидаты, даже если они велики.\n\n"
                    "Оцени КАЖДЫЙ проект по 5 осям (0-5):\n"
                    "idea — оригинальность: решает конкретную задачу нового типа, а не «ChatGPT с другим интерфейсом»\n"
                    "build — воспроизводимость: 1-2 разработчика соберут клон за 2-6 недель на публичных API "
                    "(5 = да; 1 = нужна инфраструктура гиганта, лицензии, собственные модели)\n"
                    "demand — доказанный спрос: usage_tokens (пороги: ≥1e9 = 5, ≥1e8 = 4, ≥1e7 = 3, "
                    "≥1e6 = 2, меньше = 0-1; но 0, если это разовый/подозрительный трафик)\n"
                    "money — монетизация: есть конкретные тарифы/цены (5) / вероятная модель (3) / непонятно (0-1)\n"
                    "moat — защита клона: собственные данные, workflow, интеграции, сеть (5 = есть; "
                    "1 = чистая обёртка над LLM, любой повторит за неделю)\n\n"
                    "ИТОГ stars (вычисли строго):\n"
                    "- 5★: только если среднее ≥4.5 И build ≥4 И money ≥4 И moat ≥3 — «делаем клон на этой неделе»\n"
                    "- 4★: среднее ≥3.5 И build ≥3 И money ≥3\n"
                    "- 3★: среднее ≥2.5; 2★: среднее ≥1.5; иначе 1★\n"
                    "- ЖЁСТКИЕ КАПЫ (максимум 2★ независимо от среднего): гигант-платформа или бренд "
                    "(Roblox, Wix, Steam-игры...); инфраструктура-конкурент (AI-шлюзы, API-агрегаторы); "
                    "нет понятной монетизации; «нет информации о продукте».\n\n"
                    "КАЛИБРОВКА: 5★ — это исключение, ожидай 0-1 на батч из 10; 4★ — максимум 2; "
                    "большинство проектов — 2-3★. Если сомневаешься — снижай балл.\n\n"
                    'Верни ТОЛЬКО валидный JSON без markdown: {"ratings":[{"id":<int>,'
                    '"s":{"idea":<0-5>,"build":<0-5>,"demand":<0-5>,"money":<0-5>,"moat":<0-5>},'
                    '"stars":<1-5>,"why":"вердикт до 80 символов, по-русски, с конкретикой (ниша/цена/риск)"}]}\n'
                    'Сервисы:\n' + payload)
                body = json.dumps({
                    'model': 'deepseek/deepseek-v4-flash-0731',
                    'messages': [{'role': 'user', 'content': prompt}],
                    'max_tokens': 6000, 'temperature': 0.2,
                    'reasoning': {'effort': 'low', 'exclude': True}}).encode()
                rq = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=body, headers={
                    'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key,
                    'HTTP-Referer': 'https://hotbabestube.ru/aispy', 'X-Title': 'AI Spy Radar'})
                text = ''
                try:
                    with urllib.request.urlopen(rq, timeout=90) as resp:
                        data = json.loads(resp.read())
                    msg = (data.get('choices') or [{}])[0].get('message', {})
                    text = msg.get('content') or ''
                    if not text:  # reasoning съел бюджет — пробуем вытащить JSON из reasoning
                        text = str(msg.get('reasoning') or '')
                except Exception as exc:
                    if attempt == 2:
                        skipped.extend(i for i in batch if i not in done)
                    continue
                try:
                    mm = re.search(r'\{.*\}', text, re.S)
                    rated = (json.loads(mm.group(0)).get('ratings') if mm else None) or []
                except (json.JSONDecodeError, ValueError, AttributeError):
                    if attempt == 1:  # вторая попытка тоже не удалась — помечаем пропущенными
                        skipped.extend(i for i in batch if i not in done)
                    continue
                for r in rated:
                    try:
                        s = r.get('s') or {}
                        if not isinstance(s, dict):
                            s = {}
                        subs = {}
                        for k in ('idea', 'build', 'demand', 'money', 'moat'):
                            try:
                                subs[k] = max(0, min(5, int(s.get(k) or 0)))
                            except (TypeError, ValueError):
                                subs[k] = 0
                        avg = sum(subs.values()) / 5
                        # серверная проверка по рубрике: модель могла схалтурить
                        calc = 1 if avg < 1.5 else 2 if avg < 2.5 else 3 if avg < 3.5 else 4
                        if avg >= 4.5 and subs['build'] >= 4 and subs['money'] >= 4 and subs['moat'] >= 3:
                            calc = 5
                        elif avg >= 3.5 and subs['build'] >= 3 and subs['money'] >= 3:
                            calc = max(calc, 4)
                        aid = int(r['id'])
                    except (KeyError, ValueError, TypeError):
                        continue
                    stars = max(1, min(5, int(r.get('stars') or calc)))
                    # расхождение с рубрикой больше чем на 1 — доверяем рубрике
                    if abs(stars - calc) > 1:
                        stars = calc
                    if stars and aid not in done:
                        # серверный кап на гигантов: перекрываем оценку модели
                        if aid in giant_ids:
                            stars = 2
                            why = 'КАП: гигант-платформа, не кандидат на клон'
                        else:
                            why = str(r.get('why') or '')[:160]
                        con.execute(
                            'UPDATE research SET aistar=?, aistar_why=?, aistar_breakdown=? WHERE app_id=?',
                            (stars, why, json.dumps(subs), aid))
                        con.commit()
                        done.add(aid)
                        results.append({'id': aid, 'stars': stars})
            skipped.extend(i for i in batch if i not in done)
        n = len(results)
        remaining = con.execute(
            "SELECT COUNT(*) c FROM research WHERE status='ok' AND aistar IS NULL AND hidden=0").fetchone()['c']
        if n == 0 and remaining > 0:
            out({'error': 'модель не вернула оценок (reasoning-бюджет); попробуй ещё раз',
                 'skipped': skipped}, 502)
        out({'ok': True, 'ranked': n, 'model': 'deepseek/deepseek-v4-flash-0731',
             'skipped': skipped, 'remaining': remaining})

    elif action == 'doresearch':
        # свой дешёвый ресёрч: скрап сайта + deepseek-flash → research таблица
        sid = int(p.get('id', 0))
        svc = con.execute('SELECT * FROM services WHERE app_id=?', (sid,)).fetchone()
        if not svc:
            out({'error': 'not found'}, 404)
        svc = dict(svc)
        url = svc.get('main_url') or svc.get('origin_url')
        page = {'title': '', 'description': '', 'text': '', 'url': url}
        if url:
            try:
                rq = urllib.request.Request(url, headers={
                    'User-Agent': 'Mozilla/5.0 (compatible; AISpyRadar/1.0)',
                    'Accept-Language': 'en'})
                with urllib.request.urlopen(rq, timeout=15) as resp:
                    raw = resp.read(200_000).decode('utf-8', 'ignore')
                m = re.search(r'<title[^>]*>(.*?)</title>', raw, re.S | re.I)
                page['title'] = re.sub(r'<[^>]+>', ' ', m.group(1)).strip()[:200] if m else ''
                m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', raw, re.S | re.I)
                if not m:
                    m = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]+name=["\']description["\']', raw, re.S | re.I)
                page['description'] = m.group(1).strip()[:300] if m else ''
                body = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', raw, flags=re.S | re.I)
                body = re.sub(r'<[^>]+>', ' ', body)
                page['text'] = re.sub(r'\s+', ' ', body).strip()[:3000]
            except Exception as exc:
                page['fetch_error'] = str(exc)[:150]
        key = ''
        try:
            mkey = re.search(r'^OPENROUTER_API_KEY=(\S+)', open(ENV).read(), re.M)
            key = mkey.group(1) if mkey else ''
        except OSError:
            pass
        if not key:
            out({'error': 'нет OPENROUTER_API_KEY'}, 500)
        prompt = (
            "Ты продуктовый аналитик AI-сервисов. Даёшь общую (не детальную) оценку продукта.\n"
            "ЖЁСТКИЕ ПРАВИЛА:\n"
            "1. НЕ додумывай и НЕ выдумывай факты. Если факта нет в предоставленных источниках — "
            "пиши дословно «не найдено» для этого поля, а не заполняй пробелы предположениями.\n"
            "2. Для monetization (тарифы/цена) и любых сведений о выручке/рынке/спросе — "
            "ОБЯЗАТЕЛЬНО укажи в поле sources ссылку(-и) на источник факта. "
            "Если цены/выручки в источниках нет — пиши «не найдено», цену не придумывай.\n"
            "3. Краткость важнее глубины. Верни ТОЛЬКО валидный JSON без markdown:\n"
            '{"site_title":"название","site_description":"что это, 1 предложение",'
            '"main_feature":"одна главная фишка","core_idea":"какую задачу решает, 1 предложение",'
            '"target_audience":"кто платит (если неясно — «не найдено»)",'
            '"monetization":"тарифы и цена (со ссылкой в sources; иначе «не найдено»)",'
            '"replicability":"что можно воспроизвести на публичных API, 1-2 предложения",'
            '"confidence":0,"summary":"вывод 1-2 предложения: стоит ли следить",'
            '"sources":["url источника факта", ...]}\n'
            f"OpenRouter app: {svc['title']}\n"
            f"description: {svc.get('description') or ''}\nurl: {url or ''}\n\n"
            f"Содержимое сайта: title={page['title']}; meta={page['description']}\n"
            f"TEXT: {page['text'] or '(сайт не прочитался — оцени по описанию выше)'}")
        body = json.dumps({
            'model': 'deepseek/deepseek-v4-flash-0731',
            'messages': [{'role': 'user', 'content': prompt}],
            'max_tokens': 2500, 'temperature': 0.2,
            'reasoning': {'effort': 'low', 'exclude': True}}).encode()
        rq = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=body, headers={
            'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key,
            'HTTP-Referer': 'https://hotbabestube.ru/aispy', 'X-Title': 'AI Spy Radar'})
        text = ''
        try:
            with urllib.request.urlopen(rq, timeout=85) as resp:
                data = json.loads(resp.read())
            msg = (data.get('choices') or [{}])[0].get('message', {})
            text = msg.get('content') or str(msg.get('reasoning') or '')
        except Exception as exc:
            con.execute("INSERT INTO research (app_id, researched_at, model, mode, status, error) "
                        "VALUES (?, datetime('now'), 'deepseek/deepseek-v4-flash-0731', 'site', 'error', ?) "
                        "ON CONFLICT(app_id) DO UPDATE SET researched_at=excluded.researched_at, "
                        "model=excluded.model, mode=excluded.mode, status='error', error=excluded.error",
                        (sid, f'LLM: {exc}'[:1500]))
            con.commit()
            out({'ok': False, 'error': f'LLM: {exc}'}, 200)
        try:
            mm = re.search(r'\{.*\}', text, re.S)
            d2 = json.loads(mm.group(0)) if mm else {}
            assert isinstance(d2, dict) and d2.get('main_feature')
        except (json.JSONDecodeError, ValueError, AssertionError):
            con.execute("INSERT INTO research (app_id, researched_at, model, mode, status, error) "
                        "VALUES (?, datetime('now'), 'deepseek/deepseek-v4-flash-0731', 'site', 'error', ?) "
                        "ON CONFLICT(app_id) DO UPDATE SET researched_at=excluded.researched_at, "
                        "model=excluded.model, mode=excluded.mode, status='error', error=excluded.error",
                        (sid, 'bad JSON from model'[:1500]))
            con.commit()
            out({'ok': False, 'error': 'модель вернула не-JSON, попробуй ещё раз'}, 200)
        try:
            conf = max(0, min(100, int(d2.get('confidence') or 0)))
        except (TypeError, ValueError):
            conf = 0
        con.execute("""
            INSERT INTO research (app_id, researched_at, model, mode, status, site_title,
                site_description, main_feature, core_idea, target_audience, monetization,
                replicability, confidence, summary, sources_json, error)
            VALUES (?, datetime('now'), 'deepseek/deepseek-v4-flash-0731', 'site', 'ok', ?,?,?,?,?,?,?,?,?,?,NULL)
            ON CONFLICT(app_id) DO UPDATE SET researched_at=excluded.researched_at,
                model=excluded.model, mode=excluded.mode, status='ok', site_title=excluded.site_title,
                site_description=excluded.site_description, main_feature=excluded.main_feature,
                core_idea=excluded.core_idea, target_audience=excluded.target_audience,
                monetization=excluded.monetization, replicability=excluded.replicability,
                confidence=excluded.confidence, summary=excluded.summary,
                sources_json=excluded.sources_json, error=NULL""",
            (sid, (d2.get('site_title') or '')[:200], (d2.get('site_description') or '')[:400],
             (d2.get('main_feature') or '')[:400], (d2.get('core_idea') or '')[:400],
             (d2.get('target_audience') or '')[:300], (d2.get('monetization') or '')[:300],
             (d2.get('replicability') or '')[:400], conf, (d2.get('summary') or '')[:500],
             json.dumps([x for x in [url] + ([str(u) for u in (d2.get('sources') or []) if u])
                        if x][:20])))
        con.commit()
        out({'ok': True, 'id': sid, 'main_feature': (d2.get('main_feature') or '')[:120]})

    elif action == 'testplan':  # pre-registration теста кандидата (Э3.2): один план на кандидата
        sid = int(p.get('id', 0))
        f = {k: str(p.get(k, '') or '').strip()[:300] for k in
             ('baseline', 'audience', 'sample_size', 'price', 'success_threshold', 'decision_date')}
        if not con.execute('SELECT 1 FROM services WHERE app_id=?', (sid,)).fetchone():
            out({'error': 'not found'}, 404)
        con.execute('''INSERT INTO test_plan (app_id, baseline, audience, sample_size, price,
                          success_threshold, decision_date, updated_at)
                    VALUES (?,?,?,?,?,?,?,datetime('now'))
                    ON CONFLICT(app_id) DO UPDATE SET
                        baseline=excluded.baseline, audience=excluded.audience,
                        sample_size=excluded.sample_size, price=excluded.price,
                        success_threshold=excluded.success_threshold,
                        decision_date=excluded.decision_date, updated_at=datetime('now')''',
                    (sid, f['baseline'], f['audience'], f['sample_size'], f['price'],
                     f['success_threshold'], f['decision_date']))
        con.commit()
        out({'ok': True, 'id': sid, 'test_plan': f})

    elif action == 'landing':  # пакет данных микро-лендинга кандидата (Э3.1)
        sid = int(p.get('id', 0))
        row = con.execute("""
            SELECT s.app_id, s.title, s.main_url, s.origin_url, s.favicon_url,
                   r.main_feature, r.core_idea, r.target_audience, r.monetization,
                   r.replicability, r.summary, r.confidence
            FROM services s JOIN research r USING(app_id)
            WHERE s.app_id=? AND r.status='ok'""", (sid,)).fetchone()
        if not row:
            out({'error': 'not found or not researched'}, 404)
        d = dict(row)
        # извлечение цены из монетизации (реальная цифра, если есть)
        price, price_note = '', ''
        mon = d.get('monetization') or ''
        import re as _re
        m = _re.search(r'(\d[\d\s.,]*)\s*(₽|руб|руб\.|р\.|\$|€|usd|eur|/мес|в месяц|месяц|подписк)', mon, _re.I)
        if m:
            price = m.group(0).strip().replace('\n', ' ')
            price_note = mon[m.end():].split('.')[0][:90]
        d['price'] = price
        d['price_note'] = price_note
        d['theme'] = 'Твой AI-помощник'  # mock-заголовок лендинга (заглушка под MVP)
        d['demo'] = 'mock'               # лендинг показывает интерактивный mock демо
        out({'ok': True, 'landing': d})

    elif action == 'track':  # событие аналитики микро-лендинга (Э3.1/Э3.3)
        sid = int(p.get('id', 0))
        ev  = str(p.get('event', 'view'))[:80]
        ref = str(p.get('referrer', ''))[:200]
        ua  = str(p.get('ua', ''))[:200]
        # словарь событий: view|demo_start|contact|payment|deposit|pilot /* | cta_click:LABEL
        base = ev.split(':', 1)[0]
        if base not in ('view', 'demo_start', 'contact', 'payment', 'deposit', 'pilot', 'cta_click', 'submission'):
            out({'error': f'bad event type: {base}'}, 400)
        con.execute('INSERT INTO landing_events (app_id, event, referrer, ua) VALUES (?,?,?,?)',
                    (sid, ev, ref or None, ua or None))
        con.commit()
        n = con.execute('SELECT COUNT(*) FROM landing_events WHERE app_id=?', (sid,)).fetchone()[0]
        out({'ok': True, 'id': sid, 'event': ev, 'events': n})

    elif action == 'teststatus':  # подсчёт порогов теста по событиям (Э3.3)
        sid = int(p.get('id', 0))
        rows = [r[0] for r in con.execute(
            "SELECT event FROM landing_events WHERE app_id=? ORDER BY id", (sid,))]
        def n_t(prefix):
            return sum(1 for e in rows if e == prefix or e.startswith(prefix + ':'))
        visits    = n_t('view')   # целевые визиты
        contacts  = n_t('contact')  # контакты
        payments  = n_t('payment') + n_t('deposit')  # оплаты/депозиты
        pilots    = n_t('pilot')    # пилоты (событие pilot:budget=<сумма>)
        # «сильный успех»: 3 оплаты/депозита ИЛИ 5 пилотов с датой и бюджетом
        pilots_with_meta = sum(1 for e in rows if e.startswith('pilot:') and 'budget=' in e)
        # пороги
        passed   = (visits >= 100) or (contacts >= 20)
        strong   = (payments >= 3) or (pilots >= 5)
        # нет порога за 72ч → 1 смена оффера/канала, затем kill/park (операторский план; тут — флаг-рекомендация)
        # кол-во смен оффера/канала логируется как submission:offer_change / submission:channel_change
        swaps = n_t('submission')
        out({'ok': True, 'id': sid, 'thresholds': {
            'visits': visits, 'visits_target': 100,
            'contacts': contacts, 'contacts_target': 20,
            'payments': payments, 'payments_strong': 3,
            'pilots': pilots, 'pilots_strong': 5, 'pilots_with_budget_date': pilots_with_meta,
            'passed': passed, 'strong': strong,
            'offer_channel_swaps': swaps}})

    else:
        out({'error': 'unknown action'}, 400)


if __name__ == '__main__':
    main()

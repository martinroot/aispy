"""Manual-triggered, deterministic research for AISpy feed cards.

No LLM and no automatic clarification requests: all facts come from the service row,
its GitHub metadata, OpenRouter model_hits, the site itself and a small web search.
"""
from __future__ import annotations

import html
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from radar.translate import translate_one

UA = 'Mozilla/5.0 (compatible; AISpyRadar/1.0; +https://aispy.click)'


def _clean(value, limit=400):
    return re.sub(r'\s+', ' ', html.unescape(str(value or ''))).strip()[:limit]


_RU_CACHE = {}


def ru(text, limit=300):
    """Translate prose to Russian; keep product names/models/URLs untouched on failure."""
    text = _clean(text, limit)
    if not text:
        return ''
    if text in _RU_CACHE:
        return _RU_CACHE[text][:limit]
    cyrillic = len(re.findall(r'[А-Яа-яЁё]', text))
    latin = len(re.findall(r'[A-Za-z]', text))
    if cyrillic and cyrillic >= latin:
        _RU_CACHE[text] = text
        return text[:limit]
    try:
        translated = _clean(translate_one(text, 'ru'), limit)
    except Exception:
        translated = text
    _RU_CACHE[text] = translated
    return translated[:limit]


def _fmt(n):
    n = int(n or 0)
    if n >= 1_000_000:
        return f'{n / 1_000_000:.1f}M'
    if n >= 1_000:
        return f'{n / 1_000:.1f}K'
    return str(n)


def fetch_site(url, timeout=12):
    out = {'url': url or '', 'title': '', 'description': '', 'text': '', 'error': ''}
    if not url or not str(url).startswith('http'):
        out['error'] = 'нет URL'
        return out
    try:
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en'})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(200_000).decode('utf-8', 'ignore')
        m = re.search(r'<title[^>]*>(.*?)</title>', raw, re.S | re.I)
        out['title'] = _clean(m.group(1), 200) if m else ''
        m = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', raw, re.S | re.I)
        if not m:
            m = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]+name=["\']description["\']', raw, re.S | re.I)
        out['description'] = _clean(m.group(1), 300) if m else ''
        body = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', raw, flags=re.S | re.I)
        body = re.sub(r'<[^>]+>', ' ', body)
        out['text'] = _clean(body, 1200)
    except Exception as exc:
        out['error'] = str(exc)[:150]
    return out


def search_materials(title, url, limit=5):
    query = ' '.join([str(title or ''), 'AI', 'OpenRouter']).strip()
    if not query:
        return []
    target = 'https://lite.duckduckgo.com/lite/?q=' + urllib.parse.urlencode({'q': query})[2:]
    try:
        req = urllib.request.Request(target, headers={'User-Agent': UA})
        raw = urllib.request.urlopen(req, timeout=15).read().decode('utf-8', 'ignore')
    except Exception:
        return []
    links = re.findall(
        r'<a[^>]+href="([^"]+)"[^>]+class=[\'\"]result-link[\'\"]>(.*?)</a>', raw, re.S | re.I)
    results = []
    for href, label in links[:limit]:
        m = re.search(r'uddg=([^&]+)', href)
        real = urllib.parse.unquote(m.group(1)) if m else ('https:' + href if href.startswith('//') else href)
        snippet_match = re.search(
            r"class=['\"]result-snippet['\"]>(.*?)</td>", raw[raw.find(label) if label in raw else 0:], re.S | re.I)
        snippet = _clean(re.sub(r'<[^>]+>', ' ', snippet_match.group(1)), 220) if snippet_match else ''
        host = urllib.parse.urlparse(real).hostname or ''
        results.append({'title': _clean(re.sub(r'<[^>]+>', ' ', label), 160),
                        'url': real[:500], 'host': host, 'snippet': snippet})
    return results


def model_rows(con, app_id, limit=5):
    return [dict(r) for r in con.execute("""
        SELECT model_permaslug AS model, total_tokens AS tokens,
               total_requests AS requests, rank
        FROM model_hits WHERE app_id=? ORDER BY total_tokens DESC LIMIT ?
    """, (app_id, limit))]


def repo_row(con, app_id):
    row = con.execute("""SELECT full_name, repo_description, language, license, stars, forks,
                         topics_json, homepage, pushed_at FROM repo_info WHERE app_id=?""",
                      (app_id,)).fetchone()
    if not row:
        return {}
    item = dict(row)
    try:
        item['topics'] = json.loads(item.pop('topics_json') or '[]')[:8]
    except (ValueError, TypeError):
        item['topics'] = []
    return item


def short_description(facts):
    service, site, materials, models, repo = (facts[k] for k in
                                              ('service', 'site', 'materials', 'models', 'repo'))
    title = str(service.get('title') or 'Проект')
    base = ru(service.get('description') or site.get('description') or repo.get('repo_description') or '', 220)
    parts = [f"{title}: {base or 'описание не найдено'}"]
    if site.get('title'):
        parts.append(f"сайт — {ru(site['title'], 120)}")
    elif site.get('error'):
        parts.append('сайт не прочитан')
    hosts = list(dict.fromkeys(m.get('host') for m in materials if m.get('host')))[:3]
    parts.append('материалы — ' + (', '.join(hosts) if hosts else 'не найдены'))
    names = [m['model'].split('/')[-1] for m in models if m.get('model')][:3]
    parts.append('модели — ' + (', '.join(names) if names else 'не найдены'))
    if repo.get('full_name'):
        parts.append(f"код — {repo['full_name']}" + (f", {repo['stars']} ★" if repo.get('stars') else ''))
    parts.append(f"сигнал — {_fmt(service.get('reqs'))} запросов, {_fmt(service.get('tokens'))} токенов")
    if service.get('first_seen_at'):
        parts.append('в радаре с ' + str(service['first_seen_at'])[:10])
    text = re.sub(r'\s+', ' ', '. '.join(parts)).strip()
    if len(text) > 400:
        text = text[:397].rstrip() + '...'
    extras = []
    if repo.get('topics'):
        extras.append('темы: ' + ', '.join(repo['topics'][:4]))
    if repo.get('language'):
        extras.append('язык: ' + str(repo['language']))
    if site.get('text'):
        extras.append('на сайте: ' + ru(site['text'], 120))
    for extra in extras:
        if len(text) >= 330:
            break
        room = 400 - len(text) - 2
        text += '. ' + extra[:max(0, room)]
    if len(text) < 300:
        text += '. Уточнения только вручную; дополнительные подтверждённые сведения не найдены.'
    if len(text) > 400:
        text = text[:397].rstrip() + '...'
    return text


def research_service(con, app_id):
    row = con.execute("""SELECT s.*, ri.repo_description AS repo_desc, ri.stars AS repo_stars,
                         COALESCE((SELECT MAX(o.total_tokens) FROM observations o
                                   WHERE o.app_id=s.app_id AND o.period='day'
                                     AND o.source='marketplace'),0) AS tokens,
                         COALESCE((SELECT MAX(o.total_requests) FROM observations o
                                   WHERE o.app_id=s.app_id AND o.period='day'
                                     AND o.source='marketplace'),0) AS reqs
                         FROM services s LEFT JOIN repo_info ri USING(app_id) WHERE s.app_id=?""",
                      (app_id,)).fetchone()
    if not row:
        return {'ok': False, 'error': 'not found', 'status': 404}
    service = dict(row)
    service['description'] = _clean(service.get('description') or service.get('repo_desc') or '', 300)
    url = service.get('main_url') or service.get('origin_url') or ''
    site = fetch_site(url)
    materials = search_materials(service.get('title'), url)
    models = model_rows(con, app_id)
    repo = repo_row(con, app_id)
    # всё описательное — на русском; имена продуктов, модели, домены и URL остаются как есть
    site['title'] = ru(site.get('title'), 200)
    site['description'] = ru(site.get('description'), 300)
    for material in materials[:3]:
        material['snippet'] = ru(material.get('snippet'), 220)
    if repo.get('repo_description'):
        repo['repo_description'] = ru(repo['repo_description'], 300)
    service['description'] = ru(service.get('description'), 300)
    facts = {'service': service, 'site': site, 'materials': materials, 'models': models, 'repo': repo}
    short = short_description(facts)
    details = {
        'site': site,
        'materials': materials,
        'models': models,
        'repo': repo,
        'service': {k: service.get(k) for k in
                    ('app_id', 'title', 'description', 'main_url', 'origin_url', 'source_code_url',
                     'first_seen_at', 'last_seen_at')},
        'note': 'Уточнения только вручную. Автоматических уточняющих запросов нет.',
        'engine': 'deterministic-v1',
        'researched_at': datetime.now(timezone.utc).isoformat(),
    }
    return {'ok': True, 'status': 200, 'short_description': short, 'details': details}

"""Manual-triggered, deterministic research for AISpy feed cards.

No LLM and no automatic clarification requests: all facts come from the service row,
its GitHub metadata, OpenRouter model_hits, the site itself and a small web search.
"""
from __future__ import annotations

import base64
import html
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from radar.translate import translate_one, TAG_LABELS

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


def fetch_readme(full_name, timeout=10):
    if not full_name or '/' not in str(full_name):
        return ''
    for branch in ('main', 'master'):
        url = f'https://raw.githubusercontent.com/{full_name}/{branch}/README.md'
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            raw = urllib.request.urlopen(req, timeout=timeout).read(120_000).decode('utf-8', 'ignore')
            text = re.sub(r'<[^>]+>', ' ', raw)
            return _clean(text, 1600)
        except Exception:
            continue
    return ''


def _bing_real_url(href):
    href = html.unescape(href or '')
    m = re.search(r'[?&]u=a1([A-Za-z0-9_\-]+)', href)
    if m:
        raw = m.group(1) + '=' * (-len(m.group(1)) % 4)
        try:
            return base64.b64decode(raw).decode('utf-8', 'ignore')
        except Exception:
            pass
    return href


def search_materials(title, url, limit=8):
    title = str(title or '').strip()
    if not title:
        return []
    host = urllib.parse.urlparse(str(url or '')).hostname or ''
    queries = [f'{title} AI', f'{title} features', f'{title} {host}'.strip()]
    results, seen = [], set()

    def add(real, label, snippet):
        real = (real or '').strip()[:500]
        if not real or real in seen:
            return
        host = urllib.parse.urlparse(real).hostname or ''
        if any(host.endswith(x) for x in ('bing.com', 'google.com', 'duckduckgo.com', 'yandex.ru', 'mail.ru')):
            return
        clean_title = _clean(re.sub(r'<[^>]+>', ' ', label), 160)
        clean_snippet = _clean(re.sub(r'<[^>]+>', ' ', snippet), 220)
        hay = (clean_title + ' ' + clean_snippet).lower()
        tokens = {w for w in re.findall(r'[a-z0-9]{4,}', title.lower())}
        if not (any(t in hay for t in tokens) or re.search(r'\b(ai|openrouter|llm|model|app|tool|github)\b', hay)):
            return
        seen.add(real)
        results.append({'title': clean_title,
                        'url': real,
                        'host': host,
                        'snippet': clean_snippet})

    for query in queries:
        target = 'https://www.bing.com/search?q=' + urllib.parse.urlencode({'q': query})[2:]
        try:
            req = urllib.request.Request(target, headers={'User-Agent': UA})
            raw = urllib.request.urlopen(req, timeout=12).read().decode('utf-8', 'ignore')
        except Exception:
            continue
        blocks = re.findall(r'<h2><a[^>]+href="([^"]+)"[^>]*>(.*?)</a></h2>.*?<div class="b_caption">(.*?)</div>',
                            raw, re.S | re.I)
        for href, label, caption in blocks[:limit]:
            snippet = re.search(r'<p[^>]*>(.*?)</p>', caption, re.S | re.I)
            add(_bing_real_url(href), label, snippet.group(1) if snippet else '')
        if len(results) >= limit:
            return results[:limit]

    for query in queries:
        target = 'https://lite.duckduckgo.com/lite/?q=' + urllib.parse.urlencode({'q': query})[2:]
        try:
            req = urllib.request.Request(target, headers={'User-Agent': UA})
            raw = urllib.request.urlopen(req, timeout=12).read().decode('utf-8', 'ignore')
        except Exception:
            continue
        if 'anomaly' in raw.lower():
            continue
        links = re.findall(r'<a[^>]+href="([^"]+)"[^>]+class=[\'\"]result-link[\'\"]>(.*?)</a>', raw, re.S | re.I)
        for href, label in links:
            m = re.search(r'uddg=([^&]+)', href)
            real = urllib.parse.unquote(m.group(1)) if m else ('https:' + href if href.startswith('//') else href)
            snippet_match = re.search(r"class=['\"]result-snippet['\"]>(.*?)</td>",
                                      raw[raw.find(label) if label in raw else 0:], re.S | re.I)
            add(real, label, snippet_match.group(1) if snippet_match else '')
            if len(results) >= limit:
                return results[:limit]
    return results[:limit]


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


MODEL_HINTS = [
    (r'(video|veo|kling|runway|seedance|hailuo|wan-?2|flux-?3-video)', 'генерация и обработка видео'),
    (r'(image|flux|seedream|recraft|gpt-image|gemini-.*image|dall|imagen)', 'генерация изображений'),
    (r'(tts|speech|voice|whisper|transcribe|asr|elevenlabs|audio|music|suno|chirp|parakeet)', 'речь, озвучка и транскрипция'),
    (r'(embed|rerank|bge|e5|voyage|embedding)', 'поиск, эмбеддинги и ранжирование'),
    (r'(coder|code|devstral|codestral|deepseek-v4|qwen3-coder|claude-code|solar-mini)', 'помощь в программировании'),
    (r'(roleplay|character|companion|janitor|muse)', 'ролевые диалоги и персонажи'),
    (r'(reasoning|r1|o3|thinking|grok-4)', 'аналитика и сложные рассуждения'),
    (r'(chat|gpt-6|claude-sonnet|gemini|glm|mimo|kimi|deepseek-chat|solar)', 'чат и диалоговый помощник'),
]
TEXT_HINTS = [
    (r'\b(code|coding|developer|programming|ide|terminal|github|repo)\b', 'инструмент для разработчиков'),
    (r'\b(image|photo|picture|picture|design|avatar)\b', 'работа с изображениями'),
    (r'\b(video|film|movie|clip)\b', 'работа с видео'),
    (r'\b(audio|voice|speech|music|podcast|transcri)\b', 'аудио и речь'),
    (r'\b(search|research|knowledge|database|rag|retriev|analyt)\b', 'поиск и аналитика'),
    (r'\b(write|writing|essay|blog|copy|document|legal|contract)\b', 'тексты и документация'),
    (r'\b(chat|assistant|companion|roleplay|character)\b', 'чат и компаньон'),
    (r'\b(educat|learn|tutor|homework|study|course)\b', 'обучение и репетиторство'),
    (r'\b(recipe|cook|food|kitchen)\b', 'рецепты и кулинария'),
    (r'\b(crawler|crawl|scrap|parser|parse|dataset)\b', 'сбор и разбор данных'),
    (r'\b(playground|sandbox|demo|experiment)\b', 'экспериментальная площадка'),
    (r'\b(paper|pdf|scanner|document|ocr)\b', 'работа с документами'),
    (r'\b(digital twin| twin|аватар|персонаж)\b', 'цифровые двойники и аватары'),
]


def infer_purpose(facts):
    """Reconstruct plausibly what the app does from indirect signals, in Russian."""
    service, site, materials, models, repo = (facts[k] for k in
                                              ('service', 'site', 'materials', 'models', 'repo'))
    model_names = ' '.join(str(m.get('model') or '') for m in models).lower()
    evidence = ' '.join(str(x or '') for x in (
        service.get('title'), service.get('description'), site.get('title'), site.get('description'),
        site.get('text'), repo.get('repo_description'), ' '.join(repo.get('topics') or []),
        str(facts.get('readme') or ''),
        ' '.join(f"{m.get('title')} {m.get('snippet')}" for m in materials),
    )).lower()
    tags = ' '.join(str(TAG_LABELS.get(t, str(t).replace('-', ' '))) for t in (service.get('categories') or [])).lower()

    found = []
    def add_hint(label):
        words = {w for w in re.findall(r'[а-яё]{4,}', label.lower())}
        if label in found or any(words & {w for w in re.findall(r'[а-яё]{4,}', x.lower())} for x in found):
            return
        found.append(label)

    for pattern, label in MODEL_HINTS:
        if re.search(pattern, model_names):
            add_hint(label)
    for pattern, label in TEXT_HINTS:
        if re.search(pattern, evidence):
            add_hint(label)
    for pattern, label in MODEL_HINTS + TEXT_HINTS:
        if re.search(pattern, tags):
            add_hint(label)
    if not found and models:
        found.append('работа с моделями ИИ через OpenRouter')
    return found[:3]


def short_description(facts):
    service, site, materials, models, repo = (facts[k] for k in
                                              ('service', 'site', 'materials', 'models', 'repo'))
    title = str(service.get('title') or 'Проект')
    purpose = infer_purpose(facts)
    base = ru(service.get('description') or site.get('description') or repo.get('repo_description') or '', 220)
    if base:
        primary = base
    elif purpose:
        primary = 'предположительно ' + ', '.join(purpose)
    else:
        primary = 'назначение восстановлено по косвенным признакам не было'
    parts = [f"{title}: {primary}"]
    if base and purpose:
        parts.append('по сигналам — ' + ', '.join(purpose))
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
    tok = int(service.get('tokens') or 0)
    vol = 'высокий' if tok >= 10**9 else 'умеренный' if tok >= 10**7 else 'низкий'
    parts.append(f"сигнал — {_fmt(service.get('reqs'))} запросов, {_fmt(tok)} токенов ({vol} объём)")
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
    if facts.get('readme'):
        extras.append('в README: ' + ru(facts['readme'], 120))
    for extra in extras:
        if len(text) >= 330:
            break
        room = 400 - len(text) - 2
        text += '. ' + extra[:max(0, room)]
    if len(text) < 300:
        hint = ', '.join(purpose) if purpose else 'доступных косвенных признаков недостаточно'
        text += f'. Вывод по косвенным признакам: {hint}; уточнения только вручную.'
    if len(text) < 300:
        text += '. Оценка построена по названию, моделям, объёму сигнала и найденным материалам; прямые подтверждения пока не получены.'
    if len(text) > 400:
        text = text[:397].rstrip() + '...'
    return text


def research_service(con, app_id):
    row = con.execute("""SELECT s.*, ri.repo_description AS repo_desc, ri.stars AS repo_stars,
                         COALESCE((SELECT MAX(o.total_tokens) FROM observations o
                                   WHERE o.app_id=s.app_id AND o.period='day'
                                     AND o.source='marketplace'),
                                  (SELECT MAX(o2.total_tokens) FROM observations o2
                                   WHERE o2.app_id=s.app_id),0) AS tokens,
                         COALESCE((SELECT MAX(o.total_requests) FROM observations o
                                   WHERE o.app_id=s.app_id AND o.period='day'
                                     AND o.source='marketplace'),
                                  (SELECT MAX(o2.total_requests) FROM observations o2
                                   WHERE o2.app_id=s.app_id),0) AS reqs
                         FROM services s LEFT JOIN repo_info ri USING(app_id) WHERE s.app_id=?""",
                      (app_id,)).fetchone()
    if not row:
        return {'ok': False, 'error': 'not found', 'status': 404}
    service = dict(row)
    try:
        service['categories'] = json.loads(service.get('categories_json') or '[]')
    except (ValueError, TypeError):
        service['categories'] = []
    service['description'] = _clean(service.get('description') or service.get('repo_desc') or '', 300)
    url = service.get('main_url') or service.get('origin_url') or ''
    site = fetch_site(url)
    materials = search_materials(service.get('title'), url)
    models = model_rows(con, app_id)
    repo = repo_row(con, app_id)
    readme = fetch_readme(repo.get('full_name')) if repo.get('full_name') else ''
    # всё описательное — на русском; имена продуктов, модели, домены и URL остаются как есть
    site['title'] = ru(site.get('title'), 200)
    site['description'] = ru(site.get('description'), 300)
    for material in materials[:3]:
        material['snippet'] = ru(material.get('snippet'), 220)
    if repo.get('repo_description'):
        repo['repo_description'] = ru(repo['repo_description'], 300)
    service['description'] = ru(service.get('description'), 300)
    facts = {'service': service, 'site': site, 'materials': materials, 'models': models,
             'repo': repo, 'readme': readme}
    short = short_description(facts)
    details = {
        'site': site,
        'materials': materials,
        'models': models,
        'repo': repo,
        'readme': ru(readme, 900),
        'service': {k: service.get(k) for k in
                    ('app_id', 'title', 'description', 'main_url', 'origin_url', 'source_code_url',
                     'first_seen_at', 'last_seen_at')},
        'note': 'Уточнения только вручную. Автоматических уточняющих запросов нет.',
        'engine': 'deterministic-v1',
        'researched_at': datetime.now(timezone.utc).isoformat(),
    }
    return {'ok': True, 'status': 200, 'short_description': short, 'details': details}

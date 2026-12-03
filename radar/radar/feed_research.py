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
from radar.github_research import analyze_repo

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


def search_materials(title, url, models=None, limit=8):
    title = str(title or '').strip()
    if not title:
        return []
    host = urllib.parse.urlparse(str(url or '')).hostname or ''
    model = ''
    for item in models or []:
        if item.get('model'):
            model = str(item['model']).split('/')[-1]
            break
    queries = [f'{title} AI', f'{title} features', f'{title} {host}'.strip()]
    if model:
        queries.insert(0, f'{model} speech transcription use case' if re.search(r'speech|tts|stt', model, re.I)
                       else f'{model} model use case')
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


CONCEPTS = [
    (r'(\bstt\b|speech-to-text|transcri|речь в текст|расшифр)',
     'Сервис распознаёт речь и превращает аудио в текст: расшифровки встреч, звонков, интервью, субтитры и структурированные заметки.',
     'Бизнес-идея — платные минуты транскрипции или подписка для команд, колл-центров и медиа, которым нужен поиск по аудио.'),
    (r'(\btts\b|text-to-speech|озвуч|синтез речи)',
     'Сервис озвучивает текст на естественных голосах: аудиокниги, ролики, объявления и доступность контента.',
     'Бизнес-идея — платные символы/минуты озвучки или подписка для маркетинга, E-learning и медиа.'),
    (r'(recipe|cook|kitchen|food|рецепт|кулин)',
     'Сервис помогает с рецептами: подбор блюд по ингредиентам, шаги приготовления и планы питания.',
     'Бизнес-идея — подписка на персональные планы меню и интеграция с продуктовыми сервисами.'),
    (r'(image|изображ|фото|avatar|аватар)',
     'Инструмент генерирует и редактирует изображения для контента, дизайна и рекламных креативов.',
     'Бизнес-идея — кредиты на генерацию или подписка для маркетологов и дизайнеров.'),
    (r'(video|видео|clip|ролик)',
     'Инструмент создаёт и монтирует видео/ролики из текста или исходников для соцсетей и рекламы.',
     'Бизнес-идея — платные рендеры и подписка для контент-команд.'),
    (r'(coder|code|programming|разработ|ide|terminal)',
     'Помощник для разработки: генерация и объяснение кода, рефакторинг, отладка и работа с репозиторием.',
     'Бизнес-идея — подписка для команд разработчиков или платные лицензии на ускорение спринтов.'),
    (r'(embed|rerank|search|поиск|rag|retriev|аналитик)',
     'Сервис ищет и структурирует знания: эмбеддинги, ранжирование и ответы по базе документов.',
     'Бизнес-идея — SaaS для корпоративного поиска, поддержки и аналитики.'),
    (r'(roleplay|character|companion|персонаж|ролев)',
     'Платформа диалогов с персонажами и ролевыми сценариями для развлечения и обучения.',
     'Бизнес-идея — подписка и внутренние кредиты на диалоги.'),
    (r'(chat|assistant|diалог|помощник|support)',
     'Чат-помощник для диалогов, ответов и автоматизации рутинных задач.',
     'Бизнес-идея — подписка для поддержки, продаж и внутренней продуктивности.'),
]


def build_concept(facts):
    service, site, materials, models, repo = (facts[k] for k in
                                              ('service', 'site', 'materials', 'models', 'repo'))
    github = facts.get('github') or {}
    signals = github.get('signals') or []
    if signals:
        concept = 'Репозиторий реализует: ' + '; '.join(signals[:2]) + '.'
        business = 'Бизнес-идея — платный доступ или подписка на автоматизацию: ' + signals[0].lower() + '.'
        return concept, business
    strong = ' '.join(str(x or '') for x in (
        service.get('title'), ' '.join(m.get('model') or '' for m in models),
        str(github.get('description') or ''),
    )).lower()
    medium = ' '.join(str(x or '') for x in (
        service.get('description'), site.get('title'), site.get('description'),
        repo.get('repo_description'), ' '.join(repo.get('topics') or []),
    )).lower()
    weak = ' '.join(str(x or '') for x in (
        site.get('text'), ' '.join(f"{m.get('title')} {m.get('snippet')}" for m in materials),
        str(facts.get('readme') or ''), str(github.get('readme') or '')[:1200],
    )).lower()
    for evidence in (strong, medium, weak):
        for pattern, concept, business in CONCEPTS:
            if re.search(pattern, evidence):
                return concept, business
    return ('ИИ-инструмент, который использует модели OpenRouter для автоматизации узкой задачи.',
            'Бизнес-идея — позиционировать его как небольшой SaaS с платой за результат или подпиской.')


def infer_purpose(facts):
    """Reconstruct plausibly what the app does from indirect signals, in Russian."""
    service, site, materials, models, repo = (facts[k] for k in
                                              ('service', 'site', 'materials', 'models', 'repo'))
    model_names = ' '.join(str(m.get('model') or '') for m in models).lower()
    evidence = ' '.join(str(x or '') for x in (
        service.get('title'), service.get('description'), site.get('title'), site.get('description'),
        site.get('text'), repo.get('repo_description'), ' '.join(repo.get('topics') or []),
        str(facts.get('readme') or ''), str((facts.get('github') or {}).get('readme') or '')[:1200],
        ' '.join((facts.get('github') or {}).get('signals') or []),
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
    if not found:
        found.append('ИИ-инструмент на базе моделей OpenRouter')
    return found[:3]


def short_description(facts):
    service, site, materials, models, repo = (facts[k] for k in
                                              ('service', 'site', 'materials', 'models', 'repo'))
    title = str(service.get('title') or 'Проект')
    concept, business = build_concept(facts)
    purpose = infer_purpose(facts)
    base = ru(service.get('description') or site.get('description') or repo.get('repo_description') or '', 180)

    parts = [f"{title}: {concept}"]
    if base and base.lower() not in concept.lower():
        parts.append('по данным сервиса: ' + base)
    parts.append(business)
    if purpose:
        parts.append('сигналы — ' + ', '.join(purpose))
    names = [m['model'].split('/')[-1] for m in models if m.get('model')][:2]
    if names:
        parts.append('модель — ' + ', '.join(names))
    tok = int(service.get('tokens') or 0)
    vol = 'высокий' if tok >= 10**9 else 'умеренный' if tok >= 10**7 else 'низкий'
    parts.append(f"сигнал — {_fmt(service.get('reqs'))} запросов, {_fmt(tok)} токенов ({vol} объём)")
    if service.get('first_seen_at'):
        parts.append('в радаре с ' + str(service['first_seen_at'])[:10])

    text = re.sub(r'\s+', ' ', '. '.join(str(p).rstrip('. ') for p in parts if p)).strip() + '.'
    if len(text) > 400:
        text = text[:397].rstrip() + '...'

    extras = []
    hosts = list(dict.fromkeys(m.get('host') for m in materials if m.get('host')))[:2]
    if hosts:
        extras.append('материалы: ' + ', '.join(hosts))
    if repo.get('topics'):
        extras.append('темы: ' + ', '.join(repo['topics'][:3]))
    if site.get('title'):
        extras.append('сайт: ' + ru(site['title'], 90))
    if facts.get('readme'):
        extras.append('README: ' + ru(facts['readme'], 90))
    for extra in extras:
        if len(text) >= 330:
            break
        text += '. ' + extra[:max(0, 400 - len(text) - 2)]

    if len(text) < 300:
        text += '. Оценка по названию, моделям и найденным материалам; уточнения только вручную.'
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
    # убираем технический мусор GitHub UI из описаний
    boilerplate = re.compile(r'примите участие в разработке.{0,200}?github\.?|join in development.{0,200}?github\.?|contribute( to| in)? .{0,200}?github\.?|создав указанную запись.{0,80}', re.I | re.S)
    service['description'] = re.sub(boilerplate, '', _clean(service.get('description') or service.get('repo_desc') or '', 300)).strip()
    url = service.get('main_url') or service.get('origin_url') or ''
    site = fetch_site(url)
    models = model_rows(con, app_id)
    materials = search_materials(service.get('title'), url, models)
    repo = repo_row(con, app_id)
    if repo.get('repo_description'):
        repo['repo_description'] = re.sub(boilerplate, '', repo['repo_description']).strip()
    github = analyze_repo(repo.get('full_name')) if repo.get('full_name') else {}
    readme = fetch_readme(repo.get('full_name')) if repo.get('full_name') else ''
    # всё описательное — на русском; имена продуктов, модели, домены и URL остаются как есть
    site['title'] = ru(site.get('title'), 200)
    site['description'] = ru(site.get('description'), 300)
    for material in materials[:3]:
        material['snippet'] = ru(material.get('snippet'), 220)
    if repo.get('repo_description'):
        repo['repo_description'] = re.sub(boilerplate, '', ru(repo['repo_description'], 300)).strip()
    for text_key in ('description',):
        if site.get(text_key):
            site[text_key] = re.sub(boilerplate, '', site[text_key]).strip()
    if github.get('description'):
        github['description'] = re.sub(boilerplate, '', ru(github['description'], 300)).strip()
    if github.get('readme'):
        github['readme'] = ru(github['readme'], 900)
    service['description'] = re.sub(boilerplate, '', ru(service.get('description'), 300)).strip()
    facts = {'service': service, 'site': site, 'materials': materials, 'models': models,
             'repo': repo, 'readme': readme, 'github': github}
    concept, business = build_concept(facts)
    short = short_description(facts)
    details = {
        'concept': concept,
        'business_idea': business,
        'site': site,
        'materials': materials,
        'models': models,
        'repo': repo,
        'github': github,
        'readme': ru(readme, 900),
        'service': {k: service.get(k) for k in
                    ('app_id', 'title', 'description', 'main_url', 'origin_url', 'source_code_url',
                     'first_seen_at', 'last_seen_at')},
        'note': 'Уточнения только вручную. Автоматических уточняющих запросов нет.',
        'engine': 'deterministic-v1',
        'researched_at': datetime.now(timezone.utc).isoformat(),
    }
    return {'ok': True, 'status': 200, 'short_description': short, 'details': details}

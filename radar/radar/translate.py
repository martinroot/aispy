"""Mass translation of short AISpy project descriptions (public MT + manual edits)."""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone

LANG_NAMES = {
    'en': 'English', 'ru': 'Russian', 'es': 'Spanish', 'de': 'German',
    'fr': 'French', 'it': 'Italian', 'pt': 'Portuguese', 'zh': 'Chinese',
    'ja': 'Japanese', 'ko': 'Korean', 'tr': 'Turkish', 'uk': 'Ukrainian',
}

TAG_LABELS = {
    'cli-agent': 'CLI agent', 'personal-agent': 'personal agent',
    'general-chat': 'chat assistant', 'roleplay': 'roleplay companion',
    'cloud-agent': 'cloud agent', 'programming-app': 'developer tool',
    'game': 'AI game', 'video-gen': 'video generator',
    'image-gen': 'image generator', 'audio-gen': 'audio tool',
    'native-app-builder': 'app builder', 'ide-extension': 'IDE extension',
    'writing-assistant': 'writing assistant', 'creative-writing': 'creative writing',
    'legal': 'legal assistant',
}

_MT_EMAIL = 'aispy-feed@users.noreply.github.com'


def norm_lang(value) -> str:
    lang = str(value or 'en').lower().split('-')[0]
    return lang if lang in LANG_NAMES else 'en'


def source_text(con, row) -> str:
    raw = re.sub(r'\s+', ' ', str(row['description'] or row['repo_description'] or '')).strip()
    if raw:
        return raw[:300]

    try:
        tags = json.loads(row['categories_json'] or '[]')
    except (ValueError, TypeError):
        tags = []
    names = [TAG_LABELS.get(t, str(t).replace('-', ' ')) for t in tags[:2]]
    models = [r[0] for r in con.execute(
        "SELECT model_permaslug FROM model_hits WHERE app_id=? ORDER BY total_tokens DESC LIMIT 2",
        (row['app_id'],))]
    host = ''
    try:
        host = urllib.parse.urlparse(str(row['main_url'] or row['origin_url'] or '')).hostname or ''
    except ValueError:
        pass
    parts = [str(row['title'] or 'AI project')]
    if names:
        parts.append(', '.join(names))
    if models:
        parts.append('uses ' + ', '.join(m.split('/')[-1] for m in models))
    if host:
        parts.append(host)
    parts.append('first seen ' + str(row['first_seen_at'] or '')[:10])
    return re.sub(r'\s+', ' ', ' — '.join(parts)).strip()[:300]


def translate_one(text: str, lang: str) -> str:
    """MyMemory public MT. Returns translated string; raises on quota/network errors."""
    url = 'https://api.mymemory.translated.net/get?' + urllib.parse.urlencode({
        'q': text, 'langpair': 'en|' + lang, 'de': _MT_EMAIL,
    })
    with urllib.request.urlopen(url, timeout=20) as response:
        data = json.load(response)
    if int(data.get('responseStatus') or 0) != 200:
        raise RuntimeError(str(data.get('responseDetails') or 'translation failed')[:120])
    translated = str(data.get('responseData', {}).get('translatedText') or '')
    if not translated or translated.lower() == 'mymemory quota finished':
        raise RuntimeError('empty translation / quota')
    return translated[:400]


def pending_rows(con, lang: str, limit: int, offset: int):
    return con.execute("""
        SELECT s.app_id, s.title, s.description, ri.repo_description,
               s.categories_json, s.first_seen_at, s.main_url, s.origin_url
        FROM services s LEFT JOIN repo_info ri USING(app_id)
        WHERE NOT EXISTS (SELECT 1 FROM service_i18n i
                          WHERE i.app_id=s.app_id AND i.lang=?)
        ORDER BY s.first_seen_at DESC LIMIT ? OFFSET ?
    """, (lang, max(1, min(int(limit), 50)), max(0, int(offset)))).fetchall()


def translate_batch(con, lang, limit=10, offset=0) -> dict:
    lang = norm_lang(lang)
    if lang == 'en':
        return {'ok': True, 'lang': 'en', 'done': 0, 'errors': [], 'note': 'English is the source language'}
    done, errors = [], []
    for row in pending_rows(con, lang, limit, offset):
        source = source_text(con, row)
        if not source:
            continue
        try:
            translated = translate_one(source, lang)
        except Exception as exc:  # quota / network — report, do not kill the batch
            errors.append({'app_id': row['app_id'], 'error': str(exc)[:120]})
            continue
        con.execute("""INSERT OR REPLACE INTO service_i18n
                       (app_id,lang,source_text,description,engine,translated_at)
                       VALUES (?,?,?,?,?,?)""",
                    (row['app_id'], lang, source, translated, 'mymemory',
                     datetime.now(timezone.utc).isoformat()))
        con.commit()
        done.append(row['app_id'])
    return {'ok': True, 'lang': lang, 'done': len(done), 'ids': done[:20], 'errors': errors[:5]}


def i18n_sources(con, lang, limit=20, offset=0) -> dict:
    lang = norm_lang(lang)
    rows = pending_rows(con, lang, limit, offset)
    return {'lang': lang, 'data': [
        {'app_id': r['app_id'], 'title': r['title'], 'text': source_text(con, r)}
        for r in rows
    ]}


def save_i18n(con, lang, items) -> dict:
    lang = norm_lang(lang)
    saved = 0
    for item in items or []:
        try:
            app_id = int(item.get('app_id'))
            text = str(item.get('description') or '').strip()
        except (AttributeError, TypeError, ValueError):
            continue
        if not app_id or not text:
            continue
        con.execute("""INSERT OR REPLACE INTO service_i18n
                       (app_id,lang,source_text,description,engine,translated_at)
                       VALUES (?,?,?,?,?,?)""",
                    (app_id, lang, '', text[:400], 'manual',
                     datetime.now(timezone.utc).isoformat()))
        saved += 1
    con.commit()
    return {'ok': True, 'lang': lang, 'saved': saved}


def translation_stats(con) -> dict:
    rows = con.execute("""SELECT lang, COUNT(*) total,
                          SUM(engine='manual') manual, MAX(translated_at) last
                          FROM service_i18n GROUP BY lang ORDER BY total DESC""").fetchall()
    return {'data': [dict(r) for r in rows]}

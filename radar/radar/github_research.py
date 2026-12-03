"""Deep GitHub repo analysis for AISpy research (uses GITHUB_TOKEN from .env)."""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from pathlib import Path

ENV = Path(__file__).resolve().parent.parent / '.env'
API = 'https://api.github.com'
UA = 'AISpyRadar/1.0 (+https://aispy.click)'

PATH_SIGNALS = [
    (r'(telegram)', 'Telegram-бот и работа с чатами'),
    (r'(\bchat\b|\bbot\b)', 'чат-интерфейс и боты'),
    (r'(search|query|index|retriev|vector|embed)', 'поиск и индексация данных'),
    (r'(entit|fact|evidence|citation|ground)', 'поиск сущностей и проверка фактов'),
    (r'(agent|orchestrat|workflow|pipeline)', 'оркестрация ИИ-агентов'),
    (r'(image|vision|ocr|screenshot)', 'работа с изображениями'),
    (r'(video|audio|speech|transcri|tts|stt)', 'мультимодальные задачи'),
    (r'(bench|eval|metric|analytics|profil)', 'оценка качества и аналитика'),
    (r'(scrap|crawl|parser|ingest)', 'сбор и загрузка данных'),
    (r'(sdk|client|wrapper|package|integration|laravel|openrouter)', 'интеграция и HTTP-клиент для API'),
    (r'(api|server|web|flask|fastapi)', 'веб-сервис и API'),
    (r'(cli|command|console)', 'CLI-инструмент'),
]

_EMPTY = {'description': '', 'topics': [], 'language': '', 'readme': '', 'files': [],
          'languages': {}, 'signals': [], 'url': '', 'error': ''}


def _token():
    try:
        for line in ENV.read_text().splitlines():
            if line.startswith('GITHUB_TOKEN='):
                return line.split('=', 1)[1].strip()
    except OSError:
        pass
    return ''


def _get(path, accept='application/vnd.github+json', timeout=15):
    url = API + path
    headers = {'User-Agent': UA, 'Accept': accept}
    token = _token()
    if token:
        headers['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read(500_000).decode('utf-8', 'ignore'), response.headers


def _json(path, timeout=15):
    raw, _ = _get(path, timeout=timeout)
    return json.loads(raw)


def _signals(text, limit=5):
    text = (text or '').lower()
    found = []
    for pattern, label in PATH_SIGNALS:
        if re.search(pattern, text) and label not in found:
            found.append(label)
        if len(found) >= limit:
            break
    if any('telegram' in x.lower() for x in found):
        found = [x for x in found if x != 'чат-интерфейс и боты']
    return found


def analyze_repo(full_name):
    full_name = str(full_name or '').strip()
    if not full_name or '/' not in full_name:
        return dict(_EMPTY)
    result = dict(_EMPTY)
    result['url'] = 'https://github.com/' + full_name
    try:
        repo = _json('/repos/' + full_name)
    except (urllib.error.URLError, ValueError, urllib.error.HTTPError) as exc:
        result['error'] = str(exc)[:150]
        return result
    result.update({
        'description': str(repo.get('description') or '')[:400],
        'topics': (repo.get('topics') or [])[:12],
        'language': repo.get('language') or '',
        'stars': repo.get('stargazers_count') or 0,
        'forks': repo.get('forks_count') or 0,
        'open_issues': repo.get('open_issues_count') or 0,
        'pushed_at': repo.get('pushed_at') or '',
        'default_branch': repo.get('default_branch') or 'main',
        'homepage': repo.get('homepage') or '',
        'size_kb': repo.get('size') or 0,
    })
    branch = result['default_branch']
    try:
        raw, _ = _get('/repos/' + full_name + '/readme',
                      accept='application/vnd.github.raw+json', timeout=12)
        result['readme'] = re.sub(r'\s+', ' ', raw).strip()[:2500]
    except Exception:
        pass
    try:
        tree = _json('/repos/' + full_name + '/git/trees/' + branch + '?recursive=1', timeout=12)
        result['files'] = [x['path'] for x in tree.get('tree', [])
                           if x.get('type') == 'blob' and not x['path'].startswith('.github/')][:200]
    except Exception:
        pass
    try:
        result['languages'] = _json('/repos/' + full_name + '/languages', timeout=12)
    except Exception:
        pass
    files = [f for f in result['files']
             if not re.search(r'/(dto|types|enums|vendor|node_modules|tests?|docs?|examples?)/', f, re.I)]
    evidence = ' '.join([
        result['description'], ' '.join(result['topics']), ' '.join(files),
    ])
    result['signals'] = _signals(evidence)
    if not result['signals'] and result['readme']:
        result['signals'] = _signals(result['readme'][:1200])
    return result

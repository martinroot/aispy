# AISpy — OpenRouter Radar + portal

Снимок продакшена `aispy.click` на **2026-11-26 11:21 UTC**: сайт, Python-радар, база данных и конфиги деплоя.

## Что где

- `site/` — PHP-портал (`index.php`, `projects.php`, `fresh.php`, `api.php`, `auth.php`, `login.php`, `landing.php`, `privacy.php`, `portal.css`, `vibemetrics-consent.js`).
- `radar/` — Python-проект OpenRouter Radar: `radar/`, `tools/`, `migrations/`, `tests/`, `templates/`, `docs/`, `requirements.txt`, `.env.example`.
- `radar/data/radar.sqlite3` — консистентный снимок базы (через `sqlite3.Connection.backup`, `integrity_check = ok`): 4932 сервиса, 133132 наблюдения, 8994 model_hits, 536 repo_info. Таблицы `research`, `test_plan`, `landing_events`, `model_rank_snapshots` пусты — AI-исследования требуют `OPENROUTER_API_KEY`, которого на сервере нет.
- `deploy/nginx/aispy.click.conf` — nginx vhost.
- `deploy/systemd/` — unit'ы и таймеры `aispy-scan`, `aispy-enrich`, `aispy-shortlist`.
- `deploy/aispy_fresh_digest.sh` — ежедневный дайджест новых проектов.

## Чего НЕТ в репо (секреты намеренно исключены)

- `radar/.env` — `OPENROUTER_API_KEY`, `GITHUB_TOKEN`, настройки раннера; только шаблон `.env.example`.
- `/etc/nginx/aispy.htpasswd` — Basic Auth операторских страниц.
- `/etc/aispy-vibemetrics.json` — агентский bearer VibeMetrics; в JS только публичный `site_key`.
- SSL-ключи Let's Encrypt, `.venv`, `__pycache__`, `*.bak.*`.

## Discovery catalog

- `site/index.php`: `#/discover` (каталог с фильтрами по названию, категории, модели, сортировке и наличию репозитория), `#/models` + `#/model/<family>` (семейства моделей и приложения, их использующие), `#/spikes` и блок `Token breakout` на главной.
- Публичные API: `api.php?action=metrics&window=7|14|30` и `api.php?action=model_index`. Агрегации — `radar/radar/discovery.py`; тесты — `radar/tests/test_discovery.py`.
- Спай: последние 7 дней против предыдущих 7; отсечение приложений с менее чем 3 днями с ненулевым сигналом в каждом окне; `spike_score = growth * log10(tokens+10)`.
- В графиках используется только `observations` с `period='day' AND source='marketplace'`; `model_hits.total_tokens` — накопленный observed-сигнал, не дневной. Дата отсчёта берётся из максимума дат в БД, а не из системных часов.

**Репо публичное.** База содержит историю наблюдений OpenRouter и метаданные репозиториев — это не секреты, но и не приватные данные; операторские заметки/исследования в неё не попали (таблицы пусты). Не добавляйте `.env`, токены и htpasswd в коммиты.

## Восстановление на сервере

1. Остановить таймеры: `systemctl stop aispy-scan.timer aispy-enrich.timer aispy-shortlist.timer`.
2. Скопировать `radar/data/radar.sqlite3` в `/var/lib/aispy/openrouter-radar/data/radar.sqlite3` (владелец `www-data`, режим 640, каталог `data` 770).
3. Скопировать содержимое `site/` в `/var/www/aispy.click/` ( не задевайте `.bak.*` и секреты), `deploy/nginx/aispy.click.conf` в `/etc/nginx/sites-available/`, unit'ы — в `/etc/systemd/system/`.
4. Создать `.env` из `.env.example` с реальными ключами, проверить `nginx -t && systemctl reload nginx`, затем включить таймеры обратно.

Проверка после деплоя: `php -l` на PHP-файлах, `sqlite3 <db> 'pragma integrity_check'`, запросы к публичным эндпоинтам без кук и к приватным — с ожидаемым 401.

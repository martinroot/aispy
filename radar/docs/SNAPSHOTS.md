# SNAPSHOTS.md — Схема снимков (exports/services_initial.csv|json) Э0.1в

Отчёт: 2026-10-04. Это однократный снапшот 22.09 (первичный залив); новых снимков нет.

## Файлы и счётчики
| Файл | Строк/объектов | Формат |
|------|---------------:|--------|
| exports/services_initial.csv  | 1350 (заголовок+1350) | CSV, разделитель запятая |
| exports/services_initial.json | 1350 | JSON array |
| БД services (на дату отчёта)  | 1438 | radar.sqlite3 |

## Поля
**JSON (23):** `app_id, title, slug, description, main_url, origin_url, source_code_url,
favicon_url, openrouter_created_at, first_seen_at, last_seen_at, first_source,
last_source, is_new, research_status, main_feature, core_idea, confidence,
researched_at, max_tokens, max_requests, model_count, categories`

**CSV (15 — подмножество JSON):** `app_id, title, origin_url, main_url, description,
categories, openrouter_created_at, first_seen_at, last_seen_at, max_tokens,
max_requests, model_count, research_status, main_feature, core_idea`
(ключи `slug/source_code_url/favicon_url/first_source/last_source/is_new/confidence/researched_at`
в CSV не выгружены.)

## Источники (first_source, 300+ значений)
- `marketplace` — 266 записей (каталог OpenRouter).
- ~290+ `model:<vendor>/<name>` — сервисы, пойманные по факту потребления конкретной модели.
- `category:<name>` — появляется в `last_source` (напр. `category:productivity`).

## Даты
- `openrouter_created_at`: 2023-07-03 → 2026-09-22 (возраст приложения на OpenRouter).
- Снимок сделан единовременно: все `first_seen_at`/`last_seen_at` = **2026-09-22T11:04:12**.
- `researched_at`: отсутствует — в снапшоте `research_status` у всех не `ok` (ресёрча не было).

## Счётчики
- Всего: 1350. research_status='ok': **0** (выгрузка до ресёрча).
- Σ max_tokens ≈ 1.730e14 («океан» токенов от гигантов); сервисы с «макетными» URL
  (`your-site-url.com`, `yourdomain.com`) — заглушки, помечать при разборе.

## Пример 10 строк (JSON, сокращённо)
```
141885 Agnaistic      agnai.chat/       tk 4 404 769 711   research_status None
142364 RisuAI         risuai.xyz/       tk 2 820 201        ""
143371 MathGPT        math-gpt.org/     tk 872 722 874      ""
143947 ChatHub        chathub.gg/       tk 3 692 853        ""
144130 Spicy Chat(iOS)spicychatai.app/  tk 4 283 166        ""
144360 Voxta          voxta.ai/         tk 3 517            ""
149658 PlayerData Api app.playerdata…   tk 2 510 382 924    ""
154666 YourAppName    your-site-url.com tk 0                ""  ← заглушка
158029 novelcrafter   novelcrafter.com/ tk 440 725 094      ""
166250 Your site name yourdomain.com/   tk 106 569 641      ""  ← заглушка
```

## Ежедневные снимки рейтинга моделей (Э0.5)

Цель: сохранять ежедневный лидерборд моделей OpenRouter с датой, чтобы новый рост
отличать от давно популярного. Источник — публичный `view=day` лидерборд моделей.

- Инструмент: `tools/snapshot_model_rank.py` (тянет `/api/frontend/v1/rankings/models?view=day`).
- Хранилище БД: таблица `model_rank_snapshots` (миграция `migrations/002_...sql`,
  применитель `tools/apply_migration_002.py`), уникальность по `(snapshot_date, model_permaslug)`,
  идемпотентно (INSERT OR REPLACE).
- Выгрузки (датированные): `https://velvetflux.click/cache/model_rank_<date>.csv|.json`
  (CSV с BOM для Excel, разделитель `;`). Пишутся в web-сервируемый `/cache/`.
- Расписание: крон пользователя radar, `0 6 * * *` (каждый день 06:00 UTC), лог
  `/tmp/model_rank_snapshot.log`.
- Пример: снимок 2026-10-03 — 580 моделей в ответе, 532 уникальных в БД.


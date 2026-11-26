# OpenRouter Service Radar

Локальный радар публичных приложений, которые расходуют токены через OpenRouter.
Он обнаруживает сервисы, сохраняет историю в SQLite, показывает сайты и позволяет
исследовать каждый продукт выбранной OpenRouter-моделью.

Сборка уже содержит стартовый снимок: `data/radar.sqlite3`,
`exports/services_initial.csv` и `exports/services_initial.json`. Поэтому панель
не будет пустой при первом запуске.

## Что собирает

- live Top-200 OpenRouter за день, неделю и месяц;
- популярные и быстрорастущие приложения;
- Top-5 приложений отдельно для каждой модели OpenRouter;
- название, описание, сайт, категории, время создания приложения;
- число запросов, токены, позиции и модели, через которые сервис обнаружен;
- первый и последний момент обнаружения.

Обход Top-5 по каждой модели — основной способ найти небольшой новый сервис,
который ещё не вошёл в глобальный Top-200.

## AI-ресерч

Для каждого найденного сервиса доступны три режима:

- `site` — читает главную страницу и до двух внутренних страниц Pricing/Features/About;
- `search` — исследует продукт через серверный инструмент `openrouter:web_search`;
- `hybrid` — совмещает парсинг сайта и поиск.

Результат: главная фишка, идея продукта, платящая аудитория, монетизация,
копируемость для Fabra, итоговая оценка уверенности и ссылки на источники.

## Быстрый запуск

Требуется Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Добавьте ключ в `.env`:

```dotenv
OPENROUTER_API_KEY=sk-or-v1-...
RESEARCH_MODEL=openai/gpt-5.6-luna
```

Первый короткий тестовый сбор:

```bash
python -m radar scan --model-limit 30
```

Полный обход всех моделей:

```bash
python -m radar scan
```

Запуск панели:

```bash
python -m radar serve --host 0.0.0.0 --port 8787
```

Откройте `http://SERVER_IP:8787`.

## Команды

```bash
# Только live Top-200, без обхода моделей
python -m radar scan --no-models

# Обход части каталога моделей
python -m radar scan --model-offset 100 --model-limit 50

# Плюс официальный dataset за вчерашний день
python -m radar scan --official-yesterday

# Исследовать 10 новых сервисов
python -m radar research --limit 10 --mode hybrid

# Использовать другую OpenRouter-модель для этой задачи
python -m radar research --limit 10 --mode hybrid --model anthropic/claude-sonnet-5

# Исследовать конкретное приложение повторно
python -m radar research --app-id 12345 --mode hybrid --force

# Автономный цикл: сканировать и исследовать 5 новых сервисов
python -m radar daemon --interval 1800 --research-new 5

# Экспорт для Excel
python -m radar export --format csv --output services.csv

# JSON
python -m radar export --format json --output services.json
```

## Docker

```bash
cp .env.example .env
docker compose up -d --build
```

Панель будет доступна на порту `8787`, база сохранится в `./data`.

Однократный сбор внутри контейнера:

```bash
docker compose exec radar python -m radar scan
```

## Настройки `.env`

| Переменная | Назначение |
|---|---|
| `OPENROUTER_API_KEY` | официальный dataset и AI-ресерч |
| `RESEARCH_MODEL` | модель анализа продукта |
| `WEB_SEARCH_ENGINE` | `auto`, `exa`, `parallel`, `perplexity`, `native` |
| `WEB_SEARCH_MAX_RESULTS` | максимум результатов поиска на один ресерч |
| `MODEL_CONCURRENCY` | параллельность обхода моделей, по умолчанию 5 |
| `MODEL_REQUEST_DELAY_SECONDS` | пауза перед модельным запросом |
| `SCAN_INTERVAL_SECONDS` | интервал режима daemon |
| `DATABASE_PATH` | путь к SQLite |

## Важные ограничения

- видны только публично атрибутированные OpenRouter-приложения;
- hidden/private-приложения и прямые обращения к другим API не видны;
- live frontend endpoints не являются стабильным публичным API и могут измениться;
- Top-5 по модели не гарантирует обнаружение всего длинного хвоста;
- соблюдайте умеренную частоту: полное сканирование раз в 15–30 минут достаточно;
- web search и токены исследовательской модели оплачиваются по тарифам OpenRouter.

Парсер блокирует обращения сайта к локальным и приватным IP-адресам, ограничивает
размер HTML и не выполняет JavaScript найденных сайтов.

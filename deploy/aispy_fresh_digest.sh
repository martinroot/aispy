#!/usr/bin/env bash
# Дайджест свежих проектов AI Spy (радар OpenRouter) для регулярного разбора.
# Печатает готовый текст; LLM не нужен — задание работает без модели.
set -euo pipefail

OUT="$(ssh -o BatchMode=yes -o StrictHostKeyChecking=no root@127.0.0.1 \
  'cd /var/lib/aispy/openrouter-radar && runuser -u www-data -- .venv/bin/python tools/fresh_report.py --days 14 --top 6' 2>&1)"

printf '🆕 AI Spy · свежие проекты OpenRouter\n\n%s\n\nРазбор: https://aispy.click/fresh.php\n' "$OUT"

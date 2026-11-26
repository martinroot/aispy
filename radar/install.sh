#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

if [[ ! -f .env ]]; then
  cp .env.example .env
fi

echo "Installed. Add OPENROUTER_API_KEY to .env, then run:"
echo "  ./run.sh scan"
echo "  ./run.sh serve --host 0.0.0.0 --port 8787"


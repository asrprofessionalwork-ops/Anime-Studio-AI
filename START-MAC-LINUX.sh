#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
"$PYTHON" -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ required"'
if [ ! -d .venv ]; then "$PYTHON" -m venv .venv; fi
.venv/bin/python -m pip install --disable-pip-version-check -r engine/requirements.txt
echo "Starting Anime Studio AI — Infinity Local"
echo "Open http://127.0.0.1:8765"
.venv/bin/python -m uvicorn engine.server:app --host 127.0.0.1 --port 8765

#!/usr/bin/env bash
# CloudSentry Stage I demo: builds the 3-commit story with real scanners, then starts the web app.
# Usage: ./run_demo.sh [quick]
cd "$(dirname "$0")"
export PYTHONUTF8=1 PORT="${PORT:-5000}"
python3 -m pip install -q -r requirements.txt
python3 -m cloudsentry.doctor
if [ "$1" != "quick" ] || [ ! -f demo/demo.db ]; then
  echo "Building demo story (3 commits, each scanned)..."; python3 demo/make_demo.py || exit 1
fi
export CS_TRIVY_OFFLINE=1   # live demo uses the cached Trivy DB: deterministic and works without internet
echo "Starting CloudSentry on http://127.0.0.1:$PORT  (login: demo@cloudsentry.dev / demo123)"
python3 -m webapp

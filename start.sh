#!/usr/bin/env sh
# Start Ledger drills on Linux or Mac. The first run sets things up; later runs just start.
# Extra options pass through, e.g. ./start.sh --lan
set -e
cd "$(dirname "$0")"
PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "Python 3 is not installed. Install it from python.org, then run this again."
  exit 1
fi
if [ ! -x .venv/bin/python ]; then
  echo "First run: setting up (this happens once)..."
  "$PY" -m venv .venv
fi
if [ ! -f .venv/.installed ] || [ requirements.txt -nt .venv/.installed ]; then
  if [ -d wheels ] && ls wheels/*.whl >/dev/null 2>&1; then
    .venv/bin/python -m pip install --no-index --find-links wheels -r requirements.txt
  else
    .venv/bin/python -m pip install -r requirements.txt
  fi
  touch .venv/.installed
fi
exec .venv/bin/python run_local.py "$@"

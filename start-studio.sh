#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
if ! command -v python3 >/dev/null || ! python3 -c 'import sys; raise SystemExit(sys.version_info < (3, 10))'; then
  echo "Install Python 3.10 or later, then run this command again." >&2
  exit 1
fi
if ! java -version 2>&1 | awk '/version "/ {split($3, v, /[."-]/); if (v[2] >= 21) ok=1} END {exit !ok}'; then
  echo "Install Java 21 or later and make it available on PATH." >&2
  exit 1
fi
for program in ffmpeg ffprobe; do
  if ! command -v "$program" >/dev/null; then
    echo "Install FFmpeg with ffprobe and make both available on PATH." >&2
    exit 1
  fi
done

if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import PIL; raise SystemExit(not 10 <= int(PIL.__version__.split(".")[0]) < 14)' 2>/dev/null; then
  .venv/bin/python -m pip install -r requirements.txt
fi
exec .venv/bin/python studio.py "$@"

#!/usr/bin/env bash
# Set up and start ZEDD on Linux or macOS.
set -euo pipefail
cd "$(dirname "$0")/backend"

[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install -q --upgrade -r requirements.txt
[ -f .env ] || cp .env.example .env
command -v ffmpeg >/dev/null || echo "Note: install FFmpeg for the best quality and MP3 (apt install ffmpeg / brew install ffmpeg)."

exec .venv/bin/python run.py

#!/usr/bin/env sh
# Hermes/Docker 调用 wrapper
set -eu

WIKI_DIR="${WIKI_PATH:-/wiki}"
cd "$WIKI_DIR"

exec python3 tools/itu_download_agent.py "$@"

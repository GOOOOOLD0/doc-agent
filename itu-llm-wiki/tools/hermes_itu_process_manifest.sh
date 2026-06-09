#!/usr/bin/env sh
set -eu

WIKI_DIR="${WIKI_PATH:-/wiki}"
cd "$WIKI_DIR"

exec python3 tools/itu_ingest_manifest.py "$@"

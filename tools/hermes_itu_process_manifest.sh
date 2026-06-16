#!/usr/bin/env sh
set -eu

WIKI_DIR="${WIKI_PATH:-/wiki}"
cd "$WIKI_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"

exec "$PYTHON_BIN" tools/itu_ingest_manifest.py "$@"

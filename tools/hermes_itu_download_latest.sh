#!/usr/bin/env sh
set -eu

WIKI_DIR="${WIKI_PATH:-/wiki}"
cd "$WIKI_DIR"

exec python3 tools/itu_download_agent.py \
  --seed itu-r-publications \
  --include-url-prefix https://www.itu.int/en/publications/ITU-R/ \
  --include-url-prefix https://www.itu.int/rec/ \
  --include-url-prefix https://www.itu.int/pub/ \
  --include-url-prefix https://www.itu.int/dms_pub \
  --exclude-url-pattern /_layouts/ \
  --exclude-url-pattern 'parent=R-RES-R\.' \
  --exclude-url-pattern 'parent=R-REP-[A-Z]+\.' \
  --depth 3 \
  --max-pages 80 \
  --max-files 500 \
  --language-code C \
  --language-code E \
  --keep-unlabeled-files \
  --prefer-word-over-pdf \
  "$@"

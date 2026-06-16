#!/usr/bin/env sh
# 按 seed 逐个执行 ITU 增量下载，并可选处理新增 manifest。
set -eu

WIKI_DIR="${WIKI_PATH:-$(pwd)}"
cd "$WIKI_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"
PROFILE="daily-light"
PROFILE_ARGS=""
DRY_RUN=0
TRACE_PAGES=0
PROCESS=0
SEEDS=""

usage() {
  cat <<'EOF'
Usage: tools/itu_daily_update.sh [options]

Options:
  --profile daily-light|core|all
                            选择预设 seed 列表；默认 daily-light。
  --seed SEED_ID           只运行指定 seed；可重复传入。
  --dry-run                只发现文件，不下载。
  --trace-pages            输出访问过的页面。
  --process                下载后处理本次新增 manifest，生成 raw 页面。
  -h, --help               显示帮助。

说明:
  - 脚本会为每个 seed 单独调用 tools/hermes_itu_download.sh --skip-known。
  - 默认 daily-light profile 只巡检重点出版物入口，适合每天自动运行。
  - core profile 覆盖更多 ITU-R/ITU-T/ITU-D 入口，适合手动或周期性完整巡检。
  - all profile 会覆盖当前配置中的 19 个 seed，适合手动监督下运行。
EOF
}

add_seed() {
  if [ -z "$SEEDS" ]; then
    SEEDS="$1"
  else
    SEEDS="$SEEDS $1"
  fi
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --profile)
      PROFILE="${2:?missing profile}"
      shift 2
      ;;
    --seed)
      add_seed "${2:?missing seed id}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --trace-pages)
      TRACE_PAGES=1
      shift
      ;;
    --process)
      PROCESS=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

case "$PROFILE" in
  daily-light)
    PROFILE_ARGS="--max-pages 35 --max-files 80 --delay 0.2 --exclude-file-pattern \\.zip --exclude-file-pattern \\.mdb"
    ;;
  core|all)
    PROFILE_ARGS=""
    ;;
  *)
    echo "Unknown profile: $PROFILE" >&2
    exit 2
    ;;
esac

if [ -z "$SEEDS" ]; then
  case "$PROFILE" in
    daily-light)
      SEEDS="itu-r-publications itu-t-publications itu-d-publications itu-publications-hub"
      ;;
    core)
      SEEDS="itu-r-publications harmful-interference-rnss space-networks-hub brific-space-services itu-r-space itu-r-terrestrial itu-r-study-groups itu-t-publications itu-t-resources itu-t-study-groups-2025-2028 itu-d-publications itu-publications-hub"
      ;;
    all)
      SEEDS="$($PYTHON_BIN tools/itu_download_agent.py --list-seeds | $PYTHON_BIN -c 'import json,sys; print(" ".join(json.loads(line)["id"] for line in sys.stdin if line.strip()))')"
      ;;
  esac
fi

RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)"
RUN_DIR="downloads/itu/daily-runs/$RUN_ID"
mkdir -p "$RUN_DIR"

echo "daily update run: $RUN_ID"
echo "profile: $PROFILE"
if [ -n "$PROFILE_ARGS" ]; then
  echo "profile args: $PROFILE_ARGS"
fi
echo "seeds: $SEEDS"
echo "log dir: $RUN_DIR"

for seed in $SEEDS; do
  LOG_FILE="$RUN_DIR/$seed.log"
  echo "==> seed: $seed"
  set +e
  if [ "$DRY_RUN" -eq 1 ]; then
    if [ "$TRACE_PAGES" -eq 1 ]; then
      tools/hermes_itu_download.sh --seed "$seed" --skip-known $PROFILE_ARGS --dry-run --trace-pages >"$LOG_FILE" 2>&1
    else
      tools/hermes_itu_download.sh --seed "$seed" --skip-known $PROFILE_ARGS --dry-run >"$LOG_FILE" 2>&1
    fi
  else
    if [ "$TRACE_PAGES" -eq 1 ]; then
      tools/hermes_itu_download.sh --seed "$seed" --skip-known $PROFILE_ARGS --trace-pages >"$LOG_FILE" 2>&1
    else
      tools/hermes_itu_download.sh --seed "$seed" --skip-known $PROFILE_ARGS >"$LOG_FILE" 2>&1
    fi
  fi
  status=$?
  set -e
  if [ "$status" -ne 0 ]; then
    echo "seed failed: $seed (see $LOG_FILE)" >&2
    continue
  fi
  manifest="$(sed -n 's/^manifest: //p' "$LOG_FILE" | tail -n 1)"
  if [ -z "$manifest" ]; then
    echo "seed finished without manifest: $seed"
    continue
  fi
  if ! grep -q '"status": "downloaded"' "$manifest"; then
    echo "no new downloaded files: $seed"
    continue
  fi
  echo "$manifest" >>"$RUN_DIR/manifests.txt"
  if [ "$PROCESS" -eq 1 ]; then
    echo "processing: $manifest"
    tools/hermes_itu_process_manifest.sh \
      "$manifest" \
      --create-raw-pages \
      --extract-dir "$(dirname "$manifest")/extracted" \
      --parsed-dir "$(dirname "$manifest")/parsed" \
      --report "$(dirname "$manifest")/ingest-report.jsonl" \
      --overwrite >>"$LOG_FILE" 2>&1
  fi
done

if [ "$PROCESS" -eq 1 ] && [ "$DRY_RUN" -eq 0 ]; then
  "$PYTHON_BIN" tools/itu_build_indexes.py >>"$RUN_DIR/indexes.log" 2>&1
fi

echo "daily update complete: $RUN_DIR"

#!/usr/bin/env sh
# 安装、卸载或手动触发 macOS launchd 定时任务。
set -eu

LABEL="com.itu-llm-wiki.daily-update"
WIKI_DIR="${WIKI_PATH:-/Users/fish/itu-llm-wiki}"
SOURCE="$WIKI_DIR/tools/launchd/$LABEL.plist"
TARGET="$HOME/Library/LaunchAgents/$LABEL.plist"
DOMAIN="gui/$(id -u)"

usage() {
  cat <<'EOF'
Usage: tools/install_daily_update_launchd.sh install|uninstall|status|run-now

Commands:
  install     安装并启用每天 09:30 的 ITU 增量更新任务。
  uninstall   停用并删除 launchd 任务。
  status      查看 launchd 当前状态。
  run-now     立即触发一次任务，用于测试。
EOF
}

if [ "$#" -ne 1 ]; then
  usage >&2
  exit 2
fi

mkdir -p "$HOME/Library/LaunchAgents"
mkdir -p "$WIKI_DIR/logs/launchd"

case "$1" in
  install)
    cp "$SOURCE" "$TARGET"
    launchctl bootout "$DOMAIN" "$TARGET" >/dev/null 2>&1 || true
    launchctl bootstrap "$DOMAIN" "$TARGET"
    launchctl enable "$DOMAIN/$LABEL"
    echo "installed: $TARGET"
    echo "logs: $WIKI_DIR/logs/launchd/"
    ;;
  uninstall)
    launchctl bootout "$DOMAIN" "$TARGET" >/dev/null 2>&1 || true
    rm -f "$TARGET"
    echo "uninstalled: $LABEL"
    ;;
  status)
    launchctl print "$DOMAIN/$LABEL"
    ;;
  run-now)
    launchctl kickstart -k "$DOMAIN/$LABEL"
    echo "triggered: $LABEL"
    ;;
  *)
    usage >&2
    exit 2
    ;;
esac

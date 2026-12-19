#!/usr/bin/env bash
set -euo pipefail

BUNDLE_ID="com.lowtechguys.Cling"
LANGUAGE="zh-Hans"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$SCRIPT_DIR/translations/$LANGUAGE.lproj"
DEST="$HOME/Library/Application Support/Limba/$BUNDLE_ID/$LANGUAGE.lproj"

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "Cling 只支持 macOS。" >&2
  exit 1
fi

if [[ ! -d "$SRC" ]]; then
  echo "找不到翻译文件：$SRC" >&2
  exit 1
fi

mkdir -p "$DEST"
cp -f "$SRC"/* "$DEST/"

defaults write "$BUNDLE_ID" LimbaLanguage "$LANGUAGE"
echo "已安装简体中文翻译：$DEST"

if pgrep -x Cling >/dev/null 2>&1; then
  echo "正在重启 Cling…"
  osascript -e 'tell application id "com.lowtechguys.Cling" to quit' >/dev/null 2>&1 || true
  for _ in $(seq 1 30); do
    pgrep -x Cling >/dev/null 2>&1 || break
    sleep 0.1
  done
  open -b "$BUNDLE_ID" >/dev/null 2>&1 || true
fi

echo "完成。在 Cling 的 设置 → 通用 → 语言 中可以看到「简体中文」。"

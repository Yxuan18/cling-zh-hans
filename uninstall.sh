#!/usr/bin/env bash
set -euo pipefail

BUNDLE_ID="com.lowtechguys.Cling"
LANGUAGE="zh-Hans"

DEST="$HOME/Library/Application Support/Limba/$BUNDLE_ID/$LANGUAGE.lproj"

if [[ -d "$DEST" ]]; then
  rm -rf "$DEST"
  echo "已移除：$DEST"
else
  echo "未找到已安装的翻译：$DEST"
fi

current="$(defaults read "$BUNDLE_ID" LimbaLanguage 2>/dev/null || true)"
if [[ "$current" == "$LANGUAGE" ]]; then
  defaults delete "$BUNDLE_ID" LimbaLanguage 2>/dev/null || true
  echo "已把 Cling 的语言恢复为内置英文。"
fi

if pgrep -x Cling >/dev/null 2>&1; then
  echo "正在重启 Cling…"
  osascript -e 'tell application id "com.lowtechguys.Cling" to quit' >/dev/null 2>&1 || true
  for _ in $(seq 1 30); do
    pgrep -x Cling >/dev/null 2>&1 || break
    sleep 0.1
  done
  open -b "$BUNDLE_ID" >/dev/null 2>&1 || true
fi

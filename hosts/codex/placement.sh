#!/bin/bash
# ホスト固有の配置はこのファイルに閉じる（GP-107）。
set -euo pipefail
if [ -d "$SKILLS_SRC" ]; then
  mkdir -p "$SPEC_REPO/.agents/skills"
  cp -R "$SKILLS_SRC/." "$SPEC_REPO/.agents/skills/"
  echo "  placed   : .agents/skills/（手順書として明示的に読む。自動発火は未実測）"
fi
cp "$HOST_DIR/codex-verify.py" "$WROOT/03-audit/codex-verify.py"
echo "  placed   : spec-extraction/03-audit/codex-verify.py（別セッション検証。読み取り隔離は未確立）"

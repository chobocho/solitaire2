#!/usr/bin/env bash
# sync_html.sh - 웹 게임(solitaire_web 저장소)을 build.sh 로 만들어 앱의 assets/index.html 에 넣는다.
#   ./sync_html.sh [solitaire_web 저장소]   적지 않으면 SOLITAIRE_WEB, 그다음 이 저장소와 나란히 있는 solitaire_web
#   NO_TEST=1                               웹 게임의 단위 시험을 건너뛴다
# 그 저장소에 지금 있는 소스 그대로 만든다. 최신본이 필요하면 거기서 먼저 git pull 한다.
# 프리셀과 달리 웹 게임이 다른 저장소에 있으므로 앱을 빌드할 때 저절로 돌지 않고, 바뀐 assets/index.html 을 커밋한다.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
web="${1:-${SOLITAIRE_WEB:-../../../solitaire_web}}"; web="${web//\\//}"
dst=app/src/main/assets/index.html
[ -f "$web/solitaire/build.sh" ] || {
  echo "[sync] solitaire_web 저장소를 찾지 못했습니다: $web  (./sync_html.sh <자리> 로 알려 주세요)" >&2; exit 1; }
if [ -n "${NO_TEST:-}" ]; then bash "$web/build.sh"; else bash "$web/build.sh" --test; fi
cmp -s "$web/release/index.html" "$dst" || cp "$web/release/index.html" "$dst"
ver="$(sed -n 's/^ *"version": *"\([^"]*\)".*/\1/p' "$web/solitaire/package.json" | head -1)"
echo "[sync] solitaire $ver ($(git -C "$web" rev-parse --short HEAD)) -> $dst"

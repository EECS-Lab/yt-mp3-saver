#!/bin/bash
# YT MP3 Saver 원라인 설치 (macOS / Linux)
#   curl -fsSL https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.sh | bash
# 제거: curl -fsSL https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.sh | bash -s -- --uninstall
# curl로 받은 파일에는 Gatekeeper 격리 표시가 붙지 않아서, '확인되지 않은 개발자' 차단이 생기지 않는다.
set -euo pipefail
REPO="${YTMP3_REPO:-EECS-Lab/yt-mp3-saver}"
BRANCH="${YTMP3_BRANCH:-main}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "YT MP3 Saver 내려받는 중… ($REPO@$BRANCH)"
curl -fsSL "https://github.com/$REPO/archive/refs/heads/$BRANCH.tar.gz" | tar -xz -C "$TMP"
SRC="$(find "$TMP" -mindepth 1 -maxdepth 1 -type d | head -n1)"
bash "$SRC/install.command" "$@" </dev/tty

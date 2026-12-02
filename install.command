#!/bin/bash
# YT MP3 Saver 설치 (macOS / Linux)  — 더블클릭 또는 터미널에서: bash install.command
cd "$(dirname "$0")" || exit 1
echo "============================================"
echo "  YT MP3 Saver 설치 ($(uname -s))"
echo "============================================"

ok_py() { "$1" -c 'import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)' >/dev/null 2>&1; }

PY=""
for c in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 python3.13 python3.12 python3.11 python3.10; do
  if command -v "$c" >/dev/null 2>&1 && ok_py "$c"; then PY="$(command -v "$c")"; break; fi
done

if [ -z "$PY" ]; then
  BREW="$(command -v brew || ls /opt/homebrew/bin/brew /usr/local/bin/brew 2>/dev/null | head -n1)"
  if [ "$(uname -s)" = "Darwin" ] && [ -n "$BREW" ]; then
    echo "Python 3.10 이상이 없어서 Homebrew로 설치할게요..."
    "$BREW" install python
    for c in /opt/homebrew/bin/python3 /usr/local/bin/python3; do
      if [ -x "$c" ] && ok_py "$c"; then PY="$c"; break; fi
    done
  fi
fi

if [ -z "$PY" ]; then
  echo "[오류] Python 3.10 이상이 필요해요."
  echo "  macOS: https://brew.sh 에서 Homebrew 설치 후 다시 실행하거나, https://www.python.org/downloads/ 에서 설치하세요."
  echo "  Linux: sudo apt install python3 python3-venv  (배포판에 맞게)"
  read -r -p "엔터를 누르면 닫힙니다..." _
  exit 1
fi

echo "사용할 Python: $PY"
"$PY" ./install.py "$@"
echo
read -r -p "엔터를 누르면 닫힙니다..." _

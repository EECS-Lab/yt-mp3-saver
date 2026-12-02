#!/bin/bash
# YT MP3 Saver 설치 (macOS / Linux)  — 더블클릭 또는 터미널에서: bash install.command
cd "$(dirname "$0")" || exit 1
echo "============================================"
echo "  YT MP3 Saver 설치 ($(uname -s))"
echo "============================================"

ok_py() { "$1" -c 'import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)' >/dev/null 2>&1; }
find_brew() { command -v brew 2>/dev/null || ls /opt/homebrew/bin/brew /usr/local/bin/brew 2>/dev/null | head -n1; }
IS_MAC=0; [ "$(uname -s)" = "Darwin" ] && IS_MAC=1
UNINSTALL=0; [ "${1:-}" = "--uninstall" ] && UNINSTALL=1

# macOS: ffmpeg·deno·Python을 설치하려면 Homebrew가 필요하다. 없으면 설치를 제안한다.
if [ $IS_MAC -eq 1 ] && [ $UNINSTALL -eq 0 ] && [ -z "$(find_brew)" ]; then
  echo
  echo "Homebrew(맥용 프로그램 설치 도구)가 없어요. ffmpeg·deno 설치에 필요해요."
  echo "지금 Homebrew 공식 설치 프로그램을 실행할까요?"
  echo "  - 중간에 Mac 로그인 비밀번호를 물어요. 입력해도 화면에 아무것도 안 보이는 게 정상이에요."
  echo "  - 'Command Line Tools' 설치가 함께 진행되면 10분 이상 걸릴 수 있어요."
  read -r -p "설치할까요? [Y/n] " ans
  if [ -z "$ans" ] || [ "$ans" = "y" ] || [ "$ans" = "Y" ]; then
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
  fi
  if [ -z "$(find_brew)" ]; then
    echo "[주의] Homebrew 없이 계속해요. 일부 YouTube 영상 저장이 실패할 수 있어요."
  fi
fi

# Command Line Tools가 없는 Mac에서 /usr/bin/python3를 부르면 설치 팝업이 뜨므로 건너뛴다.
skip_stub() { [ $IS_MAC -eq 1 ] && [ "$1" = "/usr/bin/python3" ] && ! xcode-select -p >/dev/null 2>&1; }

PY=""
for c in /opt/homebrew/bin/python3 /usr/local/bin/python3 python3 python3.13 python3.12 python3.11 python3.10; do
  p="$(command -v "$c" 2>/dev/null)" || continue
  skip_stub "$p" && continue
  if ok_py "$p"; then PY="$p"; break; fi
done

if [ -z "$PY" ]; then
  BREW="$(find_brew)"
  if [ $IS_MAC -eq 1 ] && [ -n "$BREW" ]; then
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

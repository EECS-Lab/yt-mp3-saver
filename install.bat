@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"
title YT MP3 Saver 설치
echo ============================================
echo   YT MP3 Saver 설치 (Windows)
echo ============================================

set "PY="
rem 1) py 런처 → 2) python → 3) 사용자 폴더의 Python 순서로 3.10 이상을 찾는다
for %%C in ("py -3" "python" "python3") do (
  if not defined PY (
    %%~C -c "import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)" >nul 2>&1 && set "PY=%%~C"
  )
)
if not defined PY (
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if not defined PY if exist "%%D\python.exe" (
      "%%D\python.exe" -c "import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)" >nul 2>&1 && set "PY="%%D\python.exe""
    )
  )
)

if not defined PY (
  echo.
  echo Python 3.10 이상이 없어서 winget으로 설치할게요...
  where winget >nul 2>&1 || (
    echo [오류] winget이 없습니다. https://www.python.org/downloads/ 에서 Python을 설치한 뒤 다시 실행해 주세요.
    goto :end
  )
  winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
  if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set "PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
  ) else (
    echo [오류] Python 설치 후 위치를 찾지 못했어요. 이 창을 닫고 install.bat을 다시 실행해 주세요.
    goto :end
  )
)

echo 사용할 Python: !PY!
!PY! "%~dp0install.py" %*

:end
echo.
pause

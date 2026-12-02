# YT MP3 Saver 원라인 설치 (Windows PowerShell)
#   irm https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.ps1 | iex
# 제거:
#   $env:YTMP3_UNINSTALL=1; irm https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.ps1 | iex
# PowerShell로 받은 파일에는 '인터넷에서 받은 파일' 표시(Mark of the Web)가 붙지 않아서 SmartScreen 경고가 생기지 않는다.
# irm | iex 방식은 메모리에서 실행되므로 실행 정책(ExecutionPolicy) 설정과도 무관하다.
$ErrorActionPreference = 'Stop'
$Repo   = if ($env:YTMP3_REPO)   { $env:YTMP3_REPO }   else { 'EECS-Lab/yt-mp3-saver' }
$Branch = if ($env:YTMP3_BRANCH) { $env:YTMP3_BRANCH } else { 'main' }
$tmp = Join-Path $env:TEMP ("ytmp3_" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
  Write-Host "YT MP3 Saver 내려받는 중… ($Repo@$Branch)"
  $zip = Join-Path $tmp 'src.zip'
  Invoke-WebRequest "https://github.com/$Repo/archive/refs/heads/$Branch.zip" -OutFile $zip -UseBasicParsing
  Expand-Archive -Path $zip -DestinationPath $tmp
  $src = Get-ChildItem -Path $tmp -Directory | Select-Object -First 1
  $extra = @(); if ($env:YTMP3_UNINSTALL) { $extra = @('--uninstall') }
  & (Join-Path $src.FullName 'install.bat') @extra
} finally {
  Remove-Item Env:\YTMP3_UNINSTALL -ErrorAction SilentlyContinue
  Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}

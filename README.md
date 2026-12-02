# YT MP3 Saver (개인용)

**본인 채널**의 YouTube 영상을 버튼 하나로 MP3로 저장하는 Chrome 확장 프로그램입니다.
내부적으로는 PC에 설치된 `yt-dlp -x --audio-format mp3`를 실행합니다.
Windows와 macOS를 모두 지원하며, Edge·Brave에서도 동작합니다.

## 설치

압축을 푼 폴더에서 아래 파일을 실행하세요. 운영체제를 자동으로 감지해서 맞는 방식으로 설치합니다.

| 운영체제 | 실행할 파일 |
|---|---|
| Windows | `install.bat` 더블클릭 |
| macOS | `install.command` 더블클릭 (막히면 아래 "실행이 막힐 때" 참고) |
| 공통 (직접 실행) | `python3 install.py` |

설치 스크립트가 하는 일:
1. Python 3.10 이상을 찾고, 없으면 설치합니다 (Windows는 winget, Mac은 Homebrew 사용).
2. 전용 가상환경을 만들고 그 안에 yt-dlp 최신 버전을 설치합니다.
3. ffmpeg와 deno(YouTube 처리에 필요)를 찾고, 없으면 자동으로 설치합니다.
4. 브라우저에 연결 프로그램(Native Messaging 호스트)을 등록합니다.
   - Windows는 레지스트리(HKCU)에 등록합니다.
   - Mac은 `~/Library/Application Support/<브라우저>/NativeMessagingHosts`에 등록합니다.
5. 확장 프로그램 폴더를 설치 위치로 복사하고, 그 폴더를 열어 줍니다.

설치가 끝나면 확장 프로그램을 브라우저에 올려 주세요.
1. 주소창에 `chrome://extensions` 입력
2. 오른쪽 위 **개발자 모드** 켜기
3. **압축해제된 확장 프로그램을 로드합니다** 클릭
4. 설치 스크립트가 열어 준 `extension` 폴더 선택

설치 위치:
- Windows: `%LOCALAPPDATA%\YTMP3Saver`
- macOS: `~/Library/Application Support/YTMP3Saver`

### 실행이 막힐 때 (가장 확실한 방법: 터미널에서 실행)
브라우저로 받은 파일에는 "인터넷에서 받은 파일" 표시가 붙어요. macOS(Gatekeeper)와 Windows(SmartScreen)는 이 표시가 붙은 파일을 **더블클릭으로 실행할 때** 검사하고 막아요.
**터미널에서 직접 실행하면 이 검사를 거치지 않아요.**

**macOS**
1. 터미널 앱을 엽니다 (Spotlight에서 "터미널" 검색).
2. `bash ` 를 입력합니다 (bash 뒤에 띄어쓰기 한 칸).
3. Finder에서 `install.command` 파일을 터미널 창으로 끌어다 놓습니다.
4. 엔터를 누릅니다.

또는 시스템 설정 → 개인정보 보호 및 보안 → 맨 아래 **"그래도 열기"** 를 눌러도 됩니다.
macOS 15(Sequoia)부터는 우클릭 → 열기 방법이 더 이상 통하지 않아요.

**Windows**
- **"Windows의 PC 보호"** 파란 창이 뜨면 **추가 정보 → 실행**을 누르세요.
- 미리 막으려면 압축을 풀기 **전에** zip 파일을 우클릭 → 속성 → 아래쪽 **"차단 해제"** 를 체크하고 확인을 누르세요. 그다음 압축을 풀면 경고가 뜨지 않아요.
- 명령 프롬프트에서 압축을 푼 폴더로 이동해 `install.bat`을 입력해 실행해도 됩니다.

### 원라인 설치 (추천 — 차단 자체가 생기지 않음)
아래 한 줄로 설치할 수 있어요 (압축 파일을 받을 필요 없음).
터미널로 직접 받은 파일에는 "인터넷에서 받은 파일" 표시가 붙지 않아서, 처음부터 차단이 생기지 않아요. Homebrew 같은 도구가 쓰는 방식과 같아요.

```bash
# macOS (터미널)
curl -fsSL https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.sh | bash
```
```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.ps1 | iex
```

## 사용법
1. 내 영상 페이지를 열고 확장 아이콘을 클릭합니다.
2. 처음 한 번은 **'이 채널을 내 채널로 등록'** 버튼을 누릅니다. 채널이 여러 개라면 각 채널의 영상 페이지에서 **'추가 등록'** 을 누르면 됩니다. 등록한 채널은 설정에서 확인하고 삭제할 수 있습니다.
3. **MP3로 저장**을 누릅니다. 팝업을 닫아도 다운로드는 계속되고, 끝나면 알림이 옵니다.

- 기본 저장 위치는 `~/Music/YouTube MP3`이며, 팝업의 설정에서 바꿀 수 있습니다.
- 파일 이름은 `영상제목 [영상ID].mp3` 형식입니다.

## 저작권 보호 장치
- **'내 채널'로 등록한 채널의 영상만 저장됩니다.** 등록된 채널이 없으면 아무것도 저장하지 않습니다.
- 채널 확인은 두 번 합니다. PC 호스트가 저장하기 전에 채널을 확인하고, yt-dlp의 `--match-filters` 조건으로 한 번 더 걸러냅니다.
- YouTube 주소만 받습니다. 재생목록 일괄 다운로드는 하지 않습니다 (`--no-playlist`).
- YouTube 정책상 Chrome 웹 스토어에는 올릴 수 없는 형태입니다. 본인 PC에서 개인용으로만 사용하세요.
- 본인 영상의 원본 파일이 필요하다면 YouTube Studio의 **콘텐츠 → ⋮ → 다운로드**를 이용하는 것도 좋습니다.

## 문제 해결
| 증상 | 해결 |
|---|---|
| 배지가 "호스트 없음"으로 표시됨 | 설치 스크립트를 다시 실행한 뒤 브라우저를 재시작하세요. |
| 갑자기 다운로드가 실패함 | 설정에서 **yt-dlp 업데이트**를 누르세요. YouTube 구조가 바뀌면 자주 생기는 일입니다. |
| "로봇 확인" 오류가 남 | 설치 폴더의 `config.json`에서 `"cookies_from_browser": "chrome"`으로 바꾸세요 (Mac Safari 사용자는 `"safari"`). |
| 자세한 오류를 보고 싶음 | 설치 폴더의 `host.log`를 확인하세요. |

## 제거
- Windows: `uninstall.bat` 실행
- Mac: `uninstall.command` 실행
- 공통: `python3 install.py --uninstall`

제거한 뒤 `chrome://extensions`에서 확장 프로그램도 삭제하세요. 저장해 둔 MP3 파일은 지워지지 않습니다.

## 파일 구성
```
install.py / install.bat / install.command   설치 (OS 자동 감지)
uninstall.bat / uninstall.command            제거
host/ytmp3_host.py                           Native Messaging 호스트 (yt-dlp 실행)
extension/                                   Chrome 확장 프로그램 (Manifest V3)
```
확장 ID는 `manifest.json`의 `key` 값으로 고정되어 있습니다 (`mgffcgffjdhjilfkkcfealifgabckodf`).
그래서 어느 PC에 설치해도 호스트 등록이 맞아떨어집니다.

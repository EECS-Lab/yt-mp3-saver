# YT MP3 Saver (개인용)

**본인 채널**의 YouTube 영상을 버튼 하나로 MP3로 저장하는 Chrome 확장 프로그램입니다.
내부적으로는 PC에 설치된 `yt-dlp -x --audio-format mp3`를 실행합니다.
Windows와 macOS를 모두 지원하며, Edge·Brave에서도 동작합니다.

## 설치 한눈에 보기
설치는 두 단계예요.
1. **PC 프로그램 설치**: 명령어 한 줄을 붙여넣으면 끝나요 (5~10분).
2. **Chrome에 확장 프로그램 올리기**: 클릭 몇 번이면 돼요 (1분).

두 단계를 다 해야 동작해요. 운영체제에 맞는 안내를 따라 하세요.
- [Windows 설치](#windows-설치)
- [macOS 설치](#macos-설치)

---

## Windows 설치

### 1단계. PC 프로그램 설치
1. 키보드의 **Windows 키**를 누르고 `powershell`을 입력한 뒤, **Windows PowerShell**을 클릭합니다.
   관리자 권한은 필요 없어요. 일반 실행이면 돼요.
2. 아래 명령어를 **통째로 복사**해서 PowerShell 창에 붙여넣고 **엔터**를 누릅니다.
   PowerShell에서는 마우스 **우클릭**만 해도 붙여넣기가 돼요.
   ```powershell
   irm https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.ps1 | iex
   ```
3. 설치가 진행돼요. 아래 항목 중 PC에 없는 것을 자동으로 설치해요.
   - Python (없을 때만)
   - yt-dlp (전용 공간에 따로 설치)
   - ffmpeg (MP3 변환용)
   - deno (YouTube 처리용)

   처음이면 5~10분 걸릴 수 있어요. 중간에 창을 닫지 마세요.
   winget이 처음 실행되면서 동의를 묻는 문구가 지나갈 수 있는데, 자동으로 동의하도록 되어 있어서 그냥 기다리면 돼요.
4. **"설치 완료!"** 가 나오면 탐색기 창이 하나 열려요. 이 폴더가 2단계에서 쓸 `extension` 폴더예요.
5. PowerShell 창에 "계속하려면 아무 키나 누르십시오"가 나오면 아무 키나 눌러 닫습니다.

> **이런 오류가 나오면**
> - `winget이 없습니다`: [python.org](https://www.python.org/downloads/)에서 Python을 설치하세요. 설치 첫 화면에서 **"Add python.exe to PATH"** 를 반드시 체크해야 해요. 설치 후 PowerShell을 새로 열고 명령어를 다시 실행하세요.
> - `Python 설치 후 위치를 찾지 못했어요`: PowerShell을 닫고 새로 연 뒤, 같은 명령어를 다시 실행하세요.
> - 빨간 글씨로 스크립트 실행 자체가 막혔다는 오류: 학교·회사 PC처럼 관리 정책이 걸린 컴퓨터일 수 있어요. 개인 PC에서 시도하세요.

### 2단계. Chrome에 확장 프로그램 올리기
1. Chrome 주소창에 `chrome://extensions`를 입력하고 엔터를 누릅니다.
2. 오른쪽 위 **개발자 모드** 스위치를 켭니다.
3. 왼쪽 위에 새로 생긴 **압축해제된 확장 프로그램을 로드합니다** 버튼을 클릭합니다.
4. 폴더 선택 창이 열리면, 위쪽 **주소 표시줄**을 클릭하고 아래 경로를 붙여넣은 뒤 엔터를 누릅니다.
   ```
   %LOCALAPPDATA%\YTMP3Saver\extension
   ```
5. 오른쪽 아래 **폴더 선택**을 클릭합니다.
6. **YT MP3 Saver (개인용)** 카드가 생기면 성공이에요.
7. 주소창 오른쪽의 퍼즐 조각 아이콘을 누르고, YT MP3 Saver 옆의 **핀 📌** 을 눌러 고정해 두면 쓰기 편해요.

> Chrome을 켤 때 **"개발자 모드 확장 프로그램 사용 중지"** 같은 알림이 뜨면, **사용 중지를 누르지 말고** 창을 닫으세요.
> 개발자 모드로 직접 올린 확장 프로그램이라 뜨는 안내예요.

### 3단계. 연결 확인
YouTube 영상 페이지에서 확장 아이콘을 눌렀을 때 오른쪽 위에 초록색 **"연결됨"** 이 보이면 설치가 끝난 거예요.
빨간색 **"호스트 없음"** 이 보이면 아래 [문제 해결](#문제-해결)을 보세요.

---

## macOS 설치

### 1단계. PC 프로그램 설치
1. **Cmd + Space**를 누르고 `터미널`을 입력한 뒤 엔터를 눌러 터미널을 엽니다.
2. 아래 명령어를 복사해서 붙여넣고(**Cmd + V**) **엔터**를 누릅니다.
   ```bash
   curl -fsSL https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.sh | bash
   ```
3. 설치가 진행돼요. 아래 항목 중 Mac에 없는 것을 자동으로 설치해요.
   - Homebrew (맥용 프로그램 설치 도구, 없을 때만)
   - Python (없을 때만)
   - yt-dlp (전용 공간에 따로 설치)
   - ffmpeg (MP3 변환용)
   - deno (YouTube 처리용)

   처음이면 10~20분 걸릴 수 있어요. 중간에 터미널 창을 닫지 마세요.
4. **Homebrew가 없는 Mac이라면** "설치할까요? [Y/n]"라고 물어요. **엔터**를 누르면 Homebrew 공식 설치 프로그램이 실행돼요.
   - **Mac 로그인 비밀번호**를 물으면 입력하고 엔터를 누르세요. **입력해도 화면에 아무것도 안 보이는 게 정상**이에요.
   - "Press RETURN to continue"가 나오면 엔터를 누르세요.
   - "Command Line Tools" 설치 창이 뜨면 **설치**를 누르세요. 이 단계가 가장 오래 걸려요.
   - 끝에 영어로 "Next steps"가 나오지만 따로 할 일은 없어요. 설치 스크립트가 알아서 이어서 진행해요.
5. **"설치 완료!"** 가 나오면 Finder 창이 열려요. 엔터를 눌러 마무리합니다.

> **이런 경우엔**
> - `command not found: curl` 같은 오류는 거의 없지만, 나오면 macOS를 최신으로 업데이트한 뒤 다시 시도하세요.
> - 설치 도중 오류로 멈췄다면 같은 명령어를 다시 실행하세요. 이미 설치된 것은 건너뛰고 이어서 진행해요.

### 2단계. Chrome에 확장 프로그램 올리기
1. Chrome 주소창에 `chrome://extensions`를 입력합니다.
2. 오른쪽 위 **개발자 모드**를 켭니다.
3. **압축해제된 확장 프로그램을 로드합니다**를 클릭합니다.
4. 폴더 선택 창에서 **Cmd + Shift + G**를 누르고, 아래 경로를 붙여넣은 뒤 엔터를 누릅니다.
   ```
   ~/Library/Application Support/YTMP3Saver/extension
   ```
   Library 폴더는 Finder에서 숨겨져 있어서, 이렇게 경로를 직접 입력하는 게 가장 빨라요.
5. **선택**을 누릅니다.

6. **YT MP3 Saver (개인용)** 카드가 생기면 성공이에요. 주소창 오른쪽 퍼즐 조각 아이콘에서 **핀 📌** 을 눌러 고정해 두면 편해요.

> Safari에서는 동작하지 않아요. Chrome(또는 Edge·Brave·Arc)에서 사용하세요.

### 3단계. 연결 확인
YouTube 영상 페이지에서 확장 아이콘을 눌러 초록색 **"연결됨"** 이 보이면 끝이에요.
처음 MP3를 저장할 때 macOS가 "Google Chrome이 ○○ 폴더에 접근하려고 합니다"라고 물으면 **허용**을 누르세요 (저장 폴더를 다운로드·데스크탑·문서로 바꾼 경우에 나와요).

---

## 업데이트
1단계 명령어를 **다시 실행**하면 최신 버전으로 업데이트돼요.
등록한 채널과 저장 폴더 설정은 그대로 유지돼요.
업데이트한 뒤에는 `chrome://extensions`에서 YT MP3 Saver 카드의 **새로고침(↻)** 버튼을 눌러 주세요.

## 다른 PC에 설치할 때
그 PC에서 1~3단계를 똑같이 하면 돼요.
단, **'내 채널' 등록은 PC마다 따로 저장돼요.** 새 PC에서도 처음 한 번은 내 영상 페이지에서 채널을 등록해 주세요.

## 다른 설치 방법: 압축 파일로 설치
명령어 대신 파일로 설치하고 싶다면, 이 저장소의 **Code → Download ZIP**으로 받아 압축을 풀고 아래처럼 실행하세요.
- Windows: `install.bat` 더블클릭
- macOS: 터미널에 `bash `(뒤에 띄어쓰기 한 칸)를 입력하고, `install.command` 파일을 터미널 창에 끌어다 놓은 뒤 엔터

브라우저로 받은 파일은 운영체제가 실행을 막을 수 있어요.
- Windows에서 **"Windows의 PC 보호"** 파란 창이 뜨면 **추가 정보 → 실행**을 누르세요. 압축을 풀기 **전에** zip 파일을 우클릭 → 속성 → **"차단 해제"** 를 체크해 두면 경고가 뜨지 않아요.
- macOS에서는 install.command를 더블클릭하면 막혀요. 위처럼 터미널에서 `bash`로 실행하세요. 원라인 설치는 이런 차단이 생기지 않아서 더 편해요.

설치 위치:
- Windows: `%LOCALAPPDATA%\YTMP3Saver`
- macOS: `~/Library/Application Support/YTMP3Saver`

<details>
<summary>설치 스크립트가 하는 일 (자세히)</summary>

1. Python 3.10 이상을 찾고, 없으면 설치합니다 (Windows는 winget, Mac은 Homebrew 사용).
2. 전용 가상환경을 만들고 그 안에 yt-dlp 최신 버전을 설치합니다.
3. ffmpeg와 deno를 찾고, 없으면 자동으로 설치합니다.
4. 브라우저에 연결 프로그램(Native Messaging 호스트)을 등록합니다. Chrome·Edge·Brave를 지원합니다.
   - Windows는 레지스트리(HKCU)에 등록합니다.
   - Mac은 `~/Library/Application Support/<브라우저>/NativeMessagingHosts`에 등록합니다.
5. 확장 프로그램 폴더를 설치 위치로 복사하고, 그 폴더를 열어 줍니다.
</details>

## 사용법
1. 내 영상 페이지를 열고 확장 아이콘을 클릭합니다.
2. 처음 한 번은 **'이 채널을 내 채널로 등록'** 버튼을 누릅니다. 채널이 여러 개라면 각 채널의 영상 페이지에서 **'추가 등록'** 을 누르면 됩니다. 등록한 채널은 설정에서 확인하고 삭제할 수 있습니다.
3. **MP3로 저장**을 누릅니다. 팝업을 닫아도 다운로드는 계속되고, 끝나면 알림이 옵니다.

- 기본 저장 위치는 `음악` 폴더 안의 `YouTube MP3`입니다 (Windows: `C:\Users\사용자이름\Music\YouTube MP3`, Mac: `~/Music/YouTube MP3`). 팝업의 **설정 → 저장 폴더**에서 바꿀 수 있고, **저장 폴더 열기** 버튼으로 바로 열 수 있습니다.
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
| 배지가 "호스트 없음"으로 표시됨 | 1단계 명령어를 다시 실행하고, Chrome을 완전히 종료했다가 다시 켜세요. |
| 확장 프로그램 카드에 "오류" 버튼이 보임 | 카드의 새로고침(↻)을 누르세요. 그래도 남아 있으면 오류 내용을 캡처해 두세요. |
| 저장 버튼이 회색으로 눌리지 않음 | 아직 '내 채널'로 등록하지 않은 채널의 영상이에요. 내 채널이라면 등록 버튼을 누르세요. |
| 갑자기 다운로드가 실패함 | 설정에서 **yt-dlp 업데이트**를 누르세요. YouTube 구조가 바뀌면 자주 생기는 일입니다. |
| "로봇 확인" 오류가 남 | 설치 폴더의 `config.json`에서 `"cookies_from_browser": "chrome"`으로 바꾸세요 (Mac Safari 사용자는 `"safari"`). |
| Mac에서 `brew upgrade` 후 갑자기 "호스트 없음" | Homebrew가 Python을 새 버전으로 바꾸면 생길 수 있어요. 1단계 명령어를 다시 실행하세요. |
| 자세한 오류를 보고 싶음 | 설치 폴더의 `host.log`를 확인하세요. |

## 제거
**Windows** (PowerShell)
```powershell
$env:YTMP3_UNINSTALL=1; irm https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.ps1 | iex
```
**macOS** (터미널)
```bash
curl -fsSL https://raw.githubusercontent.com/EECS-Lab/yt-mp3-saver/main/bootstrap/install.sh | bash -s -- --uninstall
```
압축 파일로 설치했다면 `uninstall.bat`(Windows) 또는 `uninstall.command`(Mac)를 실행해도 돼요.

제거한 뒤 `chrome://extensions`에서 확장 프로그램도 삭제하세요. 저장해 둔 MP3 파일은 지워지지 않습니다.

## 파일 구성
```
bootstrap/install.sh, install.ps1             원라인 설치
install.py / install.bat / install.command   설치 (OS 자동 감지)
uninstall.bat / uninstall.command            제거
host/ytmp3_host.py                           Native Messaging 호스트 (yt-dlp 실행)
extension/                                   Chrome 확장 프로그램 (Manifest V3)
```
확장 ID는 `manifest.json`의 `key` 값으로 고정되어 있습니다 (`mgffcgffjdhjilfkkcfealifgabckodf`).
그래서 어느 PC에 설치해도 호스트 등록이 맞아떨어집니다.

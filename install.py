#!/usr/bin/env python3
"""YT MP3 Saver 설치 스크립트 — 운영체제를 자동 감지해 맞는 방식으로 설치한다.

  python install.py              설치 (또는 재설치/업데이트)
  python install.py --uninstall  제거

하는 일:
  1) 설치 폴더 생성, 호스트 프로그램 복사
  2) 전용 가상환경(venv)을 만들고 yt-dlp 설치
  3) ffmpeg / deno(유튜브 처리용 JS 런타임) 찾기 → 없으면 brew·winget으로 설치
  4) Chrome·Edge·Brave에 Native Messaging 호스트 등록
     - Windows: 레지스트리(HKCU) 등록
     - macOS / Linux: 브라우저별 NativeMessagingHosts 폴더에 JSON 배치
  5) 확장 프로그램 폴더를 설치 폴더로 복사하고 위치 안내
"""
import argparse
import glob
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

HOST_NAME = "com.ytmp3.saver"
EXTENSION_ID = "mgffcgffjdhjilfkkcfealifgabckodf"  # manifest.json의 "key"로 고정된 ID
SRC = Path(__file__).resolve().parent
SYSTEM = platform.system()  # "Windows" | "Darwin" | "Linux"
HOME = Path.home()

for _s in (sys.stdout, sys.stderr):  # Windows 콘솔(cp949)에서 특수문자 출력 오류 방지
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass


# ---------------------------------------------------------------- 출력
def step(msg):
    print(f"\n▶ {msg}", flush=True)


def ok(msg):
    print(f"  ✔ {msg}", flush=True)


def warn(msg):
    print(f"  ! {msg}", flush=True)


def fail(msg):
    print(f"\n✖ {msg}", flush=True)
    sys.exit(1)


def run(cmd, check=True, quiet=False):
    kw = {"capture_output": True, "text": True} if quiet else {}
    r = subprocess.run(cmd, **kw)
    if check and r.returncode != 0:
        raise RuntimeError(f"명령 실패({r.returncode}): {' '.join(map(str, cmd))}")
    return r


# ---------------------------------------------------------------- OS별 경로
def install_dir():
    if SYSTEM == "Windows":
        return Path(os.environ.get("LOCALAPPDATA", HOME / "AppData" / "Local")) / "YTMP3Saver"
    if SYSTEM == "Darwin":
        return HOME / "Library" / "Application Support" / "YTMP3Saver"
    return HOME / ".local" / "share" / "ytmp3saver"


def venv_python(d):
    return d / "venv" / ("Scripts/python.exe" if SYSTEM == "Windows" else "bin/python")


def browser_manifest_dirs():
    """macOS/Linux: (브라우저 이름, NativeMessagingHosts 폴더) 목록."""
    if SYSTEM == "Darwin":
        base = HOME / "Library" / "Application Support"
        cands = {
            "Chrome": base / "Google/Chrome",
            "Chrome Beta": base / "Google/Chrome Beta",
            "Edge": base / "Microsoft Edge",
            "Brave": base / "BraveSoftware/Brave-Browser",
            "Chromium": base / "Chromium",
            "Arc": base / "Arc/User Data",
        }
    else:
        base = HOME / ".config"
        cands = {
            "Chrome": base / "google-chrome",
            "Chromium": base / "chromium",
            "Edge": base / "microsoft-edge",
            "Brave": base / "BraveSoftware/Brave-Browser",
        }
    out = [(n, p / "NativeMessagingHosts") for n, p in cands.items() if p.exists()]
    if not any(n == "Chrome" for n, _ in out):  # Chrome은 아직 실행 전이어도 항상 등록
        out.insert(0, ("Chrome", cands["Chrome"] / "NativeMessagingHosts"))
    return out


WIN_REG_KEYS = {
    "Chrome": r"Software\Google\Chrome\NativeMessagingHosts",
    "Edge": r"Software\Microsoft\Edge\NativeMessagingHosts",
    "Brave": r"Software\BraveSoftware\Brave-Browser\NativeMessagingHosts",
    "Chromium": r"Software\Chromium\NativeMessagingHosts",
}


# ---------------------------------------------------------------- 도구 찾기/설치
def find_tool(name):
    exe = name + (".exe" if SYSTEM == "Windows" else "")
    hit = shutil.which(name)
    if hit:
        return hit
    cands = []
    if SYSTEM == "Darwin":
        cands = [f"/opt/homebrew/bin/{name}", f"/usr/local/bin/{name}", str(HOME / f".deno/bin/{name}")]
    elif SYSTEM == "Windows":
        la = os.environ.get("LOCALAPPDATA", "")
        cands = [
            os.path.join(la, "Microsoft", "WinGet", "Links", exe),
            *glob.glob(os.path.join(la, "Microsoft", "WinGet", "Packages", "*", "**", exe), recursive=True),
            os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "ffmpeg", "bin", exe),
            os.path.join(os.environ.get("USERPROFILE", ""), "scoop", "shims", exe),
            os.path.join(os.environ.get("USERPROFILE", ""), ".deno", "bin", exe),
            os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"), "chocolatey", "bin", exe),
        ]
    else:
        cands = [f"/usr/bin/{name}", f"/usr/local/bin/{name}", str(HOME / f".deno/bin/{name}")]
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


def install_with_pkg_manager(brew_name, winget_id):
    try:
        if SYSTEM == "Darwin":
            brew = find_tool("brew")
            if not brew:
                warn("Homebrew가 없어 자동 설치를 건너뛰어요.")
                return False
            print(f"  Homebrew로 {brew_name} 설치 중… (몇 분 걸릴 수 있어요)")
            run([brew, "install", brew_name])
            return True
        if SYSTEM == "Windows":
            if not shutil.which("winget"):
                warn("winget이 없어 자동 설치를 건너뛰어요.")
                return False
            print(f"  winget으로 {winget_id} 설치 중…")
            r = run(["winget", "install", "-e", "--id", winget_id, "--scope", "user",
                     "--accept-package-agreements", "--accept-source-agreements"], check=False)
            if r.returncode != 0:  # 일부 패키지는 user scope 미지원 → scope 없이 재시도
                run(["winget", "install", "-e", "--id", winget_id,
                     "--accept-package-agreements", "--accept-source-agreements"], check=False)
            return True
        warn(f"Linux에서는 패키지 관리자로 {brew_name}을(를) 직접 설치해 주세요 (예: sudo apt install {brew_name}).")
    except Exception as e:  # noqa: BLE001
        warn(f"자동 설치 실패: {e}")
    return False


def ensure_ffmpeg(py):
    path = find_tool("ffmpeg")
    if not path:
        install_with_pkg_manager("ffmpeg", "Gyan.FFmpeg")
        path = find_tool("ffmpeg")
    if not path:
        warn("시스템 ffmpeg를 못 찾아서, 파이썬 패키지(imageio-ffmpeg)에 포함된 ffmpeg를 사용해요.")
        run([str(py), "-m", "pip", "install", "--quiet", "imageio-ffmpeg"])
        path = run([str(py), "-c", "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"],
                   quiet=True).stdout.strip()
    return path or None


def ensure_deno():
    path = find_tool("deno")
    if not path:
        install_with_pkg_manager("deno", "DenoLand.Deno")
        path = find_tool("deno")
    return path


# ---------------------------------------------------------------- 설치
def write_launcher(d):
    py = venv_python(d)
    host = d / "ytmp3_host.py"
    if SYSTEM == "Windows":
        launcher = d / "ytmp3_host.bat"
        launcher.write_text(f'@echo off\r\n"{py}" -u "{host}" %*\r\n', encoding="utf-8")
    else:
        launcher = d / "ytmp3_host.sh"
        launcher.write_text(f'#!/bin/sh\nexec "{py}" -u "{host}" "$@"\n', encoding="utf-8")
        launcher.chmod(0o755)
    return launcher


def register_host(d, launcher):
    manifest = {
        "name": HOST_NAME,
        "description": "YT MP3 Saver native host (yt-dlp)",
        "path": str(launcher),
        "type": "stdio",
        "allowed_origins": [f"chrome-extension://{EXTENSION_ID}/"],
    }
    if SYSTEM == "Windows":
        import winreg
        mpath = d / f"{HOST_NAME}.json"
        mpath.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        for browser, key in WIN_REG_KEYS.items():
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, f"{key}\\{HOST_NAME}") as k:
                winreg.SetValueEx(k, "", 0, winreg.REG_SZ, str(mpath))
            ok(f"{browser} 레지스트리 등록")
    else:
        for browser, folder in browser_manifest_dirs():
            folder.mkdir(parents=True, exist_ok=True)
            (folder / f"{HOST_NAME}.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
            ok(f"{browser} 등록 → {folder}")


def open_in_file_manager(path):
    try:
        if SYSTEM == "Windows":
            os.startfile(str(path))  # noqa
        elif SYSTEM == "Darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:  # noqa: BLE001
        pass


def install():
    os_name = {"Windows": "Windows", "Darwin": "macOS", "Linux": "Linux"}.get(SYSTEM, SYSTEM)
    print(f"YT MP3 Saver 설치를 시작해요. 감지된 운영체제: {os_name} ({platform.machine()})")

    if sys.version_info < (3, 10):
        fail(f"Python 3.10 이상이 필요해요. 현재: {platform.python_version()}")

    for f in ("host/ytmp3_host.py", "extension/manifest.json"):
        if not (SRC / f).exists():
            fail(f"설치 파일이 빠져 있어요: {f}  (압축을 모두 푼 폴더에서 실행해 주세요)")

    d = install_dir()
    step(f"설치 폴더 준비: {d}")
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC / "host" / "ytmp3_host.py", d / "ytmp3_host.py")
    ext_dst = d / "extension"
    if ext_dst.exists():
        shutil.rmtree(ext_dst)
    shutil.copytree(SRC / "extension", ext_dst)
    ok("호스트·확장 프로그램 파일 복사")
    if SYSTEM == "Darwin":  # 브라우저로 받은 파일에 붙은 격리(quarantine) 표시를 설치본에서 제거
        subprocess.run(["xattr", "-dr", "com.apple.quarantine", str(d)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    step("전용 파이썬 환경 만들고 yt-dlp 설치")
    py = venv_python(d)
    if not py.exists():
        run([sys.executable, "-m", "venv", str(d / "venv")])
    run([str(py), "-m", "pip", "install", "--quiet", "--upgrade", "pip"], check=False)
    run([str(py), "-m", "pip", "install", "--quiet", "--upgrade", "yt-dlp[default]"])
    ver = run([str(py), "-m", "yt_dlp", "--version"], quiet=True).stdout.strip()
    ok(f"yt-dlp {ver}")

    step("ffmpeg 확인 (MP3 변환에 필요)")
    ffmpeg = ensure_ffmpeg(py)
    ok(f"ffmpeg: {ffmpeg}") if ffmpeg else warn("ffmpeg를 준비하지 못했어요. MP3 변환이 실패할 수 있어요.")

    step("deno 확인 (YouTube 처리에 필요한 JS 런타임)")
    deno = ensure_deno()
    ok(f"deno: {deno}") if deno else warn("deno를 준비하지 못했어요. 일부 영상이 실패하면 deno를 설치 후 재실행하세요.")

    step("설정 파일 작성")
    cfg_path = d / "config.json"
    cfg = {}
    if cfg_path.exists():  # 재설치 시 '내 채널'과 저장 폴더는 유지
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        except ValueError:
            cfg = {}
    cfg.setdefault("output_dir", str(HOME / "Music" / "YouTube MP3"))
    cfg.setdefault("allowed_channels", [])
    cfg.setdefault("cookies_from_browser", None)
    cfg["ffmpeg_location"] = ffmpeg
    cfg["deno_location"] = deno
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    Path(cfg["output_dir"]).mkdir(parents=True, exist_ok=True)
    ok(f"저장 폴더: {cfg['output_dir']}")

    step("브라우저에 Native Messaging 호스트 등록")
    register_host(d, write_launcher(d))

    print("\n" + "=" * 60)
    print("설치 완료! 마지막으로 확장 프로그램을 브라우저에 올려 주세요.")
    print("=" * 60)
    print("  1. Chrome 주소창에 chrome://extensions 입력")
    print("  2. 오른쪽 위 '개발자 모드' 켜기")
    print("  3. '압축해제된 확장 프로그램을 로드합니다' 클릭")
    print(f"  4. 이 폴더 선택 →  {ext_dst}")
    print("  (이미 로드했다면 확장 카드의 새로고침 ↻ 버튼만 누르면 돼요)")
    print("\n이 폴더를 지금 열어 드릴게요.")
    open_in_file_manager(ext_dst)


def uninstall():
    d = install_dir()
    step("브라우저 등록 해제")
    if SYSTEM == "Windows":
        import winreg
        for browser, key in WIN_REG_KEYS.items():
            try:
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, f"{key}\\{HOST_NAME}")
                ok(f"{browser} 레지스트리 삭제")
            except FileNotFoundError:
                pass
    else:
        for browser, folder in browser_manifest_dirs():
            f = folder / f"{HOST_NAME}.json"
            if f.exists():
                f.unlink()
                ok(f"{browser} 등록 삭제")
    step(f"설치 폴더 삭제: {d}")
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
        ok("삭제 완료")
    print("\n제거 완료. chrome://extensions 에서 확장 프로그램도 '삭제'해 주세요.")
    print("저장해 둔 MP3 파일은 지우지 않았어요.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="YT MP3 Saver installer")
    ap.add_argument("--uninstall", action="store_true", help="제거")
    args = ap.parse_args()
    try:
        uninstall() if args.uninstall else install()
    except KeyboardInterrupt:
        fail("사용자가 중단했어요.")
    except Exception as e:  # noqa: BLE001
        fail(f"설치 중 오류: {e}")

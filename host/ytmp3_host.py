#!/usr/bin/env python3
"""YT MP3 Saver — Native Messaging host.

Chrome 확장 프로그램이 이 프로그램을 실행하고, stdin/stdout으로 메시지를 주고받는다.
(메시지 형식: 4바이트 길이(리틀엔디언) + UTF-8 JSON)

주의: stdout은 Chrome과의 통신 채널이므로 print()를 절대 쓰지 말 것. 로그는 host.log에 남긴다.
"""
import json
import os
import platform
import re
import struct
import subprocess
import sys
import traceback
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / "config.json"
LOG_PATH = HERE / "host.log"
IS_WIN = platform.system() == "Windows"

ALLOWED_HOSTS = {"www.youtube.com", "youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be"}
CHANNEL_ID_RE = re.compile(r"^UC[\w-]{20,30}$")

if IS_WIN:
    import msvcrt
    msvcrt.setmode(sys.stdin.fileno(), os.O_BINARY)
    msvcrt.setmode(sys.stdout.fileno(), os.O_BINARY)
    NO_WINDOW = subprocess.CREATE_NO_WINDOW
else:
    NO_WINDOW = 0


# ---------------------------------------------------------------- 공통 유틸
def log(*parts):
    try:
        if LOG_PATH.exists() and LOG_PATH.stat().st_size > 512_000:
            LOG_PATH.unlink()
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(" ".join(str(p) for p in parts) + "\n")
    except OSError:
        pass


def read_message():
    raw_len = sys.stdin.buffer.read(4)
    if len(raw_len) < 4:
        return None
    (length,) = struct.unpack("<I", raw_len)
    data = sys.stdin.buffer.read(length)
    return json.loads(data.decode("utf-8"))


def send(msg):
    data = json.dumps(msg, ensure_ascii=False).encode("utf-8")
    sys.stdout.buffer.write(struct.pack("<I", len(data)))
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


def load_config():
    try:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cfg = {}
    cfg.setdefault("output_dir", str(Path.home() / "Music" / "YouTube MP3"))
    cfg.setdefault("allowed_channels", [])
    cfg.setdefault("ffmpeg_location", None)
    cfg.setdefault("deno_location", None)
    cfg.setdefault("cookies_from_browser", None)
    return cfg


def save_config(cfg):
    CONFIG_PATH.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


def public_config(cfg):
    return {"output_dir": cfg["output_dir"], "allowed_channels": cfg["allowed_channels"]}


def validate_url(url):
    if not isinstance(url, str) or url.startswith("-"):
        raise ValueError("잘못된 URL이에요.")
    p = urlparse(url)
    if p.scheme != "https" or p.hostname not in ALLOWED_HOSTS:
        raise ValueError("YouTube 영상 주소만 사용할 수 있어요.")
    return url


def child_env():
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def ytdlp_base(cfg):
    """venv의 파이썬으로 yt-dlp 모듈을 실행 (PATH 문제를 피하기 위해 절대 경로 사용)."""
    cmd = [sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-colors", "--ignore-config"]
    if cfg.get("ffmpeg_location"):
        cmd += ["--ffmpeg-location", cfg["ffmpeg_location"]]
    if cfg.get("cookies_from_browser"):  # 예: "chrome", "edge", "safari", "firefox"
        cmd += ["--cookies-from-browser", str(cfg["cookies_from_browser"])]
    if cfg.get("deno_location"):
        cmd += ["--js-runtimes", f"deno:{cfg['deno_location']}"]
    return cmd


def last_error(lines):
    errs = [l for l in lines if l.startswith("ERROR")]
    text = (errs[-1] if errs else (lines[-1] if lines else "알 수 없는 오류")).strip()
    if "confirm you" in text and "bot" in text:
        return ("YouTube가 로봇 확인을 요구해요. 설치 폴더의 config.json에서 "
                '"cookies_from_browser": "chrome" 으로 바꾼 뒤 다시 시도해 보세요.')
    if "Requested format is not available" in text or "n challenge" in text:
        return "YouTube 처리 방식이 바뀌었을 수 있어요. 설정 → 'yt-dlp 업데이트'를 눌러 주세요."
    return text[:400]


# ---------------------------------------------------------------- 명령 처리
def fetch_channel(cfg, url):
    cmd = ytdlp_base(cfg) + [
        "--skip-download", "--print", "%(channel_id)s\t%(channel)s\t%(title)s", "--", url,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=90, env=child_env(), creationflags=NO_WINDOW)
    out = [l for l in r.stdout.splitlines() if "\t" in l]
    if r.returncode != 0 or not out:
        raise RuntimeError(last_error((r.stderr or r.stdout).splitlines()))
    channel_id, channel, title = (out[-1].split("\t") + ["", ""])[:3]
    return channel_id, channel, title


def cmd_get_channel(cfg, msg):
    url = validate_url(msg.get("url"))
    channel_id, channel, title = fetch_channel(cfg, url)
    send({"type": "channel", "channel_id": channel_id, "channel": channel, "title": title})


def cmd_download(cfg, msg):
    url = validate_url(msg.get("url"))
    allowed = {c["id"] for c in cfg["allowed_channels"]}
    if not allowed:
        send({"type": "skipped", "message": "등록된 '내 채널'이 없어 저장하지 않았어요."})
        return

    send({"type": "progress", "percent": 0, "message": "영상 정보 확인 중…"})
    channel_id, channel, _ = fetch_channel(cfg, url)
    if channel_id not in allowed:
        send({"type": "skipped", "message": f"'{channel}'은(는) 내 채널로 등록되지 않아 저장하지 않았어요."})
        return

    out_dir = Path(cfg["output_dir"]).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)

    cmd = ytdlp_base(cfg) + [
        "-x", "--audio-format", "mp3", "--audio-quality", "0",
        "--embed-metadata",
        "--newline", "--progress",
        "--progress-template", "download:[PROG]%(progress._percent_str)s|%(progress._eta_str)s",
        "--print", "after_move:[FILE]%(filepath)s",
        "-o", str(out_dir / "%(title)s [%(id)s].%(ext)s"),
    ]
    # 이중 안전장치: yt-dlp 단계에서도 내 채널만 통과
    for cid in allowed:
        cmd += ["--match-filters", f"channel_id={cid}"]
    cmd += ["--", url]
    log("RUN", cmd)

    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            encoding="utf-8", errors="replace", bufsize=1,
                            env=child_env(), creationflags=NO_WINDOW)
    lines, saved_file, last_pct = [], None, -1
    for line in proc.stdout:
        line = line.rstrip()
        if not line:
            continue
        if line.startswith("[PROG]"):
            pct_s, _, eta = line[6:].partition("|")
            try:
                pct = int(float(pct_s.strip().rstrip("%")))
            except ValueError:
                continue
            if pct != last_pct:
                last_pct = pct
                text = "MP3로 변환 중…" if pct >= 100 else f"다운로드 {pct}% · 남은 시간 {eta.strip()}"
                send({"type": "progress", "percent": min(pct, 99), "message": text})
        elif line.startswith("[FILE]"):
            saved_file = line[6:].strip()
        else:
            lines.append(line)
    proc.wait()
    log("EXIT", proc.returncode, saved_file, lines[-5:])

    if proc.returncode == 0 and saved_file:
        send({"type": "done", "file": saved_file})
    elif proc.returncode == 0:
        send({"type": "skipped", "message": "필터 조건에 맞지 않아 저장하지 않았어요."})
    else:
        send({"type": "error", "message": last_error(lines)})


def cmd_register_channel(cfg, msg):
    cid, name = msg.get("channel_id", ""), str(msg.get("name") or "")[:100]
    if not CHANNEL_ID_RE.match(cid):
        raise ValueError("올바른 채널 ID가 아니에요.")
    if all(c["id"] != cid for c in cfg["allowed_channels"]):
        cfg["allowed_channels"].append({"id": cid, "name": name})
        save_config(cfg)
    send({"type": "config", "config": public_config(cfg)})


def cmd_remove_channel(cfg, msg):
    cid = msg.get("channel_id")
    cfg["allowed_channels"] = [c for c in cfg["allowed_channels"] if c["id"] != cid]
    save_config(cfg)
    send({"type": "config", "config": public_config(cfg)})


def cmd_set_output_dir(cfg, msg):
    path = Path(str(msg.get("path") or "")).expanduser()
    if not str(path).strip() or not path.is_absolute():
        raise ValueError("전체 경로(절대 경로)를 입력해 주세요.")
    path.mkdir(parents=True, exist_ok=True)
    test = path / ".ytmp3_write_test"
    test.write_text("ok")
    test.unlink()
    cfg["output_dir"] = str(path)
    save_config(cfg)
    send({"type": "config", "config": public_config(cfg)})


def cmd_open_folder(cfg, _msg):
    path = Path(cfg["output_dir"]).expanduser()
    path.mkdir(parents=True, exist_ok=True)
    if IS_WIN:
        os.startfile(str(path))  # noqa
    elif platform.system() == "Darwin":
        subprocess.Popen(["open", str(path)])
    else:
        subprocess.Popen(["xdg-open", str(path)])
    send({"type": "ok"})


def cmd_update_ytdlp(_cfg, _msg):
    r = subprocess.run([sys.executable, "-m", "pip", "install", "-U", "--quiet", "yt-dlp[default]"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=180, env=child_env(), creationflags=NO_WINDOW)
    v = subprocess.run([sys.executable, "-m", "yt_dlp", "--version"], capture_output=True, text=True,
                       timeout=30, creationflags=NO_WINDOW)
    if r.returncode == 0:
        send({"type": "ok", "message": f"yt-dlp 최신 버전: {v.stdout.strip()}"})
    else:
        send({"type": "error", "message": last_error(r.stderr.splitlines())})


def cmd_get_config(cfg, _msg):
    send({"type": "config", "config": public_config(cfg)})


COMMANDS = {
    "get_config": cmd_get_config,
    "get_channel": cmd_get_channel,
    "download": cmd_download,
    "register_channel": cmd_register_channel,
    "remove_channel": cmd_remove_channel,
    "set_output_dir": cmd_set_output_dir,
    "open_folder": cmd_open_folder,
    "update_ytdlp": cmd_update_ytdlp,
}


def main():
    while True:
        try:
            msg = read_message()
        except Exception:
            log("READ FAIL", traceback.format_exc())
            return
        if msg is None:
            return
        cfg = load_config()
        handler = COMMANDS.get(msg.get("cmd"))
        try:
            if not handler:
                raise ValueError(f"알 수 없는 명령: {msg.get('cmd')}")
            handler(cfg, msg)
        except subprocess.TimeoutExpired:
            send({"type": "error", "message": "시간이 너무 오래 걸려 중단했어요. 네트워크를 확인해 주세요."})
        except Exception as e:  # noqa: BLE001
            log("ERR", traceback.format_exc())
            send({"type": "error", "message": str(e) or e.__class__.__name__})


def selftest(url=None):
    """사람이 터미널에서 직접 실행하는 자가 진단: python ytmp3_host.py --selftest [영상URL]"""
    cfg = load_config()
    results = []

    def check(name, ok, detail="", warn_only=False):
        if not warn_only:
            results.append(ok)
        tag = "OK  " if ok else ("WARN" if warn_only else "BAD ")
        print(f"[{tag}] {name}" + (f" - {detail}" if detail else ""))

    print(f"YT MP3 Saver 자가 진단 ({platform.system()} {platform.machine()})")
    print(f"설치 폴더: {HERE}\n")
    check("Python 3.10 이상", sys.version_info >= (3, 10), platform.python_version())
    try:
        v = subprocess.run([sys.executable, "-m", "yt_dlp", "--version"], capture_output=True,
                           text=True, timeout=60, creationflags=NO_WINDOW)
        check("yt-dlp 설치", v.returncode == 0, v.stdout.strip() or v.stderr.strip()[:200])
    except Exception as e:  # noqa: BLE001
        check("yt-dlp 설치", False, str(e))
    ff = cfg.get("ffmpeg_location")
    check("ffmpeg", bool(ff) and Path(ff).exists(), ff or "설정 없음")
    deno = cfg.get("deno_location")
    check("deno", bool(deno) and Path(deno).exists(),
          deno or "없음 (대부분 동작하지만, 저장이 실패하면 deno 설치 후 재설치)", warn_only=True)
    out = Path(cfg["output_dir"]).expanduser()
    try:
        out.mkdir(parents=True, exist_ok=True)
        t = out / ".ytmp3_write_test"
        t.write_text("ok")
        t.unlink()
        check("저장 폴더 쓰기", True, str(out))
    except OSError as e:
        check("저장 폴더 쓰기", False, f"{out} ({e})")
    n = len(cfg["allowed_channels"])
    check("내 채널 등록", n > 0, f"{n}개" + ("" if n else " (확장 팝업에서 등록 필요)"))
    launcher = HERE / ("ytmp3_host.bat" if IS_WIN else "ytmp3_host.sh")
    check("실행 파일(launcher)", launcher.exists(), str(launcher))
    if url:
        try:
            cid, ch, title = fetch_channel(cfg, validate_url(url))
            mine = any(c["id"] == cid for c in cfg["allowed_channels"])
            check("영상 정보 가져오기", True, f"{title} / 채널: {ch} ({cid})")
            check("이 영상이 내 채널인가", mine, "" if mine else "등록 안 된 채널이라 저장되지 않음")
        except Exception as e:  # noqa: BLE001
            check("영상 정보 가져오기", False, str(e))
    print("\n결과:", "모두 정상" if all(results) else "BAD 항목을 확인하세요 (README의 '문제 진단 가이드' 참고)")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        for _s in (sys.stdout, sys.stderr):
            try:
                _s.reconfigure(encoding="utf-8", errors="replace")
            except Exception:  # noqa: BLE001
                pass
        selftest(sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        main()

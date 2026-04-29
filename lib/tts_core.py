"""
Core orchestration: read state, prepare text, dispatch to provider, manage PID.

Standalone CLI for fast iteration:
    echo "Hello world" | python3 lib/tts_core.py
    python3 lib/tts_core.py --kill
"""
from __future__ import annotations

import argparse
import os
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from markdown_strip import DEFAULT_MAX_CHARS, prepare_for_speech  # noqa: E402
from providers import pick_and_speak  # noqa: E402

STATE_DIR = Path.home() / ".claude" / "tts"
ENV_FILE = STATE_DIR / "tts.env"
MUTE_FILE = STATE_DIR / "muted"
PID_FILE = STATE_DIR / "playback.pid"
LOG_FILE = STATE_DIR / "speak.log"

DEFAULTS = {
    "VOICE_ID": "EXAVITQu4vr4xnSDxMaL",  # Sarah — premade, free-tier accessible
    "MODEL_ID": "eleven_flash_v2_5",
    "SPEED": "1.0",
    "MAX_CHARS": str(DEFAULT_MAX_CHARS),
    "SAY_VOICE": "Samantha",
}


def _ensure_state_dir() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)


def _log(msg: str) -> None:
    _ensure_state_dir()
    with LOG_FILE.open("a") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")


def load_config() -> dict:
    """Read ~/.claude/tts/tts.env (KEY=VALUE) and merge over defaults + os.environ."""
    cfg = dict(DEFAULTS)
    if ENV_FILE.exists():
        for raw in ENV_FILE.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            cfg[k.strip()] = v.strip().strip('"').strip("'")
    for k in list(cfg.keys()) + ["ELEVENLABS_API_KEY"]:
        if k in os.environ and os.environ[k]:
            cfg[k] = os.environ[k]
    return cfg


def is_muted() -> bool:
    return MUTE_FILE.exists()


def kill_active_playback() -> bool:
    """Kill any in-flight mpv/say. Returns True if something was killed."""
    if not PID_FILE.exists():
        return False
    try:
        pgid = int(PID_FILE.read_text().strip())
    except (ValueError, OSError):
        PID_FILE.unlink(missing_ok=True)
        return False

    killed = False
    try:
        os.killpg(pgid, signal.SIGTERM)
        killed = True
    except ProcessLookupError:
        pass
    except PermissionError:
        _log(f"kill: permission denied for pgid {pgid}")

    if killed:
        for _ in range(10):  # up to ~200ms
            time.sleep(0.02)
            try:
                os.killpg(pgid, 0)
            except (ProcessLookupError, PermissionError):
                # Gone (or pgid reaped — same outcome).
                break
        else:
            try:
                os.killpg(pgid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass

    PID_FILE.unlink(missing_ok=True)
    return killed


def speak(text: str) -> int:
    _ensure_state_dir()

    if is_muted():
        return 0

    cfg = load_config()
    prepared = prepare_for_speech(text, max_chars=int(cfg.get("MAX_CHARS", DEFAULT_MAX_CHARS)))
    if not prepared:
        return 0

    # Defensive: kill any stale playback before starting a new one.
    kill_active_playback()

    try:
        playback = pick_and_speak(
            prepared,
            api_key=cfg.get("ELEVENLABS_API_KEY") or None,
            voice_id=cfg["VOICE_ID"],
            model_id=cfg["MODEL_ID"],
            speed=float(cfg.get("SPEED", 1.0)),
            say_voice=cfg.get("SAY_VOICE"),
        )
    except Exception as e:
        _log(f"speak error: {e!r}")
        return 0  # Never block Claude.

    PID_FILE.write_text(str(playback.pgid))
    try:
        playback.pump()  # blocks while streaming chunks; finishes when stream ends or mpv dies
        playback.proc.wait()
    except KeyboardInterrupt:
        kill_active_playback()
    finally:
        # Only clear the pid file if it still points at our process.
        try:
            current = int(PID_FILE.read_text().strip()) if PID_FILE.exists() else None
        except (ValueError, OSError):
            current = None
        if current == playback.pgid:
            PID_FILE.unlink(missing_ok=True)

    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="TTS core for Claude Code.")
    parser.add_argument("--kill", action="store_true", help="Stop any in-flight playback.")
    parser.add_argument("--text", help="Text to speak (otherwise reads stdin).")
    args = parser.parse_args(argv)

    if args.kill:
        kill_active_playback()
        return 0

    text = args.text if args.text is not None else (
        sys.stdin.read() if not sys.stdin.isatty() else ""
    )
    return speak(text)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

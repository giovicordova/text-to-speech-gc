"""
Pluggable TTS providers. ElevenLabs is the primary; macOS `say` is the
no-key fallback so the install never breaks silently.

Each provider returns a Playback whose `pump()` method actually pushes
audio. The split lets the caller register the PID *before* streaming
begins so an interrupt fired mid-stream has something to kill.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional


@dataclass
class Playback:
    """Audio process plus a pump() that drives chunks into it."""
    proc: subprocess.Popen
    pgid: int
    pump: Callable[[], None] = field(default=lambda: None)


def _spawn_mpv() -> subprocess.Popen:
    if shutil.which("mpv") is None:
        raise RuntimeError(
            "mpv is required for ElevenLabs playback. "
            "Install with `brew install mpv` (macOS) or `apt install mpv` (Linux)."
        )
    return subprocess.Popen(
        ["mpv", "--no-terminal", "--really-quiet", "--no-cache", "-"],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def speak_elevenlabs(
    text: str,
    *,
    api_key: str,
    voice_id: str,
    model_id: str = "eleven_flash_v2_5",
    speed: float = 1.0,
) -> Playback:
    """Spawn mpv now; return a Playback whose pump() streams chunks into it.

    Splitting spawn from streaming lets the caller register the PID before
    any chunks flow, so an interrupt mid-stream actually has a process to kill.
    """
    from elevenlabs.client import ElevenLabs  # lazy import; not needed for fallback

    client = ElevenLabs(api_key=api_key)
    audio = client.text_to_speech.stream(
        text=text,
        voice_id=voice_id,
        model_id=model_id,
        voice_settings={"speed": speed} if speed and speed != 1.0 else None,
    )

    proc = _spawn_mpv()
    pgid = os.getpgid(proc.pid)

    def pump() -> None:
        try:
            for chunk in audio:
                if not chunk:
                    continue
                if isinstance(chunk, str):
                    chunk = chunk.encode("utf-8", errors="ignore")
                try:
                    proc.stdin.write(chunk)
                except (BrokenPipeError, ValueError):
                    # mpv was killed mid-stream (interrupt). Bail quietly.
                    break
        finally:
            try:
                proc.stdin.close()
            except (BrokenPipeError, ValueError):
                pass

    return Playback(proc=proc, pgid=pgid, pump=pump)


def speak_say(
    text: str,
    *,
    voice_id: Optional[str] = None,
    speed: float = 1.0,
) -> Playback:
    """macOS `say` fallback. Quality drops, but no API key required."""
    if shutil.which("say") is None:
        raise RuntimeError("`say` is only available on macOS.")
    cmd = ["say"]
    if voice_id:
        cmd += ["-v", voice_id]
    if speed and speed != 1.0:
        cmd += ["-r", str(int(180 * speed))]  # ~180 wpm baseline
    cmd += [text]
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    return Playback(proc=proc, pgid=os.getpgid(proc.pid))


def pick_and_speak(
    text: str,
    *,
    api_key: Optional[str],
    voice_id: str,
    model_id: str,
    speed: float,
    say_voice: Optional[str] = None,
) -> Playback:
    """ElevenLabs if api_key set, else `say`. Logs the decision to stderr."""
    if api_key:
        return speak_elevenlabs(
            text,
            api_key=api_key,
            voice_id=voice_id,
            model_id=model_id,
            speed=speed,
        )
    print("[tts] no ELEVENLABS_API_KEY → falling back to macOS `say`", file=sys.stderr)
    return speak_say(text, voice_id=say_voice, speed=speed)

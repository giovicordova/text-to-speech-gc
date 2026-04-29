import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))


@pytest.fixture
def tmp_state(tmp_path, monkeypatch):
    """Redirect ~/.claude/tts/* to a temp dir for the test."""
    import tts_core

    monkeypatch.setattr(tts_core, "STATE_DIR", tmp_path)
    monkeypatch.setattr(tts_core, "MUTE_FILE", tmp_path / "muted")
    monkeypatch.setattr(tts_core, "PID_FILE", tmp_path / "playback.pid")
    monkeypatch.setattr(tts_core, "ENV_FILE", tmp_path / "tts.env")
    monkeypatch.setattr(tts_core, "LOG_FILE", tmp_path / "speak.log")
    return tmp_path


def test_mute_toggle(tmp_state):
    import tts_core

    assert tts_core.is_muted() is False
    (tmp_state / "muted").touch()
    assert tts_core.is_muted() is True
    (tmp_state / "muted").unlink()
    assert tts_core.is_muted() is False


def test_kill_no_playback_is_noop(tmp_state):
    import tts_core

    assert tts_core.kill_active_playback() is False


def test_kill_stale_pid_file_is_cleaned(tmp_state):
    import tts_core

    pid_file = tmp_state / "playback.pid"
    pid_file.write_text("999999999")  # process certainly doesn't exist
    tts_core.kill_active_playback()
    assert not pid_file.exists()


def test_kill_stops_real_process(tmp_state):
    import tts_core

    proc = subprocess.Popen(
        ["sleep", "30"],
        start_new_session=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    pgid = os.getpgid(proc.pid)
    (tmp_state / "playback.pid").write_text(str(pgid))

    assert tts_core.kill_active_playback() is True

    deadline = time.time() + 1.0
    while time.time() < deadline:
        if proc.poll() is not None:
            break
        time.sleep(0.01)
    assert proc.poll() is not None, "subprocess should be dead after kill_active_playback"
    assert not (tmp_state / "playback.pid").exists()


def test_load_config_reads_env_file(tmp_state, monkeypatch):
    import tts_core

    (tmp_state / "tts.env").write_text(
        "VOICE_ID=customVoice\n"
        "MAX_CHARS=300\n"
        "# comment\n"
        '\n'
        'SPEED="1.2"\n'
    )
    # ensure no stray env var pollutes
    monkeypatch.delenv("VOICE_ID", raising=False)
    monkeypatch.delenv("MAX_CHARS", raising=False)
    monkeypatch.delenv("SPEED", raising=False)
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)

    cfg = tts_core.load_config()
    assert cfg["VOICE_ID"] == "customVoice"
    assert cfg["MAX_CHARS"] == "300"
    assert cfg["SPEED"] == "1.2"


def test_load_config_env_var_wins_over_file(tmp_state, monkeypatch):
    import tts_core

    (tmp_state / "tts.env").write_text("VOICE_ID=fromFile\n")
    monkeypatch.setenv("VOICE_ID", "fromEnv")
    cfg = tts_core.load_config()
    assert cfg["VOICE_ID"] == "fromEnv"


def test_speak_skipped_when_muted(tmp_state, monkeypatch):
    import tts_core

    (tmp_state / "muted").touch()

    called = {"n": 0}

    def fake_pick_and_speak(*a, **kw):
        called["n"] += 1
        raise AssertionError("should not be called when muted")

    monkeypatch.setattr(tts_core, "pick_and_speak", fake_pick_and_speak)
    assert tts_core.speak("Hello world.") == 0
    assert called["n"] == 0


def test_speak_skipped_when_text_strips_to_empty(tmp_state, monkeypatch):
    import tts_core

    called = {"n": 0}

    def fake_pick_and_speak(*a, **kw):
        called["n"] += 1
        return None

    monkeypatch.setattr(tts_core, "pick_and_speak", fake_pick_and_speak)
    # Pure code block → empty after stripping
    assert tts_core.speak("```python\nprint('x')\n```") == 0
    assert called["n"] == 0

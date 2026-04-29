#!/usr/bin/env python3
"""
UserPromptSubmit hook: kill any in-flight playback fast (< 100ms target).

Reads ~/.claude/tts/playback.pid, killpg's the process group, deletes the file.
Exits 0 silently in all paths so Claude is never blocked.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))

from tts_core import kill_active_playback  # noqa: E402


def main() -> int:
    try:
        # We don't need the stdin payload, but draining it keeps the pipe clean.
        if not sys.stdin.isatty():
            sys.stdin.read()
    except Exception:
        pass
    try:
        kill_active_playback()
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Stop / Notification hook entrypoint.

Reads JSON payload from stdin, picks the right text field, and dispatches
to tts_core.speak(). Always exits 0 — speech failures must never block Claude.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))

from tts_core import _log, speak  # noqa: E402


def extract_text(event: str, payload: dict) -> str:
    """Pick the spoken text out of the payload, by event type."""
    if not isinstance(payload, dict):
        return ""

    if event == "stop":
        # Primary: 'last_assistant_message'. Fallbacks for SDK churn.
        for key in ("last_assistant_message", "assistant_message", "message", "text"):
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value
        return ""

    if event == "notification":
        for key in ("message", "title", "text"):
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value
        return ""

    return ""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", choices=["stop", "notification"], required=True)
    args = parser.parse_args(argv)

    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    try:
        payload = json.loads(raw) if raw else {}
    except json.JSONDecodeError as e:
        _log(f"speak.py: bad JSON ({e}); raw={raw[:200]!r}")
        return 0

    text = extract_text(args.event, payload)
    if not text:
        return 0

    try:
        speak(text)
    except Exception as e:
        _log(f"speak.py: speak() raised {e!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

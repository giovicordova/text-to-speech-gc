#!/usr/bin/env bash
# Toggle TTS mute state. Called by /tts on|off|status.
# Usage: toggle.sh [on|off|status|toggle]
set -euo pipefail

STATE_DIR="${HOME}/.claude/tts"
MUTE_FILE="${STATE_DIR}/muted"
HERE="$(cd "$(dirname "$0")" && pwd)"

mkdir -p "${STATE_DIR}"

action="${1:-toggle}"

is_muted() { [[ -f "${MUTE_FILE}" ]]; }

print_state() {
  if is_muted; then
    echo "tts: OFF (muted)"
  else
    echo "tts: ON"
  fi
}

case "${action}" in
  on)
    rm -f "${MUTE_FILE}"
    print_state
    ;;
  off)
    touch "${MUTE_FILE}"
    # Cut any in-flight audio so the mute is immediate.
    python3 "${HERE}/../hooks/interrupt.py" </dev/null >/dev/null 2>&1 || true
    print_state
    ;;
  status)
    print_state
    ;;
  toggle|"")
    if is_muted; then
      rm -f "${MUTE_FILE}"
    else
      touch "${MUTE_FILE}"
      python3 "${HERE}/../hooks/interrupt.py" </dev/null >/dev/null 2>&1 || true
    fi
    print_state
    ;;
  *)
    echo "usage: $(basename "$0") [on|off|status|toggle]" >&2
    exit 2
    ;;
esac

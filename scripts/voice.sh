#!/usr/bin/env bash
# Swap the active ElevenLabs voice ID in ~/.claude/tts/tts.env.
# Usage: voice.sh <voice-id>
set -euo pipefail

ENV_FILE="${HOME}/.claude/tts/tts.env"

if [[ $# -lt 1 || -z "$1" ]]; then
  current="(unset)"
  if [[ -f "${ENV_FILE}" ]]; then
    line="$(grep -E '^VOICE_ID=' "${ENV_FILE}" || true)"
    [[ -n "${line}" ]] && current="${line#VOICE_ID=}"
  fi
  echo "current voice: ${current}"
  echo "usage: $(basename "$0") <voice-id>" >&2
  exit 2
fi

mkdir -p "$(dirname "${ENV_FILE}")"
touch "${ENV_FILE}"

new_id="$1"
if grep -qE '^VOICE_ID=' "${ENV_FILE}"; then
  # macOS sed -i needs a backup suffix; use empty.
  sed -i '' -E "s|^VOICE_ID=.*|VOICE_ID=${new_id}|" "${ENV_FILE}"
else
  echo "VOICE_ID=${new_id}" >> "${ENV_FILE}"
fi

echo "voice set: ${new_id}"

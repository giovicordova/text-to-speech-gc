#!/usr/bin/env bash
# Bootstrap ~/.claude/tts/tts.env and check tooling.
# Idempotent — safe to run repeatedly.
set -euo pipefail

STATE_DIR="${HOME}/.claude/tts"
ENV_FILE="${STATE_DIR}/tts.env"

mkdir -p "${STATE_DIR}"

if [[ ! -f "${ENV_FILE}" ]]; then
  cat > "${ENV_FILE}" <<'EOF'
# text-to-speech-gc config. Edit these values, no quotes needed.
# Get a key at https://elevenlabs.io/app/settings/api-keys
ELEVENLABS_API_KEY=

# Voice ID. Default = Sarah (premade, accessible on free tier).
# Browse more at https://elevenlabs.io/app/voice-library — note: library voices
# require a paid plan; account "premade" voices work on free.
VOICE_ID=EXAVITQu4vr4xnSDxMaL

# Model: eleven_flash_v2_5 (fast, cheap), eleven_turbo_v2_5 (better quality, slower).
MODEL_ID=eleven_flash_v2_5

# 0.7 – 1.2. 1.0 is natural pace.
SPEED=1.0

# Soft cap per turn. Long replies are truncated at the last sentence.
MAX_CHARS=600

# Fallback macOS voice when no API key is set.
SAY_VOICE=Samantha
EOF
  echo "✓ wrote ${ENV_FILE}"
else
  echo "• ${ENV_FILE} already exists, leaving alone"
fi

echo
echo "Checking dependencies:"

if command -v python3 >/dev/null; then
  echo "  ✓ python3 ($(python3 --version 2>&1))"
else
  echo "  ✗ python3 — install Python 3.10+"
fi

if python3 -c "import elevenlabs" 2>/dev/null; then
  echo "  ✓ elevenlabs SDK"
else
  echo "  ✗ elevenlabs SDK — run: pip3 install --user elevenlabs"
fi

if command -v mpv >/dev/null; then
  echo "  ✓ mpv"
else
  case "$(uname -s)" in
    Darwin) install_hint="brew install mpv" ;;
    Linux)  install_hint="sudo apt install mpv  (or your distro equivalent)" ;;
    *)      install_hint="install mpv from https://mpv.io" ;;
  esac
  echo "  ✗ mpv — run: ${install_hint}"
fi

if command -v say >/dev/null; then
  echo "  ✓ say (macOS fallback voice)"
fi

echo
echo "Edit ${ENV_FILE} to set ELEVENLABS_API_KEY."
echo "Toggle anytime with /tts on, /tts off, /tts status."

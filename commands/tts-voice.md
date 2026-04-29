---
description: Set or show the ElevenLabs voice ID used for spoken replies
argument-hint: "<voice-id>"
allowed-tools: ["Bash"]
---

Update the active voice in `~/.claude/tts/tts.env`. Find voice IDs at https://elevenlabs.io/app/voice-library — copy the ID, not the display name.

Use the Bash tool exactly once:

```
bash "${CLAUDE_PLUGIN_ROOT}/scripts/voice.sh" $ARGUMENTS
```

Then echo the script's stdout back to the user verbatim.

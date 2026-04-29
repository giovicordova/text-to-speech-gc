---
description: Toggle Claude's spoken responses on or off
argument-hint: "[on|off|status]"
allowed-tools: ["Bash"]
---

Run the TTS toggle script and report the new state to the user.

Action: $ARGUMENTS (defaults to `toggle` if empty).

Use the Bash tool exactly once:

```
bash "${CLAUDE_PLUGIN_ROOT}/scripts/toggle.sh" $ARGUMENTS
```

Then echo the script's stdout back to the user verbatim — no extra prose, no preamble.

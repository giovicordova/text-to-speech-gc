# text-to-speech-gc

Give Claude Code a voice. Input stays on Wispr Flow; this project handles output only — Claude's responses get spoken back via ElevenLabs (or a similar high-quality TTS), turning the CLI into a real two-way conversation.

## Why

- Wispr Flow already nails dictation. Reading long terminal output breaks flow.
- Hearing responses keeps eyes free for code, design files, anything else on screen.
- Reusable across every project, not bolted to one repo.
- Public release doubles as a portfolio piece.

## Scope

**In:**
- Speak Claude Code's final response after each turn (Stop hook).
- Speak permission prompts and notifications so they aren't silent (Notification hook).
- One-line install into any project or globally.
- ElevenLabs as primary voice. Pluggable so a free local fallback (Kokoro / edge-tts) can be swapped in without touching the hook.
- Voice, model, and speed configurable per user.
- Interrupt cleanly when the user submits a new prompt mid-speech.

**Out (for now):**
- Speech-to-text (Wispr Flow owns it).
- Real-time streaming voice agents (overkill for this).
- Multi-language auto-switching.

## Shape

Two delivery formats, same core:

1. **Plugin** — drop-in for Claude Code's plugin system. `/install` style, no manual JSON editing. Primary distribution.
2. **Skill** — `tts:setup` that wires the hook into the user's `~/.claude/settings.json` for people who don't use plugins.

Both wrap one small local script that:
- reads JSON from stdin (the hook payload),
- extracts the assistant text,
- strips code blocks and noisy markdown so it sounds natural,
- streams to ElevenLabs, plays audio,
- aborts cleanly on a new user prompt.

## Decisions captured

- **Provider default:** ElevenLabs. Voice quality is the whole point.
- **Fallback provider:** local TTS (Kokoro or macOS `say`) if no API key set, so the install never breaks silently.
- **Config surface:** one `.env` style file at `~/.claude/tts.env` — API key, voice ID, model, speed, max chars per turn.
- **Cross-platform:** macOS first (the user's setup). Linux next. Windows last.
- **Delivery format:** Plugin first (cleaner one-command install, better portfolio piece). Skill version follows once the plugin is solid — both wrap the same hook script.
- **What to speak:** smart-trimmed full reply — strip code blocks and noisy markdown, soft-cap at a configurable length (~600 chars). Natural-sounding without droning.
- **Interrupt behaviour:** soft cap + hard interrupt. Audio is killed the moment a new prompt is submitted; replies past the cap are truncated.
- **Hooks shipped on day one:** Stop hook (speak final response) AND Notification hook (speak permission prompts). Same script, both essential for eyes-off use.
- **Mute mechanism:** slash command toggle (`/tts on` / `/tts off`) — flips a flag the hook reads. No file-touching or env-var gymnastics.
- **Manual speak command:** none. Hook-driven only; keep scope tight.
- **Default voice:** ship one curated ElevenLabs voice as default. User overrides in `~/.claude/tts.env`. No setup-time prompt.
- **Repo visibility:** private until v1.0, then flip public with MIT license. Polish behind closed doors; launch with README + demo together.
- **Repo public when:** install works clean on a fresh machine in under 5 minutes, three different voices tested, README has a 30-second demo.

## Success looks like

- Install in any project: one command.
- First spoken reply within 1 second of Claude finishing.
- Easy to mute per-session via `/tts off`.
- Public repo (at v1.0) with clear README, demo video, MIT license.

## Status

2026-04-29 — brief drafted, all open questions resolved via Q&A. Next: prototype the hook script and scaffold the plugin.

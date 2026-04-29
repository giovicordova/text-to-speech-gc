# text-to-speech-gc

Give Claude Code a voice. Wispr Flow handles dictation in; this handles speech out — every reply spoken aloud through ElevenLabs, every permission prompt called out instead of buried, every new prompt cuts the audio so you can interrupt naturally.

> **Status: v0.1 (private).** Goes public under MIT once install runs clean on a fresh machine in <5 min, three voices tested, demo recorded.

## Install

```bash
# 1. Clone or download this repo somewhere stable
git clone <repo-url> ~/code/text-to-speech-gc

# 2. Install it as a Claude Code plugin
# (in Claude Code) /plugin install ~/code/text-to-speech-gc

# 3. Bootstrap config + check tooling
bash ~/code/text-to-speech-gc/scripts/install.sh

# 4. Drop your ElevenLabs key into the env file
$EDITOR ~/.claude/tts/tts.env
```

That's it. Restart Claude Code and the next reply talks back.

### Dependencies

- **Python 3.10+** with the `elevenlabs` SDK: `pip3 install --user elevenlabs`
- **mpv** for audio playback (cleanly killable mid-stream):
  - macOS: `brew install mpv`
  - Linux: `sudo apt install mpv`
- **macOS `say`** is used automatically as a no-key fallback so the install never breaks silently.

## Use

| Command | What it does |
| --- | --- |
| (just talk to Claude) | Final reply is spoken on every turn |
| `/tts off` | Mute. Cuts any in-flight audio immediately |
| `/tts on` | Unmute |
| `/tts status` | Show current state |
| `/tts-voice <id>` | Swap voice — find IDs at https://elevenlabs.io/app/voice-library |

Submit a new prompt while it's still talking — audio cuts within ~200ms and Claude starts working on what you just said.

## Configure

Edit `~/.claude/tts/tts.env`:

```ini
ELEVENLABS_API_KEY=sk_...
VOICE_ID=21m00Tcm4TlvDq8ikWAM   # Rachel by default
MODEL_ID=eleven_flash_v2_5       # cheap + fast; eleven_turbo_v2_5 sounds better
SPEED=1.0                        # 0.7 – 1.2
MAX_CHARS=600                    # soft cap; long replies truncate at last sentence
SAY_VOICE=Samantha               # used when ELEVENLABS_API_KEY is empty
```

## How it works

Three Claude Code hooks, one shared script:

- **Stop hook** → strips markdown, soft-caps at `MAX_CHARS`, streams ElevenLabs audio into `mpv`. Async, so Claude doesn't wait on it.
- **Notification hook** (`permission_prompt|idle_prompt`) → speaks the prompt text so silent prompts don't slip past.
- **UserPromptSubmit hook** → reads the in-flight playback PID, `killpg`s it. Runs in <100ms.

State lives in `~/.claude/tts/`:
- `tts.env` — config
- `muted` — flag file (present = muted)
- `playback.pid` — process group of the active player
- `speak.log` — diagnostic log (only on errors)

## Costs

ElevenLabs Flash v2.5 is roughly $0.06 per 1,000 characters. With `MAX_CHARS=600` that's about 4¢ per spoken reply. Heavy daily use lands around $1–2/day; light use is closer to lunch money.

The `MAX_CHARS` cap is your main lever. Drop it if you want shorter speech and lower bills.

## Troubleshooting

**Nothing speaks.**
1. `bash scripts/install.sh` — confirms Python, SDK, mpv, and the env file all exist.
2. `/tts status` — make sure it's not muted.
3. `cat ~/.claude/tts/speak.log` — errors land here.

**Speech keeps playing after I submit a new prompt.**
The UserPromptSubmit hook needs Claude Code v??? or newer. Check `~/.claude/tts/playback.pid` exists during speech; if it's missing, the Stop hook isn't writing it (look in `speak.log`).

**Voice sounds off.**
Try the `eleven_turbo_v2_5` model in `tts.env` — slower latency, better quality.

## License

MIT (once public).

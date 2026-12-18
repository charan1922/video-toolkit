---
name: mimo-tts
description: Make a narrator voice-over (English or other) with the paid MiMo TTS models, one wav per line so each line can be placed on its shot. Use whenever a film needs someone to speak. Never download a local TTS model.
---

# MiMo narration (paid API, no downloads)

Use the paid MiMo account first. The repo-root `.env` (see `.env.example`) holds `MIMO_API_KEY` and `MIMO_API_URL` (never print the key).

Models (GET `<base>/v1/models`): `mimo-v2.5-tts`, `mimo-v2.5-tts-voicedesign`, `mimo-v2.5-tts-voiceclone`.

```
python -I tools/mimo_tts.py <lines.json> <outdir> [--model mimo-v2.5-tts-voicedesign] [--voice "<description>"]
```
`lines.json` is `[{"id":"gate","text":"..."}]`. It writes `<outdir>/<id>.wav` (24 kHz mono) and `durations.json`.

Request format (verified): `POST <base>/v1/chat/completions`, header `api-key`, body
`{"model", "messages":[{"role":"user","content":<voice/style description>},{"role":"assistant","content":<text to speak>}], "audio":{"format":"wav"}}`;
the audio is base64 in `choices[0].message.audio.data`.

## Lessons (from the first use)
- The voicedesign model pads its output: 2-3 s of silence at the end and long pauses mid-line. The tool's `tighten()` trims the ends and caps every pause at 0.32 s. Use `--raw` to skip it. Voicedesign came out tighter than the plain model for the same text.
- Check the words with `mimo-asr` (`asr_options.language = "en"`, one clip at a time); `tools/mimo_asr.py` phrase-splitting fails on short 24 kHz clips, so send them whole. It may hear "I" as "1": that is the ASR, not the voice.
- You cannot listen. Verify by measurement: durations, ASR text, and cross-correlating each line against the delivered mix to prove it starts at the intended second. Say plainly that tone and accent are unheard.
- Place each line by film second, duck the score about 40% under it, and make captions start with the narrator's word.
- Do not call a capability unsupported before testing it.

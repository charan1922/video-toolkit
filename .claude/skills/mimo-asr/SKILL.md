---
name: mimo-asr
description: Transcribe speech (Telugu, Hindi, English, any voice-over) with the paid MiMo ASR model and get phrase-level timings, so visuals can be synced to the words. Use whenever a video must follow a narration or song you cannot read. Never download a local speech model.
---

# MiMo ASR (verified working in this project)

**Rule: use this, not a local model.** The user already pays for MiMo. Do not build a Whisper image or download model files.
(On 2026-12-13 a 3 GB Whisper download was started without asking; the user objected and it was deleted.)

## Run it

```bash
python -I tools/mimo_asr.py <audio> <out.json> [--lang auto|en|zh]
```

- Reads `MIMO_API_KEY` / `MIMO_API_URL` from the repo-root `.env` (see `.env.example`). Never print the key. The "token plan" host works for ASR with model `mimo-v2.5-asr`.
- Endpoint used: `<MIMO_API_URL minus /anthropic>/v1/chat/completions`, header `api-key`, body
  `{"model":"mimo-v2.5-asr","messages":[{"role":"user","content":[{"type":"input_audio","input_audio":{"data":"data:audio/mpeg;base64,..."}}]}],"asr_options":{"language":"auto"}}`.
- Input: mp3 or wav only, base64 under 10 MB. No timestamps are returned, so the tool cuts the audio into phrases (loudness windows from ffmpeg) and sends one phrase per request. Start/end times come from the audio; the text from MiMo.
- Output is often romanised Telugu ("kevalam nuta yabe gramlu" = "just 150 grams") and one phrase may come back as garbage (language auto once returned Chinese). Read it for meaning, check numbers against the video description, and keep the audio-derived timings.
- The chat model `mimo-v2.6-pro` (Anthropic-style `/v1/messages`) also accepts audio as `{"type":"audio","source":{"type":"base64","media_type":"audio/mpeg","data":...}}`. It can translate, but gives no reliable timestamps.

## Lessons (do not repeat)

1. Test a capability before saying it is unavailable. "MiMo cannot take audio" was a guess and it was wrong.
2. Ask before any large download or tool install (model weights, images, packages over a few hundred MB).
3. When the user names a paid service, use it first.
4. Windows: print non-ASCII with an explicit utf-8 file write, then Read the file (cp1252 consoles crash on Telugu).
5. Git Bash rewrites `/dl`-style container paths; run podman volume mounts from PowerShell.

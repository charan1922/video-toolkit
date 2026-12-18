"""Transcribe one audio file with word timestamps -> JSON.

Usage (inside the container): transcribe.py <audio> <out.json> [model] [language]
Models are cached in /models (mount a folder there).
"""
import json
import sys

from faster_whisper import WhisperModel

audio, out = sys.argv[1], sys.argv[2]
model_name = sys.argv[3] if len(sys.argv) > 3 else "large-v3"
lang = sys.argv[4] if len(sys.argv) > 4 else None
model = WhisperModel(model_name, device="cpu", compute_type="int8", download_root="/models")
segments, info = model.transcribe(audio, language=lang, word_timestamps=True, vad_filter=False, beam_size=5)
result = {"language": info.language, "duration": info.duration, "segments": []}
for s in segments:
    result["segments"].append({
        "start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
        "words": [{"w": w.word, "s": round(w.start, 2), "e": round(w.end, 2)} for w in (s.words or [])],
    })
    print(f"[{s.start:6.2f} - {s.end:6.2f}] {s.text.strip()}", flush=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)

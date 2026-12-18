"""Beat/tempo/energy analysis for every audio file in a folder.

Usage (inside beats container): python analyze.py /music
Writes <name>.beats.json next to each track: tempo, beat times, onset-strength
per second (energy curve), and the loudest 30s window (good Reel excerpt).
"""
import json
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np

AUDIO_EXT = {".webm", ".opus", ".m4a", ".mp3", ".wav", ".flac", ".ogg"}


def load_audio(path: Path, sr: int) -> np.ndarray:
    """Decode any container (webm/opus etc.) via ffmpeg to mono float32 PCM."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.float32)


def analyze(path: Path) -> dict:
    sr = 22050
    y = load_audio(path, sr)
    duration = len(y) / sr
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    beats = librosa.frames_to_time(beat_frames, sr=sr)
    rms = librosa.feature.rms(y=y)[0]
    rms_t = librosa.times_like(rms, sr=sr)
    per_sec = [float(rms[(rms_t >= s) & (rms_t < s + 1)].mean()) for s in range(int(duration))]
    win = 30
    best = max(range(max(1, len(per_sec) - win + 1)), key=lambda s: sum(per_sec[s:s + win])) if per_sec else 0
    return {
        "file": path.name,
        "duration": round(duration, 2),
        "tempo_bpm": round(float(np.atleast_1d(tempo)[0]), 1),
        "beats": [round(float(b), 3) for b in beats],
        "energy_per_sec": [round(e, 4) for e in per_sec],
        "loudest_30s_start": best,
    }


def main() -> None:
    folder = Path(sys.argv[1])
    for f in sorted(folder.iterdir()):
        if f.suffix.lower() not in AUDIO_EXT:
            continue
        r = analyze(f)
        f.with_suffix(".beats.json").write_text(json.dumps(r, indent=1))
        print(f"{r['file']}: {r['duration']}s, {r['tempo_bpm']} BPM, {len(r['beats'])} beats, loudest 30s @ {r['loudest_30s_start']}s")


if __name__ == "__main__":
    main()

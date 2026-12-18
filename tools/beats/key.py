"""Estimate the musical key of an audio file (Krumhansl profiles on mean chroma).

Usage (inside beats): python key.py /music/file.webm [start_sec] [dur_sec]
"""
import sys
from pathlib import Path

import librosa
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from analyze import load_audio  # noqa: E402

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])

sr = 22050
y = load_audio(Path(sys.argv[1]), sr)
start = float(sys.argv[2]) if len(sys.argv) > 2 else 0
dur = float(sys.argv[3]) if len(sys.argv) > 3 else len(y) / sr
y = y[int(start * sr): int((start + dur) * sr)]
chroma = librosa.feature.chroma_cqt(y=y, sr=sr).mean(axis=1)
scores = []
for i in range(12):
    scores.append((np.corrcoef(np.roll(MAJ, i), chroma)[0, 1], f"{NAMES[i]} major"))
    scores.append((np.corrcoef(np.roll(MIN, i), chroma)[0, 1], f"{NAMES[i]} minor"))
scores.sort(reverse=True)
print("key:", ", ".join(f"{n} ({s:.2f})" for s, n in scores[:3]))
print("chroma:", " ".join(f"{NAMES[i]}={chroma[i]:.2f}" for i in range(12)))

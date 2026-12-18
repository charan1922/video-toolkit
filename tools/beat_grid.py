"""Beat grid for one song without librosa: onset envelope -> tempo (autocorrelation) -> phase fit.

Usage: python tools/beat_grid.py <song.wav> <out.json> [start_s end_s]
Writes bpm, beat period, first beat (phase) and a per-second loudness curve. The grid is fitted
inside [start_s, end_s] (the part of the song the reel uses), which is where it must be exact.
"""
import json, subprocess, sys
import numpy as np
from scipy.signal import stft

src, out = sys.argv[1], sys.argv[2]
a, b = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0.0, None)
sr = 22050
y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32)
hop = 256
f, t, Z = stft(y, sr, nperseg=1024, noverlap=1024 - hop)
S = np.log1p(30 * np.abs(Z))
flux = np.maximum(0, np.diff(S, axis=1)).sum(0)
fps = sr / hop
env = flux - np.convolve(flux, np.ones(int(fps)) / int(fps), "same")
env = np.maximum(env, 0)
i0, i1 = int(a * fps), int((b or len(y) / sr) * fps)
seg = env[i0:i1] - env[i0:i1].mean()

# tempo: autocorrelation peak between 70 and 180 BPM
ac = np.correlate(seg, seg, "full")[len(seg) - 1:]
lags = np.arange(len(ac)) / fps
ok = (lags > 60 / 180) & (lags < 60 / 70)
cands = []
for lag_i in np.where(ok)[0]:
    if ac[lag_i] >= ac[lag_i - 1] and ac[lag_i] >= ac[lag_i + 1]:
        cands.append((ac[lag_i], lag_i))
cands.sort(reverse=True)
lag_i = cands[0][1]
# parabolic refine
y0, y1, y2 = ac[lag_i - 1], ac[lag_i], ac[lag_i + 1]
lag = (lag_i + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)) / fps
# refine period with a comb over the whole window
best = None
for p in np.linspace(lag * 0.995, lag * 1.005, 81):
    for ph in np.linspace(0, p, 64, endpoint=False):
        idx = ((a + ph + np.arange(0, (i1 - i0) / fps - ph, p)) * fps).astype(int)
        idx = idx[idx < len(env)]
        sc = env[idx].mean()
        if best is None or sc > best[0]:
            best = (sc, p, ph)
_, period, phase = best
first = a + phase
first -= np.floor(first / period) * period  # earliest beat in song time
bpm = 60 / period

# per-second RMS loudness (dB) for the whole song
win = sr
rms = [20 * np.log10(np.sqrt(np.mean(y[i:i + win] ** 2)) + 1e-9) for i in range(0, len(y) - win, win)]
json.dump({"bpm": round(bpm, 3), "period": period, "first_beat": first, "fit_window": [a, b],
           "rms_db_per_sec": [round(float(r), 1) for r in rms]}, open(out, "w"), indent=1)
print(f"BPM {bpm:.2f}  period {period:.4f}s  first beat {first:.3f}s")
print("beats near window start:", [round(first + k * period, 2) for k in range(int((a - first) / period), int((a - first) / period) + 8)])

"""Synthesize trailer sound effects (no samples): boom, braam, whoosh, riser.

Usage: python make_sfx.py <out_dir>
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
rng = np.random.default_rng(7)


def env(n: int, attack: float, decay: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.minimum(1, t / attack) * np.exp(-t / decay)


def lp(x: np.ndarray, hz: float) -> np.ndarray:
    return sosfilt(butter(4, hz, "low", fs=SR, output="sos"), x)


def bp(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)


def save(path: Path, x: np.ndarray) -> None:
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    st = np.stack([x, x], axis=1)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))


def boom(seconds=3.5):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    f = 30 + 60 * np.exp(-t * 6)  # pitch drop 90 -> 30 Hz
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.004, 1.1)
    hit = lp(rng.standard_normal(n), 900) * env(n, 0.001, 0.09) * 0.7
    tail = lp(rng.standard_normal(n), 180) * env(n, 0.02, 0.9) * 0.35
    return sub + hit + tail


def braam(seconds=4.0):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for hz, a in [(43.65, 1.0), (65.4, 0.7), (87.3, 0.5), (130.8, 0.25)]:
        for d in (-0.6, 0.0, 0.7):  # detuned saws
            ph = (hz + d) * t
            x += a * (2 * (ph - np.floor(ph + 0.5)))
    x = lp(x, 700) * env(n, 0.03, 1.6)
    return x + boom(seconds) * 0.6


def whoosh(seconds=1.6):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    # sweep a band upward then fade: build in chunks
    chunks = 40
    for i in range(chunks):
        a, b = i * n // chunks, (i + 1) * n // chunks
        c = 300 + 4200 * (i / chunks) ** 1.5
        out[a:b] = bp(noise, c * 0.6, min(c * 1.6, 18000))[a:b]
    shape = np.sin(np.pi * np.clip(t / seconds, 0, 1)) ** 2
    return out * shape


def riser(seconds=3.0):
    n = int(SR * seconds)
    t = np.arange(n) / SR
    f = 200 * (2 ** (t / seconds * 3))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    noise = bp(rng.standard_normal(n), 2000, 9000) * 0.5
    return (tone + noise) * (t / seconds) ** 2


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, x in [("boom", boom()), ("braam", braam()), ("whoosh", whoosh()), ("riser", riser())]:
        save(out / f"{name}.wav", x)
        print(name, round(len(x) / SR, 2), "s")


if __name__ == "__main__":
    main()

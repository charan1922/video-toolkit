"""Make the small placeholder media the template reel plays out of the box (video/public/demo/).

Usage: python tools/make_demo_media.py
Needs Pillow, numpy and ffmpeg. Nothing here is a real photo or song: gradients with a label, a test pattern,
and a synthesised 120 BPM loop. Replace the paths in video/src/template/spec.ts with your own media
(see tools/prep_media.sh) when you make a real reel.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "video" / "public" / "demo"
OUT.mkdir(parents=True, exist_ok=True)

try:
    FONT = ImageFont.truetype("arial.ttf", 120)
except OSError:
    FONT = ImageFont.load_default()


def card(name: str, size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int], label: str) -> None:
    w, h = size
    ramp = np.linspace(0, 1, h)[:, None, None]
    img = (np.array(top)[None, None, :] * (1 - ramp) + np.array(bottom)[None, None, :] * ramp).astype(np.uint8)
    img = np.repeat(img, w, axis=1)
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    d.rectangle([w * 0.08, h * 0.08, w * 0.92, h * 0.92], outline=(255, 255, 255), width=6)
    d.text((w / 2, h / 2), label, fill=(255, 255, 255), font=FONT, anchor="mm")
    im.save(OUT / f"{name}.jpg", quality=88)


card("photo1", (1440, 1080), (120, 40, 70), (20, 20, 50), "PHOTO 1")
card("photo2", (1080, 1440), (30, 90, 100), (10, 30, 50), "PHOTO 2")
card("photo3", (1440, 1080), (150, 110, 40), (60, 20, 30), "PHOTO 3")
card("photo4", (1080, 1440), (60, 60, 120), (15, 15, 30), "PHOTO 4")

# a 6 s landscape test clip with a running counter (no audio)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30:duration=6",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "12", "-bf", "0", "-movflags", "+faststart", str(OUT / "clip.mp4")], check=True)

# 24 s of 120 BPM: soft kick on every beat, a plucked A-minor arpeggio, a quiet pad
SR, BPM, SECS = 44100, 120, 24
n = SR * SECS
t = np.arange(n) / SR
beat = 60 / BPM
y = np.zeros(n)
for k in range(int(SECS / beat)):
    s = int(k * beat * SR)
    m = min(int(0.25 * SR), n - s)
    tt = np.arange(m) / SR
    y[s:s + m] += 0.7 * np.sin(2 * np.pi * (45 + 90 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 9)
    f = [220.0, 261.63, 329.63, 261.63][k % 4] * 2
    m2 = min(int(0.4 * SR), n - s)
    t2 = np.arange(m2) / SR
    y[s:s + m2] += 0.22 * np.sin(2 * np.pi * f * t2) * np.exp(-t2 * 5)
y += 0.05 * (np.sin(2 * np.pi * 110 * t) + np.sin(2 * np.pi * 164.8 * t))
y = np.tanh(y * 1.2) * 0.8
fade = np.minimum(1, np.minimum(t / 0.5, (SECS - t) / 1.5))
pcm = (y * fade * 32767).astype("<i2")
with wave.open(str(OUT / "music.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("wrote", sorted(p.name for p in OUT.iterdir()))

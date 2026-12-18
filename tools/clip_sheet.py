"""Contact sheet of video clips: one row per clip, N frames evenly spread, labelled with
the clip name, duration and timestamps.

Usage: python clip_sheet.py <clips_dir> <out.jpg> [frames_per_clip=5] [name_filter ...]
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

src, out = Path(sys.argv[1]), Path(sys.argv[2])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 5
only = set(sys.argv[4:])
clips = [c for c in sorted(src.glob("*.mp4")) if not only or c.stem in only]
TW, TH = 216, 384
sheet = Image.new("RGB", (n * TW + 120, len(clips) * (TH + 4)), "black")
d = ImageDraw.Draw(sheet)
with tempfile.TemporaryDirectory() as t:
    for r, c in enumerate(clips):
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(c)],
                                   capture_output=True, text=True).stdout.strip())
        d.text((4, r * (TH + 4) + 6), f"{c.stem[-4:]}\n{dur:.1f}s", fill="yellow")
        for k in range(n):
            ts = dur * (k + 0.5) / n
            f = Path(t) / f"{c.stem}_{k}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ts:.2f}", "-i", str(c), "-frames:v", "1", "-vf", f"scale={TW}:{TH}", str(f)])
            if f.exists():
                sheet.paste(Image.open(f), (120 + k * TW, r * (TH + 4)))
                d.text((124 + k * TW, r * (TH + 4) + 4), f"{ts:.1f}s", fill="yellow")
sheet.save(out, quality=85)
print(len(clips), "clips ->", out, sheet.size)

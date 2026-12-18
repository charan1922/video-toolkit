"""Labelled contact sheet of every image in the given folders.

Usage: python folder_sheet.py <out.jpg> <folder> [folder...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

out = Path(sys.argv[1])
files = [f for d in sys.argv[2:] for f in sorted(Path(d).iterdir()) if f.suffix.lower() in {".jpg", ".jpeg", ".png"}]
cw, ch, cols = 420, 330, 5
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * cw, rows * (ch + 26)), "black")
draw = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    im.thumbnail((cw - 8, ch - 8))
    x, y = (i % cols) * cw, (i // cols) * (ch + 26)
    sheet.paste(im, (x + (cw - im.width) // 2, y + 26 + (ch - im.height) // 2))
    draw.text((x + 4, y + 6), f"{i + 1:02d} {f.parent.name}/{f.name[:8]}  {im.width}x{im.height}", fill="yellow")
sheet.save(out, quality=85)
print(len(files), "images ->", out)

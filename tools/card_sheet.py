"""Labelled contact sheets of the prepared card images (for counting people).

Usage: python card_sheet.py <cards_dir> <out_prefix> [per_sheet]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TILE, COLS = 520, 4
files = sorted(Path(sys.argv[1]).glob("*.jpg"))
per = int(sys.argv[3]) if len(sys.argv) > 3 else 8
font = ImageFont.truetype("arial.ttf", 26)
for n in range(0, len(files), per):
    chunk = files[n:n + per]
    rows = (len(chunk) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * TILE, rows * (TILE + 34)), "black")
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(chunk):
        im = Image.open(f).convert("RGB")
        im.thumbnail((TILE, TILE))
        x, y = (i % COLS) * TILE, (i // COLS) * (TILE + 34)
        sheet.paste(im, (x + (TILE - im.width) // 2, y + (TILE - im.height) // 2))
        d.text((x + 6, y + TILE + 2), f.stem, fill="yellow", font=font)
    sheet.save(f"{sys.argv[2]}_{n // per + 1}.jpg", quality=88)
print(len(files))

"""Build one labelled contact sheet per photo folder + an index of sizes.

Usage: python contact_sheet.py <photos_dir> <out_dir>
Each tile is labelled "<folder>/<n>" so photos can be referred to by short id;
ids are written to <out_dir>/index.json (id -> path, width, height).
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

TILE = 360
COLS = 4
EXT = {".jpg", ".jpeg", ".png", ".webp"}


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    font = ImageFont.truetype("arial.ttf", 22)
    index = {}
    for folder in sorted(p for p in src.iterdir() if p.is_dir()):
        files = sorted(f for f in folder.iterdir() if f.suffix.lower() in EXT)
        if not files:
            continue
        rows = (len(files) + COLS - 1) // COLS
        sheet = Image.new("RGB", (COLS * TILE, rows * (TILE + 30)), "black")
        draw = ImageDraw.Draw(sheet)
        for i, f in enumerate(files):
            pid = f"{folder.name}/{i + 1}"
            im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            index[pid] = {"path": str(f), "w": im.width, "h": im.height}
            im.thumbnail((TILE, TILE))
            x, y = (i % COLS) * TILE, (i // COLS) * (TILE + 30)
            sheet.paste(im, (x + (TILE - im.width) // 2, y + (TILE - im.height) // 2))
            draw.text((x + 6, y + TILE + 2), f"{pid}  {index[pid]['w']}x{index[pid]['h']}", fill="yellow", font=font)
        sheet.save(out / f"{folder.name}.jpg", quality=85)
    (out / "index.json").write_text(json.dumps(index, indent=1))
    print(f"{len(index)} photos indexed")


if __name__ == "__main__":
    main()

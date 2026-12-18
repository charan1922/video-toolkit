import sys
from pathlib import Path
from PIL import Image, ImageOps
import pillow_heif
pillow_heif.register_heif_opener()
src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for f in sorted(src.glob("*.HEIC")):
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    im.save(out / f"{f.stem}.jpg", quality=95, subsampling=0)
    print(f.stem, im.size)

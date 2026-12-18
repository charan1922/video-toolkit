#!/usr/bin/env bash
# Prepare your own footage and photos for the reel template.
#
#   bash tools/prep_media.sh <source_dir> [out_dir=video/public/media] [jobs=2]
#
# <source_dir> may contain videos (mov mp4 m4v mkv) and photos (jpg jpeg png), at any depth.
#   clips  -> <out>/clips/<name>.mp4   upright, 1080 px on the short side, 30 fps, H.264, short GOP (fast seeking)
#   photos -> <out>/photos/<name>.jpg  long side at most 2160 px
#   audio  -> <out>/audio16/<name>.wav 16 kHz mono, for tools/mimo_listen.py and tools/mimo_asr.py
# Existing outputs are skipped, so the script can be re-run. HEIC photos: run tools/heic_to_jpg.py first.
# Keep <jobs> low (2) on a laptop: parallel encodes of 4K phone video will overload it.
set -euo pipefail
SRC="${1:?usage: prep_media.sh <source_dir> [out_dir] [jobs]}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${2:-$ROOT/video/public/media}"
JOBS="${3:-2}"
mkdir -p "$OUT/clips" "$OUT/photos" "$OUT/audio16"

one_clip() {
  f="$1"; stem=$(basename "${f%.*}")
  out="$OUT/clips/$stem.mp4"
  [ -s "$out" ] || ffmpeg -nostdin -v error -y -i "$f" \
      -vf "scale='if(gt(iw,ih),-2,1080)':'if(gt(iw,ih),1080,-2)':flags=lanczos,fps=30,format=yuv420p" \
      -c:v libx264 -preset medium -crf 17 -g 12 -bf 0 -movflags +faststart \
      -c:a aac -b:a 192k -ar 48000 "$out"
  [ -s "$OUT/audio16/$stem.wav" ] || ffmpeg -nostdin -v error -y -i "$f" -vn -ac 1 -ar 16000 "$OUT/audio16/$stem.wav" || true
  echo "clip  $stem"
}
export -f one_clip; export OUT

find "$SRC" -type f \( -iname '*.mov' -o -iname '*.mp4' -o -iname '*.m4v' -o -iname '*.mkv' \) -print0 \
  | xargs -0 -P "$JOBS" -I{} bash -c 'one_clip "$@"' _ {}

find "$SRC" -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \) -print0 | while IFS= read -r -d '' f; do
  stem=$(basename "${f%.*}"); out="$OUT/photos/$stem.jpg"
  [ -s "$out" ] || ffmpeg -nostdin -v error -y -i "$f" \
    -vf "scale='if(gt(iw,ih),min(2160,iw),-2)':'if(gt(iw,ih),-2,min(2160,ih))':flags=lanczos" -q:v 2 "$out"
  echo "photo $stem"
done
echo "photos: $(ls "$OUT/photos" | wc -l)   clips: $(ls "$OUT/clips" | wc -l)"

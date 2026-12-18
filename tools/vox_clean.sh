#!/usr/bin/env bash
# Clean and level-match short pieces of speech or singing taken from your clips, so they can be laid
# over the music (the template ducks the music under them).
#
#   bash tools/vox_clean.sh <segments.txt> [out_dir=video/public/media/vox]
#
# segments.txt: one segment per line, "name  clip-path-relative-to-video/public  start_s  length_s". Lines starting # are ignored.
#   toast   media/clips/clip01.mp4   12.5   6
# Each output starts 0.3 s early and runs 0.5 s late (room for fades), then: high-pass 90 Hz, gentle denoise,
# loudness-normalised to -13 LUFS with a -1.5 dBTP ceiling.  Output: <out_dir>/<name>.wav (48 kHz stereo).
set -euo pipefail
LIST="${1:?usage: vox_clean.sh <segments.txt> [out_dir]}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PUB="$ROOT/video/public"
OUT="${2:-$PUB/media/vox}"
mkdir -p "$OUT"
while read -r name src from dur; do
  case "${name:-}" in ''|'#'*) continue ;; esac
  ss=$(python -c "print(max(0, $from - 0.3))")
  t=$(python -c "print($dur + 0.8)")
  ffmpeg -nostdin -v error -y -ss "$ss" -t "$t" -i "$PUB/$src" -vn -ac 2 -ar 48000 \
    -af "highpass=f=90,afftdn=nr=10:nf=-40,loudnorm=I=-13:TP=-1.5:LRA=9" -ar 48000 "$OUT/$name.wav"
  echo "ok $name"
done < "$LIST"

#!/usr/bin/env bash
# Labelled contact sheet: one row of evenly spaced frames per clip.   sheet.sh <out.jpg> <frames-per-clip> <clip.mp4>...
set -euo pipefail
out="$1"; n="$2"; shift 2; tmp="$(mktemp -d)"; i=0
for f in "$@"; do
  i=$((i+1)); t=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$f"); row="$tmp/$(printf %03d $i).png"
  sel=$(python3 -c "t=$t;n=$n;print('+'.join(f'eq(n\\\\,{round((t-1)*(k+.5)/n)})' for k in range(n)))")
  ffmpeg -y -v error -i "$f" -vf "select='$sel',scale=-2:270,tile=${n}x1:padding=6:color=white" -fps_mode passthrough -frames:v 1 "$row"
  convert "$row" -gravity northwest -background '#111a33' -fill white -pointsize 22 -splice 0x32 -annotate +8+4 "$(basename "$f" .mp4)   $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" | cut -c1-4)s" "$row"
done
convert "$tmp"/*.png -background white -append -quality 88 "$out"; rm -r "$tmp"

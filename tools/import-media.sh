#!/usr/bin/env bash
# Copy a photo or video into a production's assets/ with ALL metadata removed (EXIF, GPS, camera, dates).
# Photos: rotation baked in (auto-orient), long edge capped at 3840 px (CPU-friendly renders).
# Videos: container + stream metadata dropped, display rotation kept, no re-encode.
# Originals are never modified. Refuses to overwrite. Logs the copy in the production's LOG.md.
#
#   tools/import-media.sh <source-file> <production-dir> [dest-name]
set -euo pipefail
src="${1:?source file}"; prod="${2:?production dir}"; name="${3:-$(basename "$src")}"
[[ -f "$src" ]] || { echo "not found: $src" >&2; exit 1; }
[[ -f "$prod/LOG.md" ]] || { echo "not a studio production (no LOG.md): $prod" >&2; exit 1; }
mkdir -p "$prod/assets/media"; out="$prod/assets/media/$name"
[[ -e "$out" ]] && { echo "refusing to overwrite $out" >&2; exit 1; }
case "${src,,}" in
  *.jpg|*.jpeg|*.png|*.webp|*.heic)
    convert "$src[0]" -auto-orient -resize '3840x3840>' -strip -quality 92 "$out"
    left=$(identify -format '%[EXIF:*]' "$out" 2>/dev/null | wc -c) ;;
  *.mp4|*.mov|*.m4v|*.webm)
    ffmpeg -v error -i "$src" -map 0 -c copy -map_metadata -1 -map_metadata:s -1 -map_chapters -1 \
      -metadata location= -metadata location-eng= -fflags +bitexact "$out"
    left=$(ffprobe -v error -show_entries format_tags:stream_tags -of compact "$out" | grep -c -i -E 'location|gps|creation_time|make|model' || true) ;;
  *) echo "unsupported type: $src" >&2; exit 2 ;;
esac
[[ "$left" == "0" ]] || { echo "metadata still present in $out — removing copy" >&2; rm -f "$out"; exit 1; }
echo "- $(date '+%F %H:%M') · imported \`$src\` → \`assets/media/$name\` (metadata stripped, verified)" >> "$prod/LOG.md"
echo "$out"

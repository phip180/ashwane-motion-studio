#!/usr/bin/env bash
# Studio render wrapper for HyperFrames productions (CPU-only machine). Run from a production folder.
#
#   tools/render.sh check                    # lint + runtime + layout gate (must pass before rendering)
#   tools/render.sh stills [t1 t2 ...]       # PNG snapshots at given seconds (default: 1 per scene)
#   tools/render.sh preview [start] [end]    # draft quality, 15 fps, 2 workers -> renders/preview_<time>.mp4
#   tools/render.sh final <name> <version> [fps]   # delivery quality, 30 fps default (60 = platform maximum), limiter + -14 LUFS / -1 dBTP -> renders/<name>_v<version>.mp4
#   tools/render.sh blur <start> <end> <out.mp4>  # section at 60 fps with true motion blur: rendered at 240 fps, every 4 frames averaged (4x slower). Waits while the CPU is at 80 °C or more.
#   tools/render.sh reel                 # whole energy reel: sections with motion blur, join, loudness, quality gate. Resumable: run it again after any stop. Settings: plan/reel.json
#   tools/render.sh draft <start> <end> <name>  # fast 30 fps look at one part -> renders/wip/<name>.mp4 + contact sheet + movement figures
#   tools/render.sh qa <file> [--like preview]  # quality gate only (tools/film-check.py)
#   tools/render.sh deliver <file>       # copy a checked film to the delivery folder ($MOTION_FINISH_DIR)
#   tools/render.sh loudness <file>          # measure integrated loudness, LRA and true peak
#   tools/render.sh master <in.mp4> <out.mp4> # re-master audio only (picture copied), -14 LUFS, ≤ -1.5 dBTP
#
# Telemetry is off for every call (studio policy Q5). Never pass --gpu or --browser-gpu on this machine.
set -euo pipefail
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_UPDATE_CHECK=1
[[ -f index.html ]] || { echo "run from a HyperFrames production folder (index.html missing)" >&2; exit 2; }
mode="${1:-}"; shift || true; TOOLS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p renders
# Every finished video is also copied (never moved, never overwritten) to the delivery folder.
FINISH_DIR="${MOTION_FINISH_DIR:-$HOME/Videos/motion-studio-finals}"
deliver() { local src="$1" dst; dst="$FINISH_DIR/$(date +%F) $(basename "$PWD") - $(basename "$src")"
            mkdir -p "$FINISH_DIR"; if [[ -e "$dst" ]]; then echo "delivery exists, not overwritten: $dst"; else cp -p "$src" "$dst" && echo "delivered: $dst"; fi; }

case "$mode" in
  check)   hyperframes check --json ;;
  stills)  if [[ $# -gt 0 ]]; then hyperframes snapshot --at "$(IFS=,; echo "$*")"; else hyperframes snapshot; fi ;;
  preview) args=(-q draft -f 15 -w 2 -o "renders/preview_$(date +%H%M%S).mp4")
           [[ -n "${1:-}" ]] && args+=(--start "$1"); [[ -n "${2:-}" ]] && args+=(--end "$2")
           time hyperframes render "${args[@]}" ;;
  final)   name="${1:?name}"; ver="${2:?version}"; fps="${3:-30}"; out="renders/${name}_v${ver}.mp4"; raw="renders/.${name}_v${ver}.raw.mp4"
           [[ -e "$out" ]] && { echo "refusing to overwrite $out; bump the version" >&2; exit 1; }
           time hyperframes render -q delivery -f "$fps" -w "${HF_WORKERS:-auto}" --chroma-subsampling 420 --strict -o "$raw"   # HF_WORKERS=3 keeps a laptop cool; auto workers can overheat it
           if ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 "$raw" | grep -q audio; then
             # Two-pass EBU R128 loudness normalisation (standards/sound.md): -14 LUFS, true peak <= -1 dBTP. Video copied untouched.
             lim="alimiter=limit=0.5:attack=1:release=60:level=0"   # peak control first, so loudnorm can reach -14 LUFS without exceeding -1 dBTP
             m=$(ffmpeg -nostats -i "$raw" -vn -af "$lim,loudnorm=I=-14:TP=-2:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
             j() { echo "$m" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
             ffmpeg -v error -i "$raw" -map 0:v -map 0:a -c:v copy -c:a aac -b:a 192k -ar 48000 \
               -af "$lim,loudnorm=I=-14:TP=-2:LRA=11:measured_I=$(j input_i):measured_TP=$(j input_tp):measured_LRA=$(j input_lra):measured_thresh=$(j input_thresh):offset=$(j target_offset):linear=true" \
               -movflags +faststart "$out" && rm -f "$raw"
             ffmpeg -nostats -i "$out" -vn -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E 'I:|Peak:' | sed 's/^ */loudness /'
             ffmpeg -nostats -i "$out" -vn -af ebur128=peak=true -f null - 2>&1 | grep -A16 Summary | grep -A1 'True peak' | tail -1 | sed 's/^ */true-peak /'
           else
             mv "$raw" "$out"
           fi
           ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate:format=duration,size -of compact "$out"
           pf=$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 "$out"); [[ "$pf" == yuv420p ]] || echo "WARNING: $out is $pf, not yuv420p; phones/WhatsApp may reject it" >&2
           deliver "$out" ;;
  master)  in="${1:?input mp4}"; out="${2:?output mp4}"   # re-master audio only (picture copied): limiter + 2-pass loudnorm -14 LUFS / TP -2 (≈ -1.5 dBTP after AAC)
           [[ -e "$out" ]] && { echo "refusing to overwrite $out" >&2; exit 1; }
           lim="alimiter=limit=0.5:attack=1:release=60:level=0"
           m=$(ffmpeg -nostats -i "$in" -vn -af "$lim,loudnorm=I=-14:TP=-2:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
           j() { echo "$m" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
           ffmpeg -v error -i "$in" -map 0:v -map 0:a -c:v copy -c:a aac -b:a 192k -ar 48000 \
             -af "$lim,loudnorm=I=-14:TP=-2:LRA=11:measured_I=$(j input_i):measured_TP=$(j input_tp):measured_LRA=$(j input_lra):measured_thresh=$(j input_thresh):offset=$(j target_offset):linear=true" \
             -movflags +faststart "$out"
           ffmpeg -nostats -i "$out" -vn -af ebur128=peak=true -f null - 2>&1 | grep -A16 Summary | grep -E 'I:|Peak:' | sed 's/^ */master /'
           deliver "$out" ;;
  blur)    a="${1:?start}"; b="${2:?end}"; out="${3:?out.mp4}"; raw="${out%.mp4}.raw240.mp4"; mkdir -p "$(dirname "$out")"
           [[ -e "$out" ]] && { echo "refusing to overwrite $out" >&2; exit 1; }
           temp() { local m=0 v f; for f in /sys/class/thermal/thermal_zone*/temp; do v=$(cat "$f" 2>/dev/null || echo 0); (( v > m )) && m=$v; done; echo $((m / 1000)); }
           while (( $(temp) >= 80 )); do echo "cooling: $(temp) °C"; sleep 10; done
           B="${HF_BLUR:-4}"; time hyperframes render -q delivery --crf 8 -f $((60 * B)) -w "${HF_WORKERS:-3}" --video-frame-format png --start "$a" --end "$b" -o "$raw" 2>&1 | tee "$raw.log"
           if grep -qE "timelines not registered|timeline wait cut short|PAGEERROR" "$raw.log"; then echo "a scene did not start: this section may show a frozen scene, raw file kept at $raw" >&2; exit 1; fi; rm -f "$raw.log"
           ffmpeg -v error -y -i "$raw" -map 0:v -map 0:a? -vf "scale=in_color_matrix=bt709,format=gbrp,$( ((B > 1)) && echo "tmix=frames=$B,select=eq(mod(n\,$B)\,$((B - 1)))," )setpts=N/(60*TB),scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -r 60 -c:v libx264 -preset slow -crf 14 \
             -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart "$out" && rm -f "$raw"
           ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames,r_frame_rate:format=duration -of compact "$out"; echo "CPU $(temp) °C" ;;
  reel)    if command -v kde-inhibit >/dev/null && [[ -n "${DISPLAY:-}" ]]; then exec kde-inhibit --power --screenSaver python3 "$TOOLS/render-reel.py"; else exec python3 "$TOOLS/render-reel.py"; fi ;;
  draft)   a="${1:?start}"; b="${2:?end}"; n="${3:?name}"; mkdir -p renders/wip; hyperframes render -q draft -f 30 -w "${HF_WORKERS:-3}" --start "$a" --end "$b" -o "renders/wip/$n.mp4" 2>&1 | grep -iE "rendered in|error|fail" | grep -v "0 error" || true
           ffmpeg -y -v error -i "renders/wip/$n.mp4" -vf "fps=8,scale=480:-2,tile=5x$(python3 -c "import math,sys;print(math.ceil((float(sys.argv[2])-float(sys.argv[1]))*8/5))" "$a" "$b"):padding=4" -frames:v 1 -q:v 3 "renders/wip/$n.jpg"; echo "sheet: renders/wip/$n.jpg (8 pictures a second)"
           python3 -I "$TOOLS/motion-audit.py" "renders/wip/$n.mp4" || true ;;
  qa)      exec python3 -I "$TOOLS/film-check.py" "$@" ;;
  deliver) f="${1:?file}"; r="${f%.mp4}.check/report.json"; grep -q '"passed": true' "$r" 2>/dev/null || { echo "not delivered: run 'tools/render.sh qa $f' first, and it must pass" >&2; exit 1; }
           [[ "$f" -nt "$r" ]] && { echo "not delivered: the film is newer than its check" >&2; exit 1; }; deliver "$f" ;;
  loudness) f="${1:?file}"; ffmpeg -nostats -i "$f" -vn -af ebur128=peak=true -f null - 2>&1 | grep -A14 Summary | grep -E 'I:|LRA:|Peak:' ;;
  *) sed -n '2,16p' "$0"; exit 2 ;;
esac

#!/usr/bin/env bash
# Synthesise the reel kit's 8 sound effects with ffmpeg (no samples, so free to use and share).
#   tools/make-sfx.sh [out_dir]      default: components/reel/sfx
# Starter sounds: swap in your own licensed WAVs with the same names for a richer mix (plan/sync.py names them).
set -euo pipefail
out="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/components/reel/sfx}"; mkdir -p "$out"
N='(random(0)*2-1)'   # white noise
make() {  # name, seconds, expression, filter
  ffmpeg -v error -y -f lavfi -i "aevalsrc='$3':s=48000:d=$2" -af "$4,afade=t=out:st=$(awk "BEGIN{print $2*0.8}"):d=$(awk "BEGIN{print $2*0.2}"),alimiter=limit=0.8" -ac 2 -c:a pcm_s16le "$out/$1.wav"
}
make click  0.04 "$N*exp(-t*220)"                                              "highpass=f=1800"
make tick   0.05 "sin(2*PI*3200*t)*exp(-t*120)"                                "anull"
make pop    0.14 "sin(2*PI*(260*t+12*(1-exp(-t*50))))*exp(-t*30)"              "anull"
make slam   0.45 "sin(2*PI*(52*t+3*(1-exp(-t*20))))*exp(-t*9)+0.6*$N*exp(-t*35)" "lowpass=f=2400"
make drop   0.90 "sin(2*PI*(45*t+9*(1-exp(-t*5))))*exp(-t*3.5)"                "lowpass=f=900"
make swish  0.28 "$N*pow(sin(PI*t/0.28),2)"                                    "bandpass=f=3000:t=h:w=2500"
make swoosh 0.55 "$N*pow(sin(PI*t/0.55),3)"                                    "bandpass=f=1200:t=h:w=1400,lowpass=f=5000"
make whip   0.20 "$N*exp(-pow((t-0.06)*30,2))"                                 "highpass=f=1500"
ls "$out"/*.wav | wc -l | xargs echo "sound effects written:"

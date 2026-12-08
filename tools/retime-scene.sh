#!/usr/bin/env bash
# Scale a studio HyperFrames scene's timing to a new length (all GSAP positions/durations and inner clip times),
# so entrances AND exits land inside its slot. Run from a production folder; edits that production's copy only.
#
#   tools/retime-scene.sh <scene-id> <new-seconds> [--hold]
#     --hold   drop exit tweens (.to(...) lines) so the scene ends on its final frame (end cards)
set -euo pipefail
id="${1:?scene id}"; new="${2:?new duration in seconds}"; hold="${3:-}"
f="compositions/$id.html"; [[ -f "$f" ]] || { echo "not found: $f" >&2; exit 1; }
python3 -I - "$f" "$new" "$hold" <<'PY'
import re, sys
path, new, hold = sys.argv[1], float(sys.argv[2]), sys.argv[3] == "--hold"
t = open(path, encoding="utf-8").read()
# current length = the longest inner clip window
ends = [float(s) + float(d) for s, d in re.findall(r'data-start="([0-9.]+)" data-duration="([0-9.]+)"', t)]
old = max(ends) if ends else None
if not old: sys.exit("no timed clips found in scene")
k = new / old
fmt = lambda v: f"{float(v) * k:.3f}".rstrip("0").rstrip(".")
t = re.sub(r'data-start="([0-9.]+)" data-duration="([0-9.]+)"',
           lambda m: f'data-start="{fmt(m.group(1))}" data-duration="{fmt(m.group(2))}"', t)
script_start = t.index("<script>"); head, js = t[:script_start], t[script_start:]
js = re.sub(r'duration: ([0-9.]+)', lambda m: f"duration: {fmt(m.group(1))}", js)
js = re.sub(r'\}, ([0-9.]+)\)', lambda m: f"}}, {fmt(m.group(1))})", js)
if hold:
    lines = js.split("\n")
    js = "\n".join(l for l in lines if not l.strip().startswith(".to("))
    js = re.sub(r"\n(\s*)\.to\([^\n]*;", ";", js)
    # make sure the chain still ends with a semicolon
    js = re.sub(r"(\))\n(\s*window\.__timelines)", r"\1;\n\2", js)
    js = js.replace(");;", ");")
t = head + js
open(path, "w", encoding="utf-8").write(t)
print(f"{path}: {old:g}s -> {new:g}s (x{k:.3f}){' , exits removed' if hold else ''}")
PY

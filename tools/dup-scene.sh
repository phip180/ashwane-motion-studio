#!/usr/bin/env bash
# Duplicate a HyperFrames scene so it can be mounted again in the same film.
# Renames the composition id, the timeline key and every element id (HyperFrames requires ids unique
# across the assembled page). Run from a production folder. Never overwrites.
#
#   tools/dup-scene.sh <scene-id> <new-scene-id>        e.g.  tools/dup-scene.sh showcase showcase2
set -euo pipefail
src="${1:?scene id}"; dst="${2:?new scene id}"
[[ "$dst" =~ ^[a-z][a-z0-9-]*$ ]] || { echo "new id must be lowercase kebab-case" >&2; exit 2; }
in="compositions/$src.html"; out="compositions/$dst.html"
[[ -f "$in" ]] || { echo "not found: $in" >&2; exit 1; }
[[ -e "$out" ]] && { echo "refusing to overwrite $out" >&2; exit 1; }
python3 -I - "$in" "$out" "$src" "$dst" <<'PY'
import re, sys
src_path, out_path, old, new = sys.argv[1:]
t = open(src_path, encoding="utf-8").read()
ids = set(re.findall(r'(?<=\s)id="([^"]+)"', t)) - {"root"}
for i in sorted(ids, key=len, reverse=True):
    n = f"{new}-{i}"
    t = re.sub(rf'(?<![\w-]){re.escape(i)}(?![\w-])', n, t)   # id attrs, #selectors, getElementById
t = t.replace(f'data-composition-id="{old}"', f'data-composition-id="{new}"')
t = t.replace(f'window.__timelines["{old}"]', f'window.__timelines["{new}"]')
open(out_path, "x", encoding="utf-8").write(t)
print(f"{out_path}: composition '{new}', {len(ids)} element ids prefixed with '{new}-'")
PY

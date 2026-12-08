#!/usr/bin/env python3
"""Narration for a doodle explainer: voice every line, join them, and fit the scenes to the voice. Run in the production folder.

  python3 -I tools/narrate.py [--voice af_heart] [--speed 1.0] [--redo]

Reads plan/vo-script.txt, one line per scene: `<id>|<text>` (the id is the scene file compositions/<id>.html).
Voices each line with `hyperframes tts` (Kokoro, local, free; the first run downloads the voice model, so ask first) into assets/media/vo/<id>.wav.
Lines already voiced are kept unless --redo or their text changed. Then writes assets/media/narration.wav, plan/vo-timing.json,
and the scene windows in index.html (each scene starts 0.35 s before its line) and in each scene file. Run it again after any script change."""
import argparse, hashlib, json, os, pathlib, re, subprocess, sys

LEAD, GAP, TAIL, PRE = 0.6, 0.7, 1.2, 0.35   # silence before the first line, between lines, after the last; scene starts PRE before its line
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--voice", default="af_heart"); ap.add_argument("--speed", default="1.0"); ap.add_argument("--redo", action="store_true")
o = ap.parse_args()
P = pathlib.Path.cwd(); script = P / "plan/vo-script.txt"; index = P / "index.html"
if not script.exists() or not index.exists(): sys.exit("run from a doodle production folder (index.html and plan/vo-script.txt)")
lines = []
for n, raw in enumerate(script.read_text().splitlines(), 1):
    if not raw.strip() or raw.startswith("#"): continue
    if "|" not in raw: sys.exit(f"plan/vo-script.txt line {n}: expected <id>|<text>")
    i, t = (x.strip() for x in raw.split("|", 1))
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", i): sys.exit(f"line {n}: id {i!r} must be lowercase letters, digits, dashes")
    if not (P / f"compositions/{i}.html").exists(): sys.exit(f"line {n}: no compositions/{i}.html for this line")
    lines.append((i, t))
if not lines: sys.exit("plan/vo-script.txt has no lines")

vo = P / "assets/media/vo"; vo.mkdir(parents=True, exist_ok=True)
env = os.environ | {"HYPERFRAMES_NO_TELEMETRY": "1"}
def length(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)
for i, t in lines:
    wav, tag = vo / f"{i}.wav", vo / f"{i}.txt"
    key = f"{o.voice}|{o.speed}|{t}"
    if wav.exists() and not o.redo and tag.exists() and tag.read_text() == key: continue
    print(f"voicing {i} …", flush=True)
    r = subprocess.run(["hyperframes", "tts", t, "-o", str(wav), "-v", o.voice, "-s", o.speed], env=env, capture_output=True, text=True)
    if r.returncode or not wav.exists(): sys.exit(f"tts failed for {i}:\n{r.stderr[-800:]}")
    tag.write_text(key)

# join with silences; 48 kHz mono
beats, t, parts = [], LEAD, []
for i, _ in lines:
    d = length(vo / f"{i}.wav"); beats.append({"id": i, "start": round(t, 3), "dur": round(d, 3)}); t += d + GAP
total = round(t - GAP + TAIL, 2)
inputs, chain = [], []
for k, (i, _) in enumerate(lines):
    inputs += ["-i", str(vo / f"{i}.wav")]
    pad = LEAD if k == 0 else GAP
    chain.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=mono,adelay={int(pad * 1000)}[a{k}]")
f = ";".join(chain) + ";" + "".join(f"[a{k}]" for k in range(len(lines))) + f"concat=n={len(lines)}:v=0:a=1,apad=whole_dur={total}[out]"
out = P / "assets/media/narration.wav"
r = subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", f, "-map", "[out]", "-t", str(total), str(out)], capture_output=True, text=True)
if r.returncode: sys.exit("ffmpeg join failed:\n" + r.stderr[-800:])
(P / "plan/vo-timing.json").write_text(json.dumps({"total": total, "beats": beats}, indent=1))

# scene windows: from PRE before its line to PRE before the next line (last one runs to the end)
html = index.read_text()
starts = [0.0] + [max(0.0, b["start"] - PRE) for b in beats[1:]]
for k, b in enumerate(beats):
    a, e = starts[k], (starts[k + 1] if k + 1 < len(beats) else total); dur = round(e - a, 3)
    pat = re.compile(rf'(<div id="{b["id"]}"[^>]*?data-start=")[\d.]+("[^>]*?data-duration=")[\d.]+')
    if not pat.search(html): sys.exit(f'index.html: no scene <div id="{b["id"]}" … data-start … data-duration>')
    html = pat.sub(rf"\g<1>{round(a, 3)}\g<2>{dur}", html)
    sc = P / f"compositions/{b['id']}.html"; s = sc.read_text()
    s2 = re.sub(r'(class="clip" data-start="0" data-duration=")[\d.]+', rf"\g<1>{dur}", s, count=1)
    if s2 == s and f'data-duration="{dur}"' not in s: sys.exit(f"{sc.name}: no inner clip with data-start=\"0\" data-duration")
    sc.write_text(s2)
html = re.sub(r'(<div id="root"[^>]*?data-duration=")[\d.]+', rf"\g<1>{total}", html, count=1)
html = re.sub(r'\s*<audio id="narration"[^>]*>\s*</audio>', "", html)
tag = f'\n      <audio id="narration" class="clip" src="assets/media/narration.wav" data-start="0" data-duration="{total}" data-track-index="2" data-volume="1"></audio>'
html = re.sub(r'(\n    </div>\n    <script>)', tag + r"\1", html, count=1)
index.write_text(html)
print(f"narration {total} s · {len(beats)} lines · scenes fitted · plan/vo-timing.json written")
for k, b in enumerate(beats): print(f"  {b['id']}: line {b['start']}–{round(b['start'] + b['dur'], 2)} s · scene from {round(starts[k], 2)} s")

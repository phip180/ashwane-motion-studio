#!/usr/bin/env python3
"""One quality gate for a finished film. Reads plan/reel.json when it is run in a production folder.

  python3 -I tools/film-check.py <film.mp4> [--like <approved preview.mp4>] [--quick]

Checks: format and every frame's timing · no decode errors · loudness and peak · how alive it is (tools/motion-audit.py) · the joins between rendered sections
· same picture as the approved preview (--like) · words that must not appear: plan/reel.json "forbid", real e-mails, phone numbers, localhost, tokens (--quick leaves this out) · metadata.
Writes <film>.check/sheet.jpg and <film>.check/report.json. Exit 0 = passed, 1 = something failed. It cannot hear and cannot judge taste: look at the sheet, and let a person listen."""
import argparse, concurrent.futures as cf, json, os, pathlib, re, subprocess, sys, tempfile
import numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("film"); ap.add_argument("--like", default=""); ap.add_argument("--quick", action="store_true"); o = ap.parse_args()
film = pathlib.Path(o.film); here = pathlib.Path(__file__).resolve().parent; cfg = json.loads(pathlib.Path("plan/reel.json").read_text()) if pathlib.Path("plan/reel.json").exists() else {}
if not film.is_file(): sys.exit(f"not found: {film}")
out = film.with_suffix(".check"); out.mkdir(exist_ok=True); rows = []
def row(name, ok, text): rows.append({"check": name, "ok": bool(ok), "result": text}); print(("  ✓ " if ok else "  ✗ ") + f"{name}: {text}", flush=True)
run = lambda *a: subprocess.run([str(x) for x in a], capture_output=True, text=True)
probe = lambda f, *a: json.loads(run("ffprobe", "-v", "error", "-of", "json", *a, f).stdout or "{}")

info = probe(film, "-show_streams", "-show_format"); v = next((s for s in info.get("streams", []) if s["codec_type"] == "video"), None); a = next((s for s in info.get("streams", []) if s["codec_type"] == "audio"), None)
if not v: sys.exit("no picture in this file")
num, den = map(int, v["r_frame_rate"].split("/")); fps = num / den; n = int(v["nb_frames"]); W, H = v["width"], v["height"]
row("format", v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and a and a["codec_name"] == "aac", f"{v['codec_name']} {v['pix_fmt']} {W}x{H} {fps:g} fps, {'sound ' + a['codec_name'] if a else 'NO SOUND'}, {int(info['format']['size']) / 1e6:.0f} MB")
t = np.sort([float(p["pts_time"]) for p in probe(film, "-select_streams", "v", "-show_entries", "packet=pts_time")["packets"]]); step = np.diff(t); row("frame timing", len(t) == n and step.max() - step.min() < 0.002, f"{n} frames, step {step.min() * 1000:.2f} to {step.max() * 1000:.2f} ms")
want = None
if pathlib.Path("index.html").exists():
    m = re.search(r'<[^>]*id="root"[^>]*>', pathlib.Path("index.html").read_text()); want = float(re.search(r'data-duration="([\d.]+)"', m.group(0)).group(1)) if m else None
if want: row("length", abs(n / fps - want) < 0.1, f"{n / fps:.3f} s, film is {want:.3f} s")
e = run("ffmpeg", "-v", "error", "-i", film, "-f", "null", "-").stderr.strip(); row("decodes", not e, e[:200] or "no errors")
if a:
    s = run("ffmpeg", "-nostats", "-i", film, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr.split("Summary:")[-1]; lufs, peak = (float(re.search(p, s).group(1)) for p in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")); goal = cfg.get("loudness", -14)
    row("loudness", abs(lufs - goal) <= 1 and peak <= -1, f"{lufs} LUFS (goal {goal}), peak {peak} dBFS (at most -1)")

def gray(f, w=320, vf=""): h = round(w * H / W / 2) * 2; return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"{vf}scale={w}:{h}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, h, w).astype(np.int16)
g = gray(film, 160); d = np.abs(np.diff(g, axis=0)).mean((1, 2))
r = run(sys.executable, "-I", here / "motion-audit.py", film, *(["--hold", cfg["hold"]] if cfg.get("hold") else [])); row("movement", r.returncode == 0, " ".join(r.stdout.split())[:400])
joins = film.parent / "sections/sections.json"
if joins.exists():
    bad = []; cuts = [s["first"] for s in json.loads(joins.read_text())["sections"][1:]]
    for c in cuts:                                       # a visible join = a jump much bigger than the movement on both sides of it
        near = np.concatenate([d[max(0, c - 7):c - 1], d[c:c + 6]])
        if c - 1 < len(d) and d[c - 1] > 6 and d[c - 1] > 2.2 * near.max(): bad.append(round(c / fps, 2))
    row("joins", not bad, f"look at {bad} s" if bad else f"{len(cuts)} joins, none stands out")
if o.like:
    p = probe(o.like, "-select_streams", "v", "-show_streams")["streams"][0]; pf = eval(p["r_frame_rate"], {}); q = gray(o.like, 160); e = []
    for k in range(len(q)): i = int(round(k / pf * fps)); e.append(min(np.abs(g[j] - q[k]).mean() for j in range(max(0, i - 2), min(len(g), i + 3))) if i < len(g) else 255)
    e = np.array(e); worst = [round(float(k / pf), 2) for k in np.argsort(e)[-3:][::-1]]; row("same as the preview", np.median(e) < 5 and np.percentile(e, 95) < 25, f"typical difference {np.median(e):.1f}, worst tenth {np.percentile(e, 90):.1f} of 255 (blur makes fast moves differ), biggest at {worst} s")
tags = {k: x for s in info["streams"] + [info["format"]] for k, x in s.get("tags", {}).items() if k not in ("language", "handler_name", "vendor_id", "encoder", "major_brand", "minor_version", "compatible_brands", "creation_time")}; row("metadata", not tags, str(tags) if tags else "only encoder tags")

if not o.quick:
    words = [w for w in cfg.get("forbid", []) if w.strip()]; pat = [(re.escape(w).replace(r"\ ", r"\s*"), w) for w in words] + [(r"localhost|127\.0\.0\.1", "local address"), (r"\b(sk|pk|ghp|xox[bp])[-_][A-Za-z0-9]{12,}", "token"), (r"\+?\d{3}[ -]?7\d{2}[ -]?\d{3}[ -]?\d{3}", "phone number"), (r"[\w.+-]+@(?!\w*[\w.-]*\.(example|invalid|test)\b)[\w-]+\.(com|org|net|ug|io|co)\b", "real e-mail")]
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(film), "-vf", "fps=4", f"{tmp}/%04d.png"], check=True); files = sorted(pathlib.Path(tmp).glob("*.png")); env = os.environ | {"OMP_THREAD_LIMIT": "1"}
        with cf.ThreadPoolExecutor(4) as ex: texts = list(ex.map(lambda f: subprocess.run(["tesseract", str(f), "-", "--psm", "11"], capture_output=True, text=True, env=env).stdout, files))
    hits = [f"{name} at {i / 4:.2f} s" for i, x in enumerate(texts) for p, name in pat if re.search(p, x, re.I)]; count = sum(len(x.split()) for x in texts)
    row("forbidden text", not hits and count > 0, ("; ".join(hits[:8]) if hits else f"{len(files)} frames, {count} words read, nothing found") + ("" if words else '. NOTE: "forbid" in plan/reel.json is empty, so no names were looked for'))
every = max(1, round(n / 48)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(film), "-vf", f"select='not(mod(n-{every // 2}\\,{every}))',scale=400:-2,tile=6x{-(-(n // every + 1) // 6)}:padding=4", "-fps_mode", "vfr", "-frames:v", "1", "-q:v", "3", str(out / "sheet.jpg")])
ok = all(r["ok"] for r in rows); (out / "report.json").write_text(json.dumps({"film": str(film), "passed": ok, "checks": rows}, indent=1) + "\n")
print(f"{'PASSED' if ok else 'FAILED'} · look at {out / 'sheet.jpg'} · a person must listen to the sound"); sys.exit(0 if ok else 1)

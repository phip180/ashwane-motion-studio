#!/usr/bin/env python3
"""Frame audit for a rendered video (References principle 8: no empty frames, no half-built states).

Samples the video at --fps, flags FLAT frames (almost no luminance detail: an empty ground, a frame where
nothing has entered yet) outside the allowed transition windows, and writes a contact sheet. With --ref it
also writes a side-by-side sheet (our film | a reference contact sheet) for the "does it reach the bar" look.

  python3 -I tools/frame-audit.py <video.mp4> [--fps 4] [--allow 7.7-8.4,24.9-25.5] [--ref <sheet.jpg>] [--out <dir>]

Exit 0 = no flat frames outside the allowed windows, 1 = flagged frames (listed), 2 = usage error.
Needs ffmpeg + Pillow (both present on this machine). CPU only, a few seconds for a 30 s film.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image, ImageFilter, ImageStat

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--fps", type=float, default=4.0)
ap.add_argument("--flat", type=float, default=14.0, help="luminance std-dev below this = flat frame (0-255 scale)")
ap.add_argument("--edges", type=float, default=4.0, help="mean edge strength below this (with low std) = nothing on screen")
ap.add_argument("--allow", default="", help="comma list of start-end seconds where flat frames are intended (ground flips)")
ap.add_argument("--ref", default="", help="reference contact sheet to place beside ours")
ap.add_argument("--out", default="", help="output folder (default: <video dir>/audit-<video name>)")
a = ap.parse_args()

video = pathlib.Path(a.video).resolve()
if not video.is_file():
    sys.exit(f"not found: {video}")
out = pathlib.Path(a.out) if a.out else video.parent / f"audit-{video.stem}"
out.mkdir(parents=True, exist_ok=True)
allow = []
for w in filter(None, a.allow.split(",")):
    s, e = (float(x) for x in w.split("-"))
    allow.append((s, e))

with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={a.fps},scale=480:-2",
                    f"{tmp}/f%05d.png"], check=True)
    files = sorted(pathlib.Path(tmp).glob("f*.png"))
    rows, flagged = [], []
    for i, f in enumerate(files):
        t = round(i / a.fps, 3)
        im = Image.open(f).convert("RGB")
        lum = im.convert("L")
        std = ImageStat.Stat(lum).stddev[0]
        edges = ImageStat.Stat(lum.filter(ImageFilter.FIND_EDGES)).mean[0]
        is_flat = std < a.flat and edges < a.edges
        ok_window = any(s <= t <= e for s, e in allow)
        rows.append({"t": t, "std": round(std, 1), "edges": round(edges, 2), "flat": is_flat})
        if is_flat and not ok_window:
            flagged.append({"t": t, "std": round(std, 1), "edges": round(edges, 2)})
    # contact sheet: 6 columns, every frame, time-stamped by order
    thumbs = [Image.open(f).convert("RGB") for f in files]
    tw, th = thumbs[0].size
    cols = 6
    sheet = Image.new("RGB", (cols * tw, ((len(thumbs) + cols - 1) // cols) * th), (20, 20, 20))
    for i, im in enumerate(thumbs):
        if any(r["t"] == f["t"] for f in flagged for r in [rows[i]]):
            im = im.copy()
            im.paste((220, 40, 40), (0, 0, tw, 6))  # red bar on flagged frames
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    sheet.save(out / "contact-sheet.jpg", quality=82)

if a.ref:
    # same grammar as the reference sheets: 24 evenly spaced frames, 6 × 4
    pick = [thumbs[round(i * (len(thumbs) - 1) / 23)] for i in range(24)] if len(thumbs) >= 24 else thumbs
    grid = Image.new("RGB", (6 * tw, ((len(pick) + 5) // 6) * th), (20, 20, 20))
    for i, im in enumerate(pick):
        grid.paste(im, ((i % 6) * tw, (i // 6) * th))
    ref = Image.open(a.ref).convert("RGB")
    h = max(grid.height, ref.height)
    r1 = grid.resize((int(grid.width * h / grid.height), h))
    r2 = ref.resize((int(ref.width * h / ref.height), h))
    side = Image.new("RGB", (r1.width + r2.width + 24, h), (20, 20, 20))
    side.paste(r1, (0, 0))
    side.paste(r2, (r1.width + 24, 0))
    side.save(out / "compare-with-reference.jpg", quality=80)

(out / "audit.json").write_text(json.dumps({"video": str(video), "fps": a.fps, "flat_threshold": a.flat,
                                            "allow": allow, "flagged": flagged, "frames": rows}, indent=1))
print(f"{len(rows)} frames sampled at {a.fps} fps · {len(flagged)} flat frame(s) outside allowed windows")
for f in flagged:
    print(f"  FLAT at {f['t']:.2f}s (std {f['std']}, edges {f['edges']})")
print(f"sheet: {out / 'contact-sheet.jpg'}" + (f"\ncompare: {out / 'compare-with-reference.jpg'}" if a.ref else ""))
sys.exit(1 if flagged else 0)

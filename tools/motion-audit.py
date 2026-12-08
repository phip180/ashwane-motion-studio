#!/usr/bin/env python3
"""Motion audit: how alive is a video? Same measurements as the reference study of 2026-12-02.

  python3 -I tools/motion-audit.py <video> [--from S] [--to S] [--hold a-b,c-d] [--ref <video> [--ref-from S] [--ref-to S]]

Compares neighbouring frames at 30 fps on a 256-px-wide grey copy. --hold = seconds that are still on purpose (left out).
Targets for an energetic reel: at most 5 % still frames, no freeze over 0.3 s, at least 4 % of the picture moving in a typical frame.
Exit 0 = targets met, 1 = not met (freezes are listed), 2 = usage error. CPU only, a few seconds.
"""
import argparse, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--from", dest="a", type=float, default=0.0); ap.add_argument("--to", dest="b", type=float, default=0.0)
ap.add_argument("--hold", default=""); ap.add_argument("--ref", default=""); ap.add_argument("--ref-from", type=float, default=0.0); ap.add_argument("--ref-to", type=float, default=0.0)
o = ap.parse_args(); FPS, W = 30, 256

def load(f, a, b):
    h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")
    if len(h) < 2: sys.exit(f"cannot read {f}")
    H = round(W * int(h[1]) / int(h[0]) / 2) * 2
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-i", f] + (["-t", str(b - a)] if b else []) + ["-vf", f"fps={FPS},scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.int16)

def audit(name, v, start, holds):
    moving = (np.abs(np.diff(v, axis=0)) > 6).mean(axis=(1, 2)) * 100; t = start + (np.arange(len(moving)) + 1) / FPS
    use = np.ones(len(moving), bool)
    for a, b in holds: use &= ~((t >= a) & (t <= b))
    still = (moving < 0.15) & use; freezes = []; i = 0
    while i < len(still):
        if still[i]:
            j = i
            while j < len(still) and still[j]: j += 1
            freezes.append((t[i], (j - i) / FPS)); i = j
        else: i += 1
    longest = max([f for _, f in freezes], default=0.0); m = moving[use]
    big = int((m > 45).sum())
    print(f"{name}: {use.sum() / FPS:.1f} s | still frames {still.sum() / use.sum() * 100:.0f} % | longest freeze {longest:.2f} s | typical frame {np.median(m):.1f} % moving | busiest tenth {np.percentile(m, 90):.0f} % | full-frame changes {big / (use.sum() / FPS) * 60:.0f}/min")
    return still.sum() / use.sum() * 100, longest, float(np.median(m)), freezes

holds = [tuple(map(float, h.split("-"))) for h in o.hold.split(",") if h]
if o.ref: audit("reference", load(o.ref, o.ref_from, o.ref_to), o.ref_from, [])
s, f, med, fr = audit("this film", load(o.video, o.a, o.b), o.a, holds)
bad = [(a, d) for a, d in fr if d > 0.3]
for a, d in bad: print(f"  freeze at {a:.2f} s for {d:.2f} s")
sys.exit(0 if s <= 5 and not bad and med >= 4 else 1)

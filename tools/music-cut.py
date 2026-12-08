#!/usr/bin/env python3
"""Cut a song to a film grid, so the song's drop lands on a chosen beat of the film. Run inside a production folder.

  python3 -I tools/music-cut.py find <song>
      tempo, the biggest drops, and a loudness map (one value per second)
  python3 -I tools/music-cut.py cut <song> --bpm 114.99 --drop 35.499 --drop-beat 16 --beats 58 [--splice 48:152.252] [--gain -3.5] [--fade 1.6]
      writes assets/music-cut.wav (48 kHz) and plan/music-grid.json, then measures where the drop really is
      --drop       second of the song where it drops (from "find")
      --drop-beat  beat of the film where that moment must land
      --splice     film beat : song second. From that beat on, continue from another place in the song (to reach its own ending). Both places must be on the beat.

The original song is never changed. Record its licence in the brief: no licence on file = not for posting. Exit 1 = the drop is more than 30 ms away from its beat."""
import argparse, json, pathlib, subprocess, sys
import numpy as np

def load(f, sr=22050):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    if not raw: sys.exit(f"cannot read {f}")
    return np.frombuffer(raw, np.float32)

SR, HOP = 22050, 220
def level(x):
    n = len(x) // HOP * HOP; return 20 * np.log10(np.sqrt(np.add.reduceat(x[:n] ** 2, np.arange(0, n, HOP)) / HOP) + 1e-6)
def jumps(e, k=8):
    c = np.concatenate([[0], np.cumsum(e)]); i = np.arange(k, len(e) - k); d = np.zeros(len(e)); d[i] = (c[i + k] - c[i]) / k - (c[i] - c[i - k]) / k; return d

def onsets(x):
    """spectral flux, one value per 256 samples"""
    n, h = 1024, 256; w = np.hanning(n); fr = np.lib.stride_tricks.sliding_window_view(x, n)[::h]; prev = None; out = []
    for a in range(0, len(fr), 2000):
        s = np.log1p(30 * np.abs(np.fft.rfft(fr[a:a + 2000] * w, axis=1))); p = np.vstack([s[:1] if prev is None else prev, s]); out.append(np.maximum(0, np.diff(p, axis=0)).sum(1)); prev = s[-1:]
    o = np.concatenate(out); return np.maximum(0, o - np.convolve(o, np.ones(87) / 87, "same")), SR / h

def tempo(x):
    o, fps = onsets(x); ac = np.fft.irfft(np.abs(np.fft.rfft(o - o.mean(), 2 * len(o))) ** 2)[:len(o)]; ac /= ac[0]; at = lambda lag: np.interp(lag, np.arange(len(ac)), ac); c = []
    for bpm in np.arange(70, 180, .25): lag = 60 * fps / bpm; c.append((sum(at(lag * k) for k in (1, 2, 4, 8)), bpm))
    c.sort(reverse=True); pick = []
    for s, b in c:
        if all(abs(b - p) > 4 for _, p in pick): pick.append((s, b))
        if len(pick) == 3: break
    out = []
    for s, b in pick:                                   # refine to 0.01: the beat must still fit many bars later
        g = np.arange(b - .6, b + .6, .01); z = [sum(at(60 * fps / q * k) for k in (16, 32, 64, 96)) for q in g]; out.append((round(float(g[int(np.argmax(z))]), 2), round(float(s), 2)))
    return out

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest="cmd", required=True)
f = sub.add_parser("find"); f.add_argument("song")
c = sub.add_parser("cut"); c.add_argument("song")
for n, d in (("bpm", None), ("drop", None), ("drop-beat", None), ("gain", -3.5), ("fade", 1.6)): c.add_argument("--" + n, type=float, default=d, required=d is None)
c.add_argument("--beats", type=int, required=True); c.add_argument("--splice", default=""); c.add_argument("--out", default="assets/music-cut.wav"); c.add_argument("--grid", default="plan/music-grid.json")
o = ap.parse_args(); x = load(o.song)

if o.cmd == "find":
    print("tempo (BPM, strength):", tempo(x), " the right one may be half or double: count along"); e = level(x); d = jumps(e, 40); fine = jumps(e); out = []
    for i in np.argsort(-d):
        if all(abs(i - k) > 300 for k in out): out.append(int(i))
        if len(out) == 5: break
    print("biggest drops (song second, rise in dB, loudest after):")
    for i in sorted(out, key=lambda i: -d[i]): a = max(0, i - 25); j = a + int(np.argmax(fine[a:i + 26])); print(f"  {j * HOP / SR:8.3f} s  +{d[i]:.0f} dB  {e[j:j + 400].mean():.0f} dB")
    s = [int(e[i:i + 100].mean()) for i in range(0, len(e) - 99, 100)]; print("loudness per second (dB), 20 per line:")
    for i in range(0, len(s), 20): print(f"  {i:4d}", *(f"{v:4d}" for v in s[i:i + 20]))
    sys.exit(0)

B = 60 / o.bpm; end = o.beats * B; s0 = o.drop - o.drop_beat * B; FX = 0.012; song = len(x) / SR
if s0 < 0: sys.exit(f"the song has only {o.drop:.2f} s before this drop, beat {o.drop_beat:g} needs {o.drop_beat * B:.2f} s: use an earlier beat")
tail = f"volume={o.gain}dB,afade=t=out:st={end - o.fade:.3f}:d={o.fade},atrim=0:{end:.5f}"; grid = {"bpm": o.bpm, "beat": B, "beats": o.beats, "seconds": end, "dropAt": o.drop_beat * B, "trackStart": s0, "song": pathlib.Path(o.song).name}
if o.splice:
    fb, s1 = (float(v) for v in o.splice.split(":")); cut = fb * B; grid |= {"spliceFilm": cut, "spliceTrack": s1}; last = s1 + end - cut
    flt = f"[0:a]atrim={s0:.5f}:{s0 + cut + FX:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.25[a];[0:a]atrim={s1:.5f}:{s1 + end - cut + FX:.5f},asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d={FX}:c1=tri:c2=tri,{tail}"
else: last = s0 + end; flt = f"[0:a]atrim={s0:.5f}:{s0 + end + FX:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.25,{tail}"
if last > song: sys.exit(f"the song ends at {song:.2f} s, the cut needs it until {last:.2f} s")
for p in (o.out, o.grid): pathlib.Path(p).parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", o.song, "-filter_complex", flt, "-ar", "48000", "-c:a", "pcm_s16le", o.out], check=True)
pathlib.Path(o.grid).write_text(json.dumps(grid, indent=1) + "\n")
y = load(o.out); e = level(y); d = jumps(e); w = int(o.drop_beat * B * SR / HOP); a = max(8, w - 60); k = (a + int(np.argmax(d[a:w + 60]))) * HOP / SR; off = (k - o.drop_beat * B) * 1000
print(f"{o.out}: {len(y) / SR:.3f} s (film {end:.4f} s), peak {np.abs(y).max():.2f}, drop at {k:.3f} s, beat {o.drop_beat:g} is {o.drop_beat * B:.3f} s: {off:+.0f} ms")
sys.exit(0 if abs(off) <= 30 else 1)

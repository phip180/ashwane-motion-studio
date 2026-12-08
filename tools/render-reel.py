#!/usr/bin/env python3
"""Render a finished energy reel: 1080p60 with true motion blur, in sections, then join, set the loudness and check it. Run in the production folder, through tools/render.sh reel.

Safe to run again at any time: finished sections are kept, and only sections whose scenes changed are rendered again.
Stops cleanly (finished sections stay) when: on battery under 30 %, less than 1.5 GB memory free, or a scene did not start. Waits while the CPU is hot and uses fewer workers after a hot section.
Settings, plan/reel.json: name, version, blur (4 = motion blur, 1 = none, 4x faster), loudness, hold, forbid, cuts (optional section starts in seconds, default every 4 s or so).
Result: renders/<name>_v<version>.mp4 and <name>_v<version>.check/. Nothing is copied to the delivery folder: look at the sheet, then run tools/render.sh deliver <file>."""
import fcntl, hashlib, json, math, os, pathlib, re, shutil, subprocess, sys, threading, time

HERE = pathlib.Path(__file__).resolve().parent; P = pathlib.Path.cwd()
if not (P / "index.html").exists() or not (P / "plan/reel.json").exists(): sys.exit("run from a reel production folder (index.html and plan/reel.json)")
cfg = json.loads((P / "plan/reel.json").read_text()); name, ver, blur = cfg["name"], cfg.get("version", 1), int(cfg.get("blur", 4))
if blur not in (1, 2, 4): sys.exit("blur must be 1, 2 or 4")
final = P / f"renders/{name}_v{ver}.mp4"
if final.exists(): sys.exit(f"{final} exists. Finals are never overwritten: raise \"version\" in plan/reel.json")
S = P / "renders/sections"; S.mkdir(parents=True, exist_ok=True); state = S / "sections.json"; tmp = pathlib.Path.home() / ".cache/motion-studio-render" / P.name
lock = open(S / ".lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit("this film is already being rendered")
env = os.environ | {"HYPERFRAMES_NO_TELEMETRY": "1", "HYPERFRAMES_SKIP_SKILLS": "1", "HYPERFRAMES_NO_UPDATE_CHECK": "1", "TMPDIR": str(tmp), "HF_BLUR": str(blur)}   # /tmp may be RAM-backed: frames go to disk
def say(x): print(time.strftime("%H:%M:%S"), x, flush=True); (S / "progress.txt").open("a").write(time.strftime("%F %H:%M:%S ") + x + "\n")
def read(p, d=0):
    try: return int(pathlib.Path(p).read_text())
    except (OSError, ValueError): return d
def temp(): return max([read(z) // 1000 for z in pathlib.Path("/sys/class/thermal").glob("thermal_zone*/temp")] or [0])
def memory(): return int(re.search(r"MemAvailable:\s+(\d+)", pathlib.Path("/proc/meminfo").read_text()).group(1)) // 1024
def power(): b = next(iter(pathlib.Path("/sys/class/power_supply").glob("BAT*")), None); return (read(b / "capacity", 100) if b else 100, any(read(m / "online") for m in pathlib.Path("/sys/class/power_supply").glob("A*")) or not b)
def stop(x, code=3): say("STOPPED: " + x); sys.exit(code)
def frames(f): r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout.strip().strip(","); return int(r) if r.isdigit() else 0

# the film and its scenes
html = re.sub(r'\s*data-hf-id="[^"]*"', "", (P / "index.html").read_text()); html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
num = lambda tag, k: float(re.search(rf'data-{k}="([\d.]+)"', tag).group(1)); length = num(re.search(r'<[^>]*id="root"[^>]*>', html).group(0), "duration"); total = math.floor(length * 60 + 1e-6)
scenes = {m.group(1): (num(m.group(0), "start"), num(m.group(0), "duration")) for m in re.finditer(r'<div\b[^>]*data-composition-src="compositions/([\w-]+)\.html"[^>]*>', html)}
cuts = cfg.get("cuts") or [i * length / max(1, round(length / 4.2)) for i in range(max(1, round(length / 4.2)))]
first = sorted({round(c * 60) for c in cuts} | {0}); first = [f for f in first if f < total]; parts = [(a, b) for a, b in zip(first, first[1:] + [total])]
sha = lambda b: hashlib.sha256(b).hexdigest()[:16]
def files(*dirs, skip=()): return [f for d in dirs for f in sorted((P / d).rglob("*")) if f.is_file() and not any(s in f.relative_to(P).as_posix() for s in skip)]
sound_tags = "".join(re.findall(r"<audio\b[^>]*>", html)); shared = sha("".join([re.sub(r"<audio\b[^>]*>\s*</audio>", "", html).replace(" ", "").replace("\n", ""), str(blur)] + [f.relative_to(P).as_posix() + sha(f.read_bytes()) for f in files("assets", skip=("/sfx/", "/music", ".waveform-cache", "/.hyperframes"))]).encode())
def key(a, b):                                           # a section depends on the shared files and on the scenes that are on screen in it
    on = [n for n, (s, d) in scenes.items() if s * 60 < b and (s + d) * 60 > a]; return sha((shared + f"{a}-{b}" + "".join(n + sha((P / f"compositions/{n}.html").read_bytes()) for n in on)).encode())
sound_key = sha((sound_tags + "".join(sha(f.read_bytes()) for f in files("assets") if f.suffix in (".wav", ".mp3", ".m4a", ".ogg") and f.relative_to(P).as_posix() in sound_tags)).encode())
old = json.loads(state.read_text()) if state.exists() else {}; have = {s["key"]: s["file"] for s in old.get("sections", []) if s.get("done")}; now = {"sections": [{"first": a, "last": b, "key": key(a, b), "file": f"s{a:05d}-{b:05d}.mp4"} for a, b in parts], "sound": old.get("sound")}
def save(): state.write_text(json.dumps(now, indent=1) + "\n")

# before anything long: one preview server less, and the engine's own check
if subprocess.run(["hyperframes", "preview", "--stop"], capture_output=True, text=True, env=env, cwd=P).stdout.count("Stopped"): say("the Studio preview of this film was stopped, it competes for the CPU")
todo = []
for s in now["sections"]:
    f = S / s["file"]; s["done"] = have.get(s["key"]) == s["file"] and frames(f) == s["last"] - s["first"]
    if not s["done"]: todo.append(s)
save(); say(f"{name} v{ver}: {length:.2f} s, {len(parts)} sections, {len(parts) - len(todo)} already done, blur {blur}")
tmp.mkdir(parents=True, exist_ok=True); peak = [0]
def watch():
    while True: peak[0] = max(peak[0], temp()); time.sleep(5)
threading.Thread(target=watch, daemon=True).start()
if todo:
    for attempt in (1, 2):                               # its layout pass can fail falsely while the CPU is busy, so one retry
        r = subprocess.run([str(HERE / "render.sh"), "check"], capture_output=True, text=True, env=env, cwd=P); (S / "check.json").write_text(r.stdout + r.stderr)
        try: ok = json.JSONDecoder().raw_decode(r.stdout[r.stdout.index("{"):])[0].get("ok")
        except ValueError: ok = False
        if ok: break
        say(f"engine check failed (try {attempt})"); time.sleep(15)
    if not ok: stop(f"the engine check has errors, see {S / 'check.json'}", 1)
workers = int(os.environ.get("HF_WORKERS", 3))
for i, s in enumerate(now["sections"]):
    if s["done"]: continue
    f = S / s["file"]; a, b = s["first"] / 60, (s["last"] / 60 if s["last"] < total else length); bat, ac = power()
    if not ac and bat < 30: stop(f"battery {bat} % and not charging. Plug in and run the same command again.")
    for _ in range(12):
        if memory() > 1500: break
        time.sleep(10)
    else: stop(f"only {memory()} MB memory free. Close some browser tabs and run the same command again.")
    if peak[0] >= 84 and workers > 2: workers -= 1; say(f"CPU reached {peak[0]} °C: {workers} workers from here")
    while temp() >= 76: time.sleep(10)
    for x in S.glob(f.stem + "*"): x.unlink()
    peak[0] = 0; t = time.time(); say(f"section {i + 1} of {len(parts)}, {a:.2f} to {b:.2f} s, battery {bat} %{'' if ac else ' (not charging)'}, {temp()} °C")
    with open(S / f"{f.stem}.log", "w") as log: r = subprocess.run([str(HERE / "render.sh"), "blur", f"{a:.6f}", f"{b:.6f}", str(f)], stdin=subprocess.DEVNULL, stdout=log, stderr=log, env=env | {"HF_WORKERS": str(workers)}, cwd=P)
    n, want = frames(f), s["last"] - s["first"]
    if r.returncode or n not in (want, want + 1): stop(f"section {i + 1} failed ({n} of {want} frames), see {S / (f.stem + '.log')}", 1)
    if n == want + 1: s["last"] += 1; s["extra"] = True  # the film's last, shorter frame
    s["done"] = True; save(); say(f"section {i + 1} done in {(time.time() - t) / 60:.1f} min, up to {peak[0]} °C")
sound = S / "sound.m4a"
if sound_tags and (now["sound"] != sound_key or not sound.exists()):   # one unbroken track from a small, fast pass: no clicks at the joins
    say("sound"); raw = S / "sound-pass.mp4"; r = subprocess.run(["hyperframes", "render", "-q", "draft", "-f", "5", "-w", "2", "-o", str(raw)], capture_output=True, text=True, env=env, cwd=P)
    if r.returncode or subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-vn", "-c:a", "copy", str(sound)]).returncode: (S / "sound.log").write_text(r.stdout + r.stderr); stop(f"the sound pass failed, see {S / 'sound.log'}", 1)
    raw.unlink(); now["sound"] = sound_key; save()
(S / "list.txt").write_text("".join(f"file '{s['file']}'\n" for s in now["sections"])); part = P / f"renders/.{final.name}"; cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(S / "list.txt")]
if sound_tags:
    m = subprocess.run(["ffmpeg", "-nostats", "-i", str(sound), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]; lufs, pk = (float(re.search(p, m).group(1)) for p in (r"I:\s+(-?[\d.]+) LUFS", r"Peak:\s+(-?[\d.]+) dBFS")); gain = cfg.get("loudness", -14) - lufs; over = pk + gain + 1.5
    af = f"volume={gain:.2f}dB" + (f",alimiter=limit={10 ** (-1.5 / 20):.4f}:attack=2:release=60:level=0:latency=1" if over > 0 else ""); say(f"sound {lufs} LUFS, peak {pk}: changed by {gain:+.1f} dB" + (f", peaks limited by {over:.1f} dB" if over > 0 else ", peaks untouched"))
    if over > 4: say("WARNING: the mix is too spiky for this loudness, hits will sound flat. Lower the loudest effects in plan/sync.py")
    cmd += ["-i", str(sound), "-map", "0:v", "-map", "1:a", "-af", af, "-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
if subprocess.run(cmd + ["-c:v", "copy", "-movflags", "+faststart", str(part)]).returncode: stop("joining failed", 1)
part.rename(final); shutil.rmtree(tmp, ignore_errors=True); say(f"film ready: {final}")
like = next(iter(sorted((P / "renders").glob("preview_*.mp4"), key=lambda f: -f.stat().st_mtime)), None)
sys.exit(subprocess.run([sys.executable, "-I", str(HERE / "film-check.py"), str(final.relative_to(P))] + (["--like", str(like.relative_to(P))] if like else []), cwd=P).returncode)

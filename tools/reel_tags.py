"""Writes an energy reel's times into index.html: scene starts, film length, music and sound-effect tags. Used by a production's plan/sync.py.
Source of truth for beats and scenes: assets/js/reel.js (strict JSON after "window.REEL = ")."""
import json, pathlib, re, wave

class Film:
    def __init__(self, folder):
        self.dir = pathlib.Path(folder); s = (self.dir / "assets/js/reel.js").read_text()
        self.reel = json.loads(s[s.index("{"):s.rindex("}") + 1]); self.B = 60 / self.reel["bpm"]; self.end = round(self.reel["beats"] * self.B, 4); self.sounds = []
        self.len = {f.stem: self._len(f) for f in (self.dir / "assets/sfx").glob("*.wav")}
    @staticmethod
    def _len(f):
        with wave.open(str(f)) as w: return w.getnframes() / w.getframerate()
    def beat(self, n): return n * self.B
    def add(self, t, file, volume, why):
        if file not in self.len: raise SystemExit(f"no assets/sfx/{file}.wav (have: {', '.join(sorted(self.len))})")
        self.sounds.append((t, file, volume, why))
    def clicks(self, take, start, fps=60):
        """film times of the clicks recorded in assets/takes/takes.js (window.TAKES = {...};)"""
        s = (self.dir / "assets/takes/takes.js").read_text(); return [start + c["f"] / fps for c in json.loads(s[s.index("{"):s.rindex("}") + 1])[take]["clicks"]]
    def write(self):
        p = self.dir / "index.html"; h = p.read_text()
        def attrs(h, id_, **kv):
            m = re.search(rf'<\w+\b[^>]*\bid="{id_}"[^>]*>', h)
            if not m: raise SystemExit(f'index.html has no element with id="{id_}"')
            tag = m.group(0)
            for k, v in kv.items(): tag = re.sub(rf'data-{k}="[^"]*"', f'data-{k}="{v:.4f}"', tag)
            return h[:m.start()] + tag + h[m.end():]
        h = attrs(h, "root", duration=self.end)
        for name, (a, b) in self.reel["scenes"].items():
            if b > self.reel["beats"] + 1e-6 or a >= b: raise SystemExit(f"scene {name}: beats {a} to {b} do not fit a film of {self.reel['beats']} beats")
            h = attrs(h, name, start=a * self.B, duration=b * self.B - a * self.B)
        used = set(re.findall(r'data-composition-src="compositions/([\w-]+)\.html"', h)); extra = used ^ set(self.reel["scenes"])
        if extra: raise SystemExit(f"scenes in index.html and in reel.js differ: {', '.join(sorted(extra))}")
        music = self.dir / "assets/music-cut.wav"; tag = ""
        if music.exists():
            if abs(self._len(music) - self.end) > 0.05: raise SystemExit(f"music-cut.wav is {self._len(music):.3f} s, the film is {self.end:.3f} s: cut it again with tools/music-cut.py")
            tag = f'      <audio id="music" class="clip" src="assets/music-cut.wav" data-start="0" data-duration="{self.end:.4f}" data-track-index="3" data-volume="{self.reel.get("musicVolume", 0.62)}"></audio>\n'
        L = sorted(x for x in self.sounds if x[0] + .03 < self.end); free = []; out = []
        for i, (t, f, v, why) in enumerate(L):
            k = next((k for k in range(len(free)) if free[k] <= t), len(free)); free[k:k + 1] = [t + self.len[f]]
            out.append(f'      <audio id="sfx-{i:03d}" class="clip" src="assets/sfx/{f}.wav" data-start="{t:.3f}" data-duration="{min(self.len[f], self.end - t):.3f}" data-track-index="{4 + k}" data-volume="{v:.2f}"></audio><!-- {why} -->\n')
        for mark, body in (("music", tag), ("sfx", "".join(out))):
            if h.count(f"<!-- {mark}:start -->") != 1: raise SystemExit(f"index.html needs one <!-- {mark}:start --> and <!-- {mark}:end -->")
            h = re.sub(rf"<!-- {mark}:start -->.*?<!-- {mark}:end -->", lambda m: f"<!-- {mark}:start -->\n{body}      <!-- {mark}:end -->", h, flags=re.S)
        p.write_text(h); print(f"{self.end:.4f} s, {len(self.reel['scenes'])} scenes, {len(L)} sounds, music {'yes' if tag else 'MISSING (silent film)'}")

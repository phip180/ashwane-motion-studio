/* Reel kit: shared helpers. Everything is a pure function of timeline time. Times, words and font come from assets/js/reel.js (window.REEL). */
(() => {
  const R = window.REEL, BEAT = 60 / R.bpm;
  const F = (window.Film = { BEAT, beat: (n) => n * BEAT, sprung: {} });

  /* closed-form damped spring 0 -> 1, u in [0,1]; z = damping ratio, w = speed */
  F.spring = (z = 0.55, w = 14) => { const q = Math.sqrt(1 - z * z); const end = 1 - Math.exp(-z * w) * (Math.cos(w * q) + (z / q) * Math.sin(w * q)); return (u) => (u >= 1 ? 1 : (1 - Math.exp(-z * w * u) * (Math.cos(w * q * u) + (z / q) * Math.sin(w * q * u))) / end); };
  /* zoom that looks constant to the eye: scale runs on a log curve. from/to = scales, pow > 1 = accelerates */
  F.zoomEase = (from, to, pow = 1) => (u) => (from * Math.pow(to / from, Math.pow(u, pow)) - from) / (to - from);

  F.clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)); F.mix = (a, b, k) => a + (b - a) * k;
  F.smooth = (u) => { u = F.clamp(u); return u * u * (3 - 2 * u); };
  F.inOut = (u) => { u = F.clamp(u); return u < 0.5 ? 16 * u ** 5 : 1 - Math.pow(-2 * u + 2, 5) / 2; };
  F.out = (u, p = 4) => 1 - Math.pow(1 - F.clamp(u), p); F.in = (u, p = 2) => Math.pow(F.clamp(u), p);
  F.rnd = (i, k = 1) => { const r = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return r - Math.floor(r); };

  /* the dot. path(t) -> {x, y, r}; hits = [[time, amount]] squash on landings. Stretches along its speed, squashes against the floor. el = 100 px circle at left/top -50 px */
  F.hop = (u, a, b, h) => ({ x: F.mix(a.x, b.x, u), y: F.mix(a.y, b.y, u) - 4 * h * u * (1 - u), r: F.mix(a.r, b.r, F.smooth(u)) });
  F.squash = (t, hits) => { let k = 0; for (const [h, a] of hits) if (t >= h) k += a * Math.exp(-(t - h) * 15) * Math.cos((t - h) * 34); else if (t > h - 0.09 && a < 0) k += -a * F.smooth((t - h + 0.09) / 0.09); return k; };
  F.dot = (el, path, hits = []) => (t) => {
    const p = path(t), a = path(t - 0.004), b = path(t + 0.004), vx = (b.x - a.x) / 0.008, vy = (b.y - a.y) / 0.008, st = 1 + Math.min(0.55, Math.hypot(vx, vy) / 7000), an = Math.atan2(vy, vx), q = F.squash(t, hits), k = p.r / 50;
    el.style.transform = `translate(${p.x.toFixed(2)}px,${(p.y + p.r * q * 0.9).toFixed(2)}px) scale(${(1 + q).toFixed(4)},${(1 - q * 0.9).toFixed(4)}) rotate(${an.toFixed(4)}rad) scale(${(k * st).toFixed(4)},${(k / st).toFixed(4)})`; return p;
  };

  /* width of a line, letter spacing in em */
  F.width = (text, size, ls, weight = 900, font = R.font, style = "normal") => { const e = document.createElement("span"); e.style.cssText = `position:absolute;visibility:hidden;white-space:nowrap;font:${style} ${weight} ${size}px "${font}";letter-spacing:${ls}em`; e.textContent = text; document.body.appendChild(e); const w = e.getBoundingClientRect().width; e.remove(); return w; };
  /* run fn while el is laid out: a scene that is not on yet is display:none and would measure 0 */
  F.shown = (el, fn) => { const hid = []; for (let e = el; e && e !== document.documentElement; e = e.parentElement) if (getComputedStyle(e).display === "none") { hid.push([e, e.style.getPropertyValue("display"), e.style.getPropertyPriority("display")]); e.style.setProperty("display", "block", "important"); } const r = fn(); for (const [e, v, p] of hid) v ? e.style.setProperty("display", v, p) : e.style.removeProperty("display"); return r; };
  /* left edge and width of each letter, in the box of the text block */
  F.boxes = (letters) => F.shown(letters[0], () => letters.map((c) => ({ x: c.offsetLeft, w: c.offsetWidth, r: c.offsetLeft + c.offsetWidth, c: c.offsetLeft + c.offsetWidth / 2 })));
  /* a scene's place in the film: start and length in seconds; at(k) = scene time of the k-th beat after the beat the scene opens on (a scene may start 0.1 beat early so its first frames are visible on the hit) */
  F.scene = (name) => { const [a, b] = R.scenes[name], start = a * BEAT, first = Math.round(a); return { start, dur: b * BEAT - start, at: (k) => (first + k) * BEAT - start }; };
  /* colour variable of film.css as [r, g, b], for canvas drawing */
  F.rgb = (name) => { const h = getComputedStyle(document.documentElement).getPropertyValue(name).trim().replace("#", ""); return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)); };
  /* biggest font size, up to max, at which the line is at most `wide` px */
  F.fit = (text, wide, max, ls, weight = 900, font = R.font, style = "normal") => Math.min(max, (100 * wide) / F.width(text, 100, ls, weight, font, style));
  /* field of dots behind the words: quiet in the middle, rings run out from every landing. waves = [[time, x, y, amount]] */
  F.field = (g, t, waves, o = {}) => {
    const base = o.base ?? F.rgb("--blue"), glow = o.glow ?? F.rgb("--glow"), from = o.from ?? 0, grow = F.out((t - from) / 0.9, 3) * 1500; g.clearRect(0, 0, 1920, 1080);
    for (let x = 24; x < 1920; x += 78) for (let y = 33; y < 1080; y += 78) {
      const edge = F.smooth((Math.hypot((x - 960) / 1080, (y - 561) / 620) - (o.quiet ?? 0.62)) / 0.38); let w = 0, px = 0, py = 0;
      for (const [a, cx, cy, amp] of waves) { if (t < a) continue; const d = Math.hypot(x - cx, y - cy), k = Math.exp(-(((d - (t - a) * 1500) / 130) ** 2)) * amp * Math.exp(-(t - a) * 0.75); w += k; if (d > 1) { px += ((x - cx) / d) * k * 26; py += ((y - cy) / d) * k * 26; } }
      const al = F.clamp((grow - Math.hypot(x - 960, y - 540)) / 200) * F.clamp((o.strength ?? 0.5) * edge * (1 + 0.12 * Math.sin(t * 1.9 + x * 0.004 + y * 0.006)) + w * 0.85); if (al < 0.01) continue;
      const m = F.clamp(w * 1.1), c = base.map((v, i) => Math.round(F.mix(v, glow[i], m))); g.fillStyle = `rgba(${c},${al.toFixed(3)})`; g.beginPath(); g.arc(x + px, y + py, 9 * (1 + w * 0.7), 0, 7); g.fill();
    }
  };

  /* split text into letters: <span class=ln><span class=ch>X</span>...</span>; returns the letters */
  F.split = (el) => {
    const out = [];
    for (const line of el.querySelectorAll("[data-line]")) {
      const text = line.textContent; line.textContent = "";
      for (const c of text) { const s = document.createElement("span"); s.className = "ch"; s.textContent = c === " " ? " " : c; line.appendChild(s); out.push(s); }
    }
    return out;
  };

  /* letters rise from behind the line's edge, slightly tilted, one after the other */
  F.rise = (tl, letters, at, o = {}) => letters.forEach((c, i) => tl.fromTo(c, { yPercent: o.from ?? 118, rotation: o.tilt ?? 9 }, { yPercent: 0, rotation: 0, duration: o.dur ?? 0.62, ease: o.ease ?? "expo.out" }, at + i * (o.gap ?? 0.028)));
  F.leave = (tl, letters, at, o = {}) => letters.forEach((c, i) => tl.to(c, { yPercent: o.to ?? -118, rotation: o.tilt ?? -7, duration: o.dur ?? 0.26, ease: "power3.in" }, at + i * (o.gap ?? 0.012)));

  /* recorded cursor path (one point per 1/60 s, output pixels), smooth between points */
  F.path = (take) => { const c = take.cursor, f = take.fps; return (t) => { const x = Math.max(0, Math.min(c.length - 1, t * f - 0.5)), i = Math.floor(x), k = x - i, a = c[i], b = c[Math.min(c.length - 1, i + 1)]; return { x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k, down: a[2] }; }; };
  /* press amount 0..1 around each recorded click: down fast, back with a small overshoot */
  F.press = (take) => (t) => { let p = 0; for (const k of take.clicks) { const u = t - k.f / take.fps; if (u > -0.05 && u < 0) p = Math.max(p, 1 + u / 0.05); else if (u >= 0 && u < 0.32) p = Math.max(p, Math.exp(-u * 16) * Math.cos(u * 22)); } return p; };
  /* deterministic camera shake, decays from 1 to 0 */
  F.shake = (t, amp, dur) => { if (t < 0 || t > dur) return [0, 0, 0]; const k = Math.pow(1 - t / dur, 2) * amp; return [k * Math.sin(t * 92 + 1), k * Math.cos(t * 77), k * 0.018 * Math.sin(t * 61)]; };
  /* Shutter for the 240 fps blur render: the four moments of one 1/60 s frame are squeezed into its first 60 %, so the blur is shorter and denser.
     At 60, 30 or 15 fps every time is a frame start and nothing changes. Register the result, not tl. start = the scene's data-start. */
  F.shutter = (tl, dur, start, open = 0.6) => {
    const s = { t: 0 }, out = gsap.timeline({ paused: true });
    out.fromTo(s, { t: 0 }, { t: dur, duration: dur, ease: "none", onUpdate: () => { const g = s.t + start, f = Math.floor(g * 60 + 1e-3) / 60; tl.time(Math.max(0, f + Math.max(0, g - f) * open - start)); } }, 0);
    return out;
  };
  /* run fn(localTime) on every seek of a paused timeline */
  F.drive = (tl, dur, fn) => { const s = { t: 0 }; tl.fromTo(s, { t: 0 }, { t: dur, duration: dur, ease: "none", onUpdate: () => fn(s.t) }, 0); fn(0); };
})();

// Frame-exact screen clips of a web app: the page clock is frozen and stepped 1/fps per screenshot, so the result is a
// smooth 60 fps clip however slow the machine is. Use for staged copies with synthetic data only.
//
//   node clip.mjs <scenarios.mjs> <outDir> [name ...] [--twice]
//
// scenarios.mjs exports: baseURL, clips = [{ name, url, as?, viewport?:[w,h], scale?, mobile?, until?, css?, settleMs?, before?(), prep?({page}), run(d) }]
// and optionally login(page, as) → signs in with a live clock; the session is reused per `as`.
// blur: n steps the clock n times per frame and averages them (true motion blur, n times slower). shutter: 0.5 averages only the first half of them: shorter, denser blur, half the screenshots.
// Driver d: mark(name, sel) saves an element's box in the json · at(ms) waits until that moment of the clip · move(x|sel, y?, ms) · click(sel?) · press() · release() · type(sel, text, msPerChar) · wait(ms) · wheel(dy, ms) · page · box(sel)
// Writes <name>.mp4 (H.264, crf 10, keyframe every 15 frames) and <name>.json (cursor path in output pixels, clicks, frame hashes).
// --twice records every clip twice and fails if any frame differs.
import { createRequire } from "node:module";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import path from "node:path";
const { chromium } = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url)("playwright");

const FPS = 60;
const argv = process.argv.slice(2), twice = argv.includes("--twice");
const [file, outDir, ...names] = argv.filter((a) => !a.startsWith("--"));
const S = await import(path.resolve(file));
mkdirSync(outDir, { recursive: true });

// Virtual clock. "live" follows real time (loading, signing in); "step" only moves when the recorder calls __tick.
const CLOCK = () => {
  if (window.__tick) return;
  const real = { now: performance.now.bind(performance), raf: window.requestAnimationFrame.bind(window), st: window.setTimeout.bind(window), si: window.setInterval.bind(window) };
  const epoch = Date.now(); let t = 0, live = true, last = real.now(), id = 1;
  let rafs = new Map(); const timers = new Map(), seen = new WeakSet();
  performance.now = () => t; Date.now = () => epoch + Math.round(t);
  Object.defineProperty(Event.prototype, "timeStamp", { get: () => t });
  window.requestAnimationFrame = (f) => { rafs.set(++id, f); return id; };
  window.cancelAnimationFrame = (i) => rafs.delete(i);
  window.setTimeout = (f, ms = 0, ...a) => { timers.set(++id, { at: t + Math.max(0, +ms || 0), f, a }); return id; };
  window.setInterval = (f, ms = 0, ...a) => { const e = Math.max(4, +ms || 0); timers.set(++id, { at: t + e, every: e, f, a }); return id; };
  window.clearTimeout = window.clearInterval = (i) => { timers.delete(i); };
  const safe = (f, ...a) => { try { typeof f === "function" ? f(...a) : 0; } catch (e) { real.st(() => { throw e; }); } };
  const anims = () => document.getAnimations().filter((a) => a.effect);
  const freeze = () => { for (const a of anims()) if (!seen.has(a)) { seen.add(a); if (a.playState !== "finished") { a.pause(); a.currentTime = 0; } } };
  window.__freeze = () => new Promise((r) => real.st(() => { if (!live) freeze(); real.st(() => { if (!live) freeze(); r(); }); }));
  window.__tick = (dt) => {
    t += dt;
    if (!live) { freeze(); for (const a of anims()) if (a.playState === "paused") { const end = a.effect.getComputedTiming().endTime, n = (a.currentTime || 0) + dt; n >= end ? a.finish() : (a.currentTime = n); } }
    for (const [i, x] of [...timers].sort((p, q) => p[1].at - q[1].at)) if (x.at <= t && timers.has(i)) { x.every ? (x.at += x.every) : timers.delete(i); safe(x.f, ...x.a); }
    const q = rafs; rafs = new Map(); for (const f of q.values()) safe(f, t);
  };
  window.__live = (on) => { live = on; last = real.now(); if (on) for (const a of document.getAnimations()) if (a.playState === "paused") a.play(); };
  real.si(() => { if (live) { const n = real.now(); const dt = n - last; last = n; window.__tick(dt); } }, 8);
};

const ease = (u) => u * u * u * (u * (u * 6 - 15) + 10);
const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader", "--hide-scrollbars", "--force-color-profile=srgb"] });
const sessions = new Map();

async function record(c) {
  if (c.before) await c.before();
  const SUB = c.blur || 1, KEEP = Math.max(1, Math.round(SUB * (c.shutter ?? 1))), DT = 1000 / FPS / SUB;
  const [w, h] = c.viewport || [1280, 720], scale = c.scale || 1.5;
  const key = c.as && `${c.as}:${c.mobile ? 1 : 0}`;
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: scale, isMobile: !!c.mobile, hasTouch: !!c.mobile, reducedMotion: "no-preference", storageState: key && sessions.get(key) });
  await ctx.addInitScript(CLOCK);
  if (c.init) await ctx.addInitScript(c.init);
  const page = await ctx.newPage(), errors = []; let inflight = 0;
  page.on("pageerror", (e) => errors.push(e.message.slice(0, 160)));
  page.on("request", (r) => /\/api\//.test(r.url()) && inflight++); for (const e of ["requestfinished", "requestfailed"]) page.on(e, (r) => /\/api\//.test(r.url()) && inflight--);
  if (c.as && !sessions.has(key)) { await S.login(page, c.as); sessions.set(key, await ctx.storageState()); }
  const quiet = async () => { const end = Date.now() + 15000; while (inflight > 0 && Date.now() < end) await new Promise((r) => setTimeout(r, 5)); };
  const cdp = await ctx.newCDPSession(page);
  const cur = { x: c.from?.[0] ?? w * 0.5, y: c.from?.[1] ?? h * 1.1, down: false };
  const frames = [], clicks = [], marks = {}; let enc = null, encDone = null;

  if (c.until) { // catch something that starts on mount: step the clock only until it exists, then roll
    await page.addInitScript(() => window.__live?.(false));
    await page.goto(S.baseURL + c.url, { waitUntil: "load" });
    const end = Date.now() + 20000;
    while (!(await page.$(c.until))) { if (Date.now() > end) throw new Error("never appeared: " + c.until); await quiet(); await page.evaluate((d) => { window.__tick(d); return window.__freeze(); }, DT); }
  } else {
    await page.goto(S.baseURL + c.url, { waitUntil: "networkidle" });
    await page.waitForTimeout(c.settleMs ?? 1800);
  }
  await page.evaluate(() => document.fonts.ready.then(() => 0));
  if (c.css) await page.addStyleTag({ content: c.css });
  if (c.prep) { await c.prep({ page }); await page.waitForTimeout(700); }
  if (!c.until && cur.y < h) { await page.mouse.move(cur.x, cur.y); await page.waitForTimeout(900); }
  await page.evaluate(() => window.__live(false));

  const out = path.join(outDir, c.name + ".mp4");
  enc = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", String(FPS * KEEP), "-c:v", "png", "-i", "-", "-vf", (KEEP > 1 ? `format=gbrp,tmix=frames=${KEEP},select=eq(mod(n\\,${KEEP})\\,${KEEP - 1}),setpts=N/(${FPS}*TB),` : "") + "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "10", "-g", "15", "-bf", "0", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", String(FPS), "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
  encDone = new Promise((r, j) => enc.on("close", (k) => (k ? j(new Error("ffmpeg " + k)) : r())));

  const frame = async () => {
    await quiet();
    await page.evaluate((d) => { window.__tick(d); return window.__freeze(); }, DT);
    await quiet();
    if (frames.length % SUB >= KEEP) { frames.push({ x: +(cur.x * scale).toFixed(1), y: +(cur.y * scale).toFixed(1), d: cur.down ? 1 : 0 }); return; }   // shutter closed
    const [sx, sy] = await page.evaluate(() => [window.scrollX, window.scrollY]);   // clip is in page, not screen, coordinates
    const b = Buffer.from((await cdp.send("Page.captureScreenshot", { format: "png", optimizeForSpeed: true, clip: { x: sx, y: sy, width: w, height: h, scale } })).data, "base64");
    if (!frames.length) { const iw = b.readUInt32BE(16), ih = b.readUInt32BE(20); if (iw !== Math.round(w * scale) || ih !== Math.round(h * scale) || iw % 2 || ih % 2) throw new Error("bad frame size " + iw + "x" + ih); }
    frames.push({ x: +(cur.x * scale).toFixed(1), y: +(cur.y * scale).toFixed(1), d: cur.down ? 1 : 0, h: createHash("md5").update(b).digest("hex").slice(0, 12) });
    if (!enc.stdin.write(b)) await new Promise((r) => enc.stdin.once("drain", r));
  };
  const n = (ms) => Math.max(1, Math.round(ms / DT));
  const box = async (sel) => { const l = typeof sel === "string" ? page.locator(sel).first() : sel; const b = await l.boundingBox(); if (!b) throw new Error(`${c.name}: no box for ${sel}`); return { ...b, cx: b.x + b.width / 2, cy: b.y + b.height / 2 }; };
  const d = {
    page, box, w, h, frame,
    at: async (ms) => { const k = Math.round(ms / DT) - frames.length; if (k < 0) throw new Error(`${c.name}: already ${(-k * DT).toFixed(0)} ms past ${ms}`); for (let i = k; i > 0; i--) await frame(); },
    wait: async (ms) => { for (let i = n(ms); i > 0; i--) await frame(); },
    path: async (f, ms) => { for (let k = n(ms), i = 1; i <= k; i++) { [cur.x, cur.y] = f(i / k); await page.mouse.move(cur.x, cur.y); await frame(); } },
    move: async (a, b, ms, bend = 0.08) => {   // move(x, y, ms) or move(selector, ms)
      if (typeof a !== "number") { const r = await box(a); ms = b ?? ms; a = r.cx; b = r.cy; }
      const x0 = cur.x, y0 = cur.y, dx = a - x0, dy = b - y0;
      await d.path((u) => { const e = ease(u), k = Math.sin(Math.PI * e) * bend; return [x0 + dx * e - dy * k, y0 + dy * e + dx * k]; }, ms ?? 600);
    },
    mark: async (k, sel) => { const r = await box(sel); marks[k] = { f: +(frames.length / SUB).toFixed(2), x: r.x * scale, y: r.y * scale, w: r.width * scale, h: r.height * scale }; },
    press: async () => { cur.down = true; clicks.push({ f: frames.length, x: cur.x * scale, y: cur.y * scale }); await page.mouse.down(); },
    release: async () => { cur.down = false; await page.mouse.up(); },
    click: async (sel, ms) => { if (sel) await d.move(sel, ms); await d.press(); await d.wait(70); await d.release(); await frame(); },
    tap: async (sel) => { const r = await box(sel); cur.x = r.cx; cur.y = r.cy; clicks.push({ f: frames.length, x: cur.x * scale, y: cur.y * scale }); await page.touchscreen.tap(cur.x, cur.y); await frame(); },
    type: async (sel, text, per = 55) => { if (sel) await page.locator(sel).first().focus(); for (const ch of text) { await page.keyboard.type(ch); await d.wait(per); } },
    wheel: async (dy, ms) => { let done = 0; for (let k = n(ms), i = 1; i <= k; i++) { const to = Math.round(dy * ease(i / k)); await page.evaluate(([v, s]) => { const e = s ? document.querySelector(s) : null; (e || window).scrollBy(0, v); }, [to - done, c.scroller || ""]); done = to; await frame(); } },
  };
  const t0 = Date.now();
  try { await c.run(d); } finally { enc.stdin.end(); await encDone; await ctx.close(); }
  const outN = Math.floor(frames.length / SUB), mid = frames.filter((_, i) => i % SUB === (KEEP >> 1)).slice(0, outN);
  let still = 0; for (let i = 1; i < outN; i++) { let same = true; for (let k = 0; k < KEEP; k++) same &&= frames[i * SUB + k].h === frames[(i - 1) * SUB + KEEP - 1].h; if (same) still++; }
  const meta = { name: c.name, fps: FPS, width: Math.round(w * scale), height: Math.round(h * scale), frames: outN, seconds: +(outN / FPS).toFixed(3), blur: SUB, repeatedFrames: still, marks, clicks: clicks.map((k) => ({ ...k, f: +(k.f / SUB).toFixed(2) })), cursor: mid.map((f) => [f.x, f.y, f.d]) };
  writeFileSync(path.join(outDir, c.name + ".json"), JSON.stringify(meta));
  console.log(`${c.name}: ${meta.seconds}s, ${meta.frames} frames, ${still} still, ${((Date.now() - t0) / 1000).toFixed(0)}s to record${errors.length ? " ERRORS " + JSON.stringify(errors) : ""}`);
  return frames.map((f) => f.h);
}

let bad = 0;
for (const c of S.clips.filter((c) => !names.length || names.includes(c.name))) {
  try {
    const a = await record(c);
    if (twice) { const b = await record(c); const diff = a.filter((h, i) => h !== b[i]).length; console.log(`  repeat check: ${a.length} vs ${b.length} frames, ${diff} differ`); if (diff || a.length !== b.length) bad++; }
  } catch (e) { bad++; console.log(`FAILED ${c.name}: ${e.message.split("\n")[0]}`); }
}
await browser.close();
process.exit(bad ? 1 : 0);

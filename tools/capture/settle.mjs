// Shared "fully rendered" gate for asset captures.
// settle(page, {viewportHeight}) → report. A capture is acceptable only when report.ok is true.
export async function settle(page, { viewportHeight = 900, maxMs = 20000 } = {}) {
  const t0 = Date.now();
  await page.waitForLoadState("networkidle").catch(() => {});
  // 1. scroll the whole page so lazy images and scroll-reveal animations fire, then return to top
  const h = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < h; y += Math.round(viewportHeight * 0.6)) {
    await page.evaluate((v) => window.scrollTo(0, v), y);
    await page.waitForTimeout(200);
  }
  await page.evaluate(() => window.scrollTo(0, 0));
  // 2. fonts, <img> (decoded) and every CSS background-image URL actually loaded
  const assets = await page.evaluate(async () => {
    await document.fonts.ready;
    const imgs = [...document.images];
    await Promise.all(imgs.map((i) => (i.complete ? i.decode().catch(() => {}) : new Promise((r) => { i.onload = i.onerror = r; }))));
    const urls = new Set();
    for (const el of document.querySelectorAll("*")) {
      for (const prop of ["backgroundImage", "maskImage"]) {
        const v = getComputedStyle(el)[prop];
        if (v && v !== "none") for (const m of v.matchAll(/url\(["']?([^"')]+)["']?\)/g)) urls.add(new URL(m[1], location.href).href);
      }
    }
    const bgFailed = [];
    await Promise.all([...urls].map((u) => new Promise((r) => { const im = new Image(); im.onload = () => im.decode().then(r, r); im.onerror = () => { bgFailed.push(u); r(); }; im.src = u; })));
    const cssFailed = [...document.querySelectorAll('link[rel="stylesheet"]')].filter((l) => !l.sheet).map((l) => l.href).slice(0, 5);
    return { cssFailed, images: imgs.length, brokenImages: imgs.filter((i) => !i.naturalWidth).map((i) => i.currentSrc || i.src).slice(0, 5),
             bgImages: urls.size, bgFailed: bgFailed.slice(0, 5), fontsLoaded: document.fonts.status === "loaded" };
  });
  await page.waitForLoadState("networkidle").catch(() => {});
  // 3. finite CSS/Web animations and transitions finished; no loading indicators left
  const anim = await page.evaluate(async (budget) => {
    const finite = () => document.getAnimations().filter((a) => {
      const t = a.effect?.getComputedTiming?.();
      return a.playState === "running" && t && Number.isFinite(t.endTime);
    });
    const end = Date.now() + budget;
    while (finite().length && Date.now() < end) await new Promise((r) => setTimeout(r, 150));
    const busySel = '[aria-busy="true"], .skeleton, .spinner, .loading, .shimmer, [class*="skeleton"], [class*="spinner"]';
    const loaders = [...document.querySelectorAll(busySel)].filter((e) => e.offsetParent !== null).length;
    const loadingText = /\bLoading\b|Please wait/i.test(document.body.innerText.slice(0, 4000));
    return { pendingAnimations: finite().length, infiniteAnimations: document.getAnimations().length - finite().length, loaders, loadingText };
  }, Math.max(2000, maxMs - (Date.now() - t0)));
  // 3b. looping ambient animations (twinkles, bouncing hints) never "finish": once everything finite is done,
  //     pause them in place so the frame can settle. Reported, not hidden.
  anim.frozenInfinite = await page.evaluate(() => {
    let n = 0;
    for (const a of document.getAnimations()) {
      const t = a.effect?.getComputedTiming?.();
      if (a.playState === "running" && t && !Number.isFinite(t.endTime)) { a.pause(); n++; }
    }
    return n;
  });
  // 3c. JS-driven loops (canvas particles via requestAnimationFrame) also never finish: stop scheduling new
  //     frames so the canvas holds its current, fully drawn frame. Only applied when a <canvas> is visible.
  anim.frozeCanvasLoop = await page.evaluate(async () => {
    const canvases = [...document.querySelectorAll("canvas")].filter((c) => c.offsetParent !== null || c.getClientRects().length);
    if (!canvases.length) return false;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));   // let one full frame draw
    window.requestAnimationFrame = () => 0;
    return true;
  });
  // 4. pixel stability: two consecutive screenshots must be identical
  let stable = false, a = await page.screenshot();
  for (let i = 0; i < 6 && !stable; i++) {
    await page.waitForTimeout(800);
    const b = await page.screenshot();
    stable = a.equals(b); a = b;
  }
  const ok = stable && assets.cssFailed.length === 0 && assets.brokenImages.length === 0 && assets.bgFailed.length === 0 && assets.fontsLoaded
             && anim.pendingAnimations === 0 && anim.loaders === 0 && !anim.loadingText;
  return { ok, stable, ...assets, ...anim, settleMs: Date.now() - t0 };
}

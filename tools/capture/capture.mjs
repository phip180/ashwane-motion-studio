// Read-only page capture for asset collection, gated on full render (see settle.mjs).
// node capture.mjs <url> <out.png> [width] [height] [--full] [--crop-top=N]
// Exit code 3 when the page never reached a fully rendered, pixel-stable state: do not keep that capture.
import { createRequire } from "node:module";
import { settle } from "./settle.mjs";
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require("playwright");

const [url, out, w = "1440", h = "900", ...rest] = process.argv.slice(2);
const full = rest.includes("--full");
const cropTop = +(rest.find((r) => r.startsWith("--crop-top="))?.split("=")[1] || 0);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
const consoleErrors = [];
page.on("console", (m) => m.type() === "error" && consoleErrors.push(m.text().slice(0, 160)));
const resp = await page.goto(url, { waitUntil: "networkidle", timeout: 45000 }).catch((e) => ({ status: () => "ERR " + e.message.slice(0, 80) }));
const render = await settle(page, { viewportHeight: +h });
const text = await page.evaluate(() => document.body.innerText);
const pick = (re) => [...new Set(text.match(re) || [])].slice(0, 8);
const clip = cropTop ? { x: 0, y: cropTop, width: +w, height: +h - cropTop } : undefined;
await page.screenshot({ path: out, fullPage: full && !clip, clip });
console.log(JSON.stringify({ url, status: resp?.status?.(), out, render,
  emails: pick(/[\w.+-]+@[\w-]+\.[\w.]+/g), phones: pick(/\+?\d[\d\s-]{8,}\d/g), tokenLike: pick(/\b[A-Za-z0-9_-]{32,}\b/g),
  consoleErrors: consoleErrors.slice(0, 5) }));
await browser.close();
process.exit(render.ok ? 0 : 3);

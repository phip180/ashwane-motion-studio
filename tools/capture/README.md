# Asset capture with a full-render gate

Use for every screenshot that goes into a film. A capture is kept only when the gate passes.

```bash
node ~/motion-studio/tools/capture/capture.mjs <url> <out.png> [width] [height] [--full] [--crop-top=N]
# exit 0 = fully rendered and pixel-stable · exit 3 = do NOT keep; read the printed "render" report
```

`settle.mjs` (also importable for logged-in flows: `import { settle } from "./settle.mjs"`) waits for and checks:
1. network idle; a full scroll pass so lazy images and scroll-reveal animations fire;
2. every stylesheet loaded (`cssFailed`), fonts loaded, every `<img>` decoded, every CSS background-image URL loaded;
3. finite CSS/Web animations finished; no visible loaders/skeletons or "Loading" text;
4. looping CSS animations paused and `<canvas>` requestAnimationFrame loops frozen *after one full frame* (reported as `frozenInfinite` / `frozeCanvasLoop`);
5. two consecutive screenshots 800 ms apart are identical (`stable`).

Also prints emails, phone numbers and token-like strings on the page: check them against the manifest Exclusions before keeping a capture.
Needs Playwright: run `npm i playwright` in the studio folder, or set `PLAYWRIGHT_FROM=/path/to/any/package.json` that has it. Serve static sites read-only (`python3 -m http.server --bind 127.0.0.1`); for PHP apps with `router.php`, start `php -S … -t public router.php` or static files 404.
Stop servers by port/PID (`ss -ltnp`), never with `pkill -f <pattern>` (it can match your own shell).

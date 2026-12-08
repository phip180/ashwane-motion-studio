# Card: HyperFrames · primary motion engine
- **Skills:** `hyperframes` (contract + work loop), `hyperframes-cli`, `hyperframes-registry` (~450 blocks), `media-use` (media, treatments, audio mix). Installed for both agents.
- **Choose when:** typography, logos, UI/product motion, launch/promo, explainers, captions, charts, maps, social cuts, light 3D/canvas. **Default engine.**
- **Studio starter:** `new-production.sh --engine hyperframes` → `index.html` + `compositions/{title,showcase,logo,lower,founder}.html` (studio components; extra copies via `tools/dup-scene.sh`) + `assets/brand/tokens.css`.
- **Open first:** `hyperframes/SKILL.md` (79 lines), then only the row of its "What to read" table that fits (e.g. `references/types/launch.md`, `references/motion.md`).
- **Commands:** via `<studio>/tools/render.sh check | stills | preview | final` (telemetry off, CPU settings). Registry: `hyperframes add <block>`.
- **Tested here:** check passes on all three formats; graphics-only 14 s: draft 23 s, delivery 26 s; with footage + music 35.5 s: delivery 3 m 9 s, −13.9 LUFS after auto-normalise.
- **Reusable devices (2026-11-30):** `word-reveal` (contrast-flip beat), `light-ribbon` (mount on an overlay lane across a cut), `card-cascade` (closing montage of work samples), `editorial-line`, `hud-frame` (whole-film overlay lane), `stat-counter` (true numbers only), `iris-wipe` (midpoint on the cut), `glitch-word` (one hit per film). Italic serif: `--font-serif` (Noto Serif Display, OFL, brand/fonts/). Light theme tokens: `--brand-cream`, `--brand-blue-deep`. Duplicate with `tools/dup-scene.sh`, fit with `tools/retime-scene.sh`.
- **Avoid:** `--gpu`, `--browser-gpu`, 4K unless requested, path tracing, `hyperframes cloud` (uploads), `templates` (Pro, paid).

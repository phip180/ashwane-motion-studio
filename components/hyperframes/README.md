# Studio components (HyperFrames)

These are reusable scenes. Copy one into a production's `compositions/` (`tools/new-production.sh` does it for the core set) and mount it from `index.html`. Copies belong to their production, so changing a file here never changes a frozen film.

## The quality bar
Every component must pass the 8 principles in `standards/style-principles.md`. Read it before designing a new component.

| # | Check before you call a component done |
|---|---|
| 1 | One idea per frame: at most 3 text elements. No HUD clutter and no highlighter boxes. |
| 2 | Colours come from tokens (`--brand-*`, `--stage`). One accent element per frame. |
| 3 | Hero type and screens are big: names at least `--t-h1`, screens at least 55vw wide. Nothing below 2.8vmin. |
| 4 | Text sits on `--safe-l`/`--safe-r` (8vw in landscape) or is centred. Nothing touches the frame edge. |
| 5 | Type roles never swap: Inter 800 for claims and names, Noto Serif italic for the one supporting line, Inter 700 uppercase tracked for kickers. |
| 6 | Screens are shown big with depth, glow or camera moves, never as small flat thumbnails. |
| 7 | Fast moves get render-time motion blur (`data-motion-blur="on"` on the composition root). Text blurs in. Holds last at least 1.5 s. |
| 8 | Entrances finish before the hold. No counters. A render passes `tools/frame-audit.py`. |

## Contract (render-safe; see `docs/maintenance.md`)
- **One `<template>` per file.** Its `#root` carries `data-composition-id` and `data-composition-variables` (the schema). Element ids are prefixed with the component's prefix (`sc-`, `hx-`, …).
- **Variables:** bind simple text and images with `data-var-text` / `data-var-src`. For themes and lists, read `window.__hyperframes.getVariables()` and set only `textContent`, `style` or attributes on elements that already exist in the markup. Never use `innerHTML`. Resolve tokens with `getComputedStyle` and apply literal values.
- **Timeline:** build one paused GSAP timeline with `fromTo` tweens and register it as `window.__timelines["<composition id>"]`. In a component that may be duplicated, select elements with literal ids, never ids built by string concatenation.
- **Mounting the same scene twice:** use `tools/dup-scene.sh <id> <new-id>`. Change a scene's length with `tools/retime-scene.sh`.
- **Prove a new component:** run `tools/render.sh check` (0 errors) and `tools/render.sh stills`, and look at every hold.

## Library
| File | Composition id | Use |
|---|---|---|
| `screen-flurry.html` | flurry | Sub-second cold open: up to 4 full-frame screen flashes with motion blur |
| `headline-xl.html` | headline | One giant auto-fitted word, plus a kicker and a serif line |
| `founder-card.html` | founder | v2: portrait card and kicker / name / serif line; treat the photo with `media-treatment` |
| `work-wall.html` | wall | Dark stage, 3 screens on a curved 3D row; the camera pulls back, then pushes into one |
| `site-scroll.html` | site | v2: one website as a product, a big glowing 3D frame with scroll or push; right / left / center |
| `step-list.html` | steps | Headline plus up to 4 numbered rows landing one per beat |
| `end-lockup.html` | end | Centred name / serif line / CTA pill; long hold |
| `ground-flip.html` | flip | Paper↔stage transition overlay centred on a cut |
| `kinetic-title.html`, `ui-showcase.html`, `logo-reveal.html`, `lower-third.html` | title, showcase, logo, lower | Older core set (pre-References). Review against the bar before reuse |
| `card-cascade.html`, `light-ribbon.html`, `word-reveal.html`, `editorial-line.html`, `hud-frame.html`, `stat-counter.html`, `iris-wipe.html`, `glitch-word.html` | — | v3/v4 devices. **Known to break principles** 1, 5 and 8: highlighter, HUD clutter, counters. Use only after fixing |
| `tile-grid.html` | tile-grid | **Draft, not used.** Breaks principles 1, 3 and 6 (small thumbnails, crowded). Rewrite before use |

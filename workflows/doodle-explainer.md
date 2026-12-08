# Workflow: doodle explainer (whiteboard, hand-drawn, narrated)
- **Activate:** director → `hyperframes` (build). `motion-video-director` only if the piece needs music or sound effects. `/watch` for reference doodle videos and for QA.
- **Engine:** HyperFrames, landscape. Scaffold: `tools/new-production.sh <slug> --starter doodle --title "<T>"` (copies `components/doodle/`: the ink engine `assets/js/ink.js`, Caveat handwriting font, two sample scenes `b1`, `b2`, `plan/vo-script.txt`).
- **Inputs:** a script, one short paragraph per scene; facts checked before drawing; a voice (Kokoro, local) or a recorded voice-over.
- **Look:** off-white board `#faf8f3`, ink `#22262b`, one blue `#1f5fbf` for key words, one warm accent per scene. Caveat handwriting. A marker pen draws every line and writes every word; nothing just appears except highlighter swipes. One idea per board, cleared before the next.

## Steps
1. **Script:** write `plan/vo-script.txt`, one line per scene: `b1|What the narrator says…`. Each id needs a scene file `compositions/<id>.html` (copy `b1.html`, rename every `b1` inside it) and a scene `<div id="<id>" …>` in `index.html` (copy the `b1` one).
2. **Voice:** `python3 -I tools/narrate.py [--voice af_heart] [--speed 1.0]`. It voices each line with `hyperframes tts` (Kokoro, local, free; first run downloads the model, ask first), joins them into `assets/media/narration.wav`, writes `plan/vo-timing.json`, and fits every scene to its line. Run it again after any script change; unchanged lines are not re-voiced. Recorded voice instead: put `<id>.wav` files in `assets/media/vo/` and run the same command.
3. **Draw:** in each scene, put the drawing in `<g class="art">` as SVG paths (`class="ln"` with a stroke) and `<text class="hand">`. Animate in the script block with the ink engine:
   - `ink.write("#title", T(0.4), T(1.2))` handwrites text; `ink.draw("#icon path", at, dur)` draws strokes in order; `ink.pop(sel, at)` fades in fills; `ink.swipe(sel, at)` highlighter; `ink.lift(at)`, `ink.clear(at)` end the board.
   - Times are seconds inside the scene. Set `END` to when your last stroke finishes: `T()` squeezes the drawing when the voice line is shorter.
   - Draw the thing while it is being said: the word lands, the pen is already on it.
4. **Check & look:** `tools/render.sh check` (must be `ok`), `tools/render.sh stills` and read them: no text off the board, nothing under the pen at the end.
5. **Preview:** `tools/render.sh preview`. Approval.
6. **Final:** `HF_WORKERS=3 tools/render.sh final <name> 1` (30 fps). Doodles are light: 24 fps is fine too.
7. **QA:** `/watch renders/<name>_v1.mp4 "QA: does every drawing land on its words?"`, `standards/qa-privacy.md`. The movement targets in `standards/style-principles.md` are for energetic reels: a doodle holds still between strokes on purpose, so note that exception in `LOG.md`.

- **Validate:** every line of the voice has a drawing on screen; handwriting ≥ 54 px; boards never crowded (one idea, 3–6 elements); the pen leaves before each clear.
- **Gotchas:** scenes off screen are `display:none` at build time, so the ink engine measures text with a hidden copy (already handled); give every scene its own ids (prefix them with the scene id); keep content above y ≈ 1000 if you add a watermark bottom-right.

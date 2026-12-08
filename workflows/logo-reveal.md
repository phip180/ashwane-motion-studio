# Workflow: animated logo / brand reveal
- **Activate:** director → `hyperframes`. Optional `motion-video-director` for the sting (procedural SFX, local).
- **Engine:** HyperFrames, component `compositions/logo.html` (wipe + settle + sweep). For stroke-draw reveals, inline the SVG paths in a new scene (copy of the master SVG text, not the PNG).
- **Inputs:** logo master (`brand/logo.svg`; if not approved yet, **label drafts "proposed"**); duration (3–6 s); background (dark/light); alpha needed?
- **Steps:** 2–3 motion options as stills → choose → build → for overlays render transparent: `hyperframes render --format webm` (or `mov`, ProRes 4444) → loop steps 4–8.
- **Validate:** final frame matches the master exactly (no distortion, correct colours from `brand/tokens.css`); holds ≥ 1 s at the end; "proposed" status respected until the brand owner approves the mark.

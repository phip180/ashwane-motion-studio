# Workflow: experimental motion graphics / visual effects
- **Activate:** director → `hyperframes` (`references/runtimes.md`, `types/3d.md`) **or** `motion-video-director` Canvas engine for tiny procedural pieces; `hyperframes-registry` for shaders/transitions.
- **Engine:** HyperFrames canvas/p5/Three/Lottie/SVG filters or `--engine mvd-canvas`. Everything seeded and a pure function of time.
- **Inputs:** idea in one sentence, mood references, length (≤ 20 s for experiments).
- **Steps:** 3 quick sketches as stills (low res) → pick one → iterate with range previews → loop steps 4–8 only if it becomes a deliverable; otherwise log the learning in `LOG.md` and promote a reusable piece to `components/`.
- **CPU guardrails:** particle counts ≤ ~5k, no path tracing, no per-frame heavy blur on full frame; if a 3 s draft preview takes > 30 s, simplify before continuing.

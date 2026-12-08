# Workflow: cinematic product presentation
- **Activate:** director → `motion-video-director` (taste lock: palette, light, camera grammar) → `hyperframes` (`references/types/3d.md`, `references/motion.md`); camera grammar from Herk `video-storytelling` card when footage is involved.
- **Engine:** HyperFrames with light Three.js/canvas (iGPU WebGL) or pure CSS/SVG depth (parallax planes). OpenFilm only if the person wants to recut by hand.
- **Inputs:** hero screenshots or renders, product line, music or "silence", reference films (analysed with MVD `analyze_ref.py`, not copied).
- **Steps:** reference breakdown → style frame (1 still) approval → one persistent world, camera moves through it (no slideshow cuts) → preview at draft → loop steps 4–8.
- **Validate:** motion reads at 30 fps without stutter on the draft preview; any 3D scene renders within ~3× real time on this CPU (else simplify geometry/post); no path tracing.

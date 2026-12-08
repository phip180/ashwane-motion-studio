# Motion & typography standard
Summarises (does not replace): HyperFrames `references/motion.md`, Herk `MOTION_PHILOSOPHY.md` + `video-storytelling`, MVD `reference/visual-design.md`.

**Typography**
- Sizes come from tokens (`--t-hero/h1/h2/body/label`, vmin-based → identical proportions in 16:9, 9:16, 1:1). Nothing read under 28 px at the 1080 short side.
- ≤ 7 words per line landscape, ≤ 5 per claim vertical. Tight tracking for display (`-0.035em`), wide for labels (`0.14em`, uppercase).
- Reading time on screen ≥ 0.3 s/word + 0.5 s. Cut words, never shrink type.

**Motion**
- Deterministic: every value a function of timeline time; `fromTo` in scenes; no timers/`Math.random()`.
- Animate transforms and opacity, not `left/top/width` (pixel snapping) — `check` flags it.
- Entrances 0.4–0.9 s `power3.out`/`expo.out`; exits 0.3–0.4 s `power3.in`; stagger 0.05–0.12 s.
- One idea per beat; one hero move per scene; hold 0.5–1 s after a reveal before the next.
- Cinematic grammar (Herk): one persistent world the camera moves through; cut on action; spotlight one element at a time.

**Layout**
- Safe areas: landscape 5 % inset; vertical uses the shared TikTok/Reels/Shorts zone (tokens switch automatically). `check` must show no `outside_safe_zone`.
- Screenshots: inside a device/browser frame, push-in ≤ 1.12×, never fake UI states that the product doesn't have.

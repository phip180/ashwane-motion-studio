# Render & export standard (CPU-only machine: Intel UHD iGPU, 8 threads, 15 GB RAM)

| Stage | Command (from a HyperFrames production) | Settings |
|---|---|---|
| Gate | `tools/render.sh check` | lint + runtime + layout + contrast; must be `ok: true` |
| Look | `tools/render.sh stills 1 4 7` | PNG + contact sheet under `.hyperframes/artifacts/snapshots/` |
| Preview | `tools/render.sh preview [start end]` | `-q draft`, 15 fps, 2 workers → `renders/preview_*.mp4` |
| Final | `tools/render.sh final <name> <v>` | `-q delivery`, 30 fps, `--chroma-subsampling 420` (phone/WhatsApp-safe; 444 is rejected by most phones), `--strict`, never overwrites; audio auto-normalised to −14 LUFS / ≤ −1 dBTP (two-pass, video copied) |
| Loudness | `tools/render.sh loudness <file>` | integrated LUFS, LRA, peak |

Measured 2026-11-30: studio starter (14 s, graphics only) draft 23 s · delivery 26 s. Readiness film (35.5 s, 3 screenshots, portrait, 1080×1920 video clip, music): draft 1 m 24 s · delivery 3 m 9 s, 20 MB, −13.9 LUFS. Budget ≈ 5–6× real time for delivery when footage is present.

- **Frame rate:** 30 fps default; `tools/render.sh final <name> <v> 60` for the platform maximum (TikTok/Reels/Shorts/LinkedIn play ≤ 60 fps; higher is re-encoded down). Render time scales with frames (~0.21 s/frame at 1080×1920 here).
- **Deliverables:** MP4 H.264 1080p30 default; 4K only on request (≈ 4× time). Transparent overlays: `--format webm` or `mov` (ProRes 4444). GIF only for docs.
- **Naming:** `renders/<name>_v<N>.mp4`; previews may be deleted, finals never.
- **Never:** `--gpu`, `--browser-gpu`, `hyperframes cloud`/`lambda`/`cloudrun` (uploads), 4K previews, path tracing.
- **Telemetry:** off (`HYPERFRAMES_NO_TELEMETRY=1`, set by `tools/render.sh` and `new-production.sh`). For manual commands export it yourself.
- **Other engines:** MVD Canvas `node src/render.js --from a --to b --fps n --scale s --out dir [--jpg]`; OpenFilm `npx -y openfilm@0.5.0 render`; OpenMontage per its pipeline.
- **Large media:** footage stays where it lives; productions reference or copy only the trimmed clips they use (logged in `LOG.md`).

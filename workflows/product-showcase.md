# Workflow: product showcase (existing screenshots / recordings)
- **Activate:** director → `hyperframes` → (`motion-video-director` for sound/QA if > 15 s). 2–3 skills.
- **Engine:** HyperFrames (`--engine hyperframes`). Format per platform.
- **People:** founder/team beats use `compositions/founder.html` (photo, name, role, line); photos and clips enter only via `tools/import-media.sh` (strips GPS/EXIF).
- **Inputs:** asset manifest(s) of the product; 3–6 approved stills (synthetic data only); product one-liner; 3 feature claims backed by the manifest; CTA.
- **Build:** `title` (claim) → one `showcase` scene per feature (variables `screen`, `url`, `callout`, `cursorX/Y`; one extra scene per feature with `tools/dup-scene.sh showcase showcase2` (renames composition id and every element id)) → `lower` labels where useful → `logo`.
- **Validate:** every screenshot checked against the manifest's Exclusions (no names, emails, keys, children, tenant data); prototype labelled; check `ok`, stills reviewed, preview approved; loop from `_shared-loop.md` steps 4–8.
- **CPU:** stills are images → cheap; keep push-ins ≤ 1.12× to avoid soft upscales.

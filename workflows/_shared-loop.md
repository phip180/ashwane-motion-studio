# Shared production loop (every workflow uses it; read once)
1. **Brief:** `tools/new-production.sh <slug> --engine <E> --format <F> --title "<T>"` → fill `BRIEF.md` from the asset manifests (assets + Exclusions); mirror it in the notes vault if you keep one. Approval.
2. **Look:** study each reference video with `/watch <ref> "style reference for <slug>"` (card `watch.md`) and note its pacing in `TASTE.md`; then Miftahul taste lock when the piece has a new look → `TASTE.md` (palette roles, type sizes, easing, timings, sound rules). Reuse an approved `TASTE.md` from a previous production when the brief says "same look".
3. **Build:** components first (`compositions/*.html` from `components/hyperframes/`), registry blocks second (`hyperframes add`), new code last.
4. **Check & look:** `tools/render.sh check` (must be `ok: true`, no warnings unexplained) → `tools/render.sh stills <t…>` → read the contact sheet.
5. **Preview:** `tools/render.sh preview [start end]` (draft, 15 fps). Approval.
6. **Final:** `tools/render.sh final <name> <version>` (delivery, 30 fps, 4:2:0, strict lint). Never overwrite; bump the version.
7. **QA:** `/watch renders/<final>.mp4 "QA against the reference"`: pacing, hook and story read like an editor, compared with the reference report; then `standards/qa-privacy.md` checklist; record measured vs inferred results in `LOG.md`.
8. **Record:** notes vault `Projects/Motion Studio/Productions/<Title>.md` if you keep one (link brief + manifests); update `PROGRESS.md`, `HANDOFF.md`.

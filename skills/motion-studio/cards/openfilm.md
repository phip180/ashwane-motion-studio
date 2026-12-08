# Card: OpenFilm · editorial engine (editable timeline)
- **Skill:** `openfilm` (stub that runs the npm package). **Studio pin:** `npx -y openfilm@0.5.0 …` (do not use `@latest`).
- **Choose when:** the person wants to edit the cut themselves in a timeline (Studio NLE), footage-heavy cuts (trims, speed, reverse), colour, or NLE export. Not the default for typography.
- **Open first:** `npx -y openfilm@0.5.0 skill film` (≈100 lines). `skill media` only when sourcing media; `skill canvas` only for drawn pages.
- **Project:** `new-production.sh --engine openfilm` → folder with `assets/`; `npx -y openfilm@0.5.0 open .` starts Studio; `render`, `look`, `doctor`.
- **Format:** `film.html` (tracks = `<section>`, clips = `<iframe>/<video>/<img>/<audio>` with `#t=in,out`, `at`, CSS-keyframe motion) + `frame(t)` pages.
- **Cost/privacy:** `openfilm get` can call ~30 paid providers — approval each time. Local media first.
- **Cinematic guidance does not come from OpenFilm:** use `standards/motion-typography.md` + Herk `video-storytelling`.

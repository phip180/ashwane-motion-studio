# Brand for video
Fill this in for your brand. It only translates the brand for motion; the brand owner's record stays the source of truth.

- **Name:** how the name is written (spacing, capitals, what never to add).
- **Palette:** the starter tokens in `brand/tokens.css` are a neutral navy/blue/graphite set with studio neutrals (ink, paper, mist, cream, stage). Replace the `--brand-*` values with yours; keep the variable names, every component reads them.
- **Type:** Inter (900/700 headlines, 400 body) and JetBrains Mono for code/URLs, both bundled with HyperFrames (OFL). Noto Serif Display italic (OFL, `brand/fonts/`) for the "twist" half of a line only.
- **Logo:** replace the placeholder `brand/logo.svg` with your master (or pass `--logo <file>` / set `MOTION_STUDIO_LOGO`). `new-production.sh` copies it into a production and logs the copy. If the mark is not approved yet, label drafts "proposed mark".
- **Logo use:** dark-on-light marks go on a white plate over dark grounds (as `logo-reveal.html` does). Clear space ≥ the height of one capital. Never recolour, stretch or rebuild it.
- **Motion personality:** precise, engineered, forward. Eases `power3/expo.out` in, `power3.in` out; masks and wipes over bounces. Change this line to match your brand.

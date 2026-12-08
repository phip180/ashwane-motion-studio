# Workflow: promotional / advertising / launch video
- **Activate:** director → `brag` (story owner, reads the codebase) → `hyperframes` (render owner) → optional `motion-video-director` sound pass. If the product has a Scroll Craft site: `scroll-craft` shots feed Brag.
- **Engine:** HyperFrames. 15–25 s default (Brag), 30–60 s ad variants via extra scenes.
- **Inputs:** project folder path (read-only), asset manifest, audience, CTA, platform list.
- **Steps:** create the production (`--engine none`) → invoke Brag with this instruction: *"Project source to inspect (read-only): `~/Documents/projects/<folder>`. Write all output to `<production>/brag-output/`, never inside the project source."* (Brag's default would write `brag-output/` into the client repo.) → Brag storyboard + claims → approval → Brag's HyperFrames handoff uses studio `assets/brand/tokens.css` (copy it from `<studio>/brand/`) → music from Brag library or none → loop steps 4–8.
- **Validate:** every claim traceable to the manifest/code (no invented metrics); poster frame at 0; share copy reviewed; aspect variants each pass `check`.

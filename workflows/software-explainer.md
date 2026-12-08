# Workflow: software explainer (how it works, architecture, value)
- **Activate:** director → `hyperframes` (`references/types/explainer.md`, `types/data.md` for charts) → `motion-video-director` (voiceover timing + sound). Long, narrated, research-heavy (> 3 min) → OpenMontage card instead.
- **Engine:** HyperFrames (Remotion blocked until the Node upgrade).
- **Inputs:** script or bullet outline; diagrams/flows from project docs (link via manifest); voiceover file (recorded) or approved TTS (OpenMontage Piper is local/free); glossary.
- **Steps:** script → beat sheet in `plan/beats.json` (one visual idea per beat) → storyboard approval → build diagrams as SVG/HTML scenes (no screenshots of sensitive admin views) → captions (`hyperframes/references/captions.md`) → loop steps 4–8.
- **Validate:** narration intelligible over music (MVD loudness checks), every diagram legible at phone size (≥ 28 px text), captions match audio.

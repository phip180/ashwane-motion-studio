# Card: Miftahul — Motion Video Director (MVD) · creative direction & production standards
- **Skill:** `motion-video-director` (Claude: `~/.claude/skills/motion-video-director`; Codex: `~/.agents/skills/motion-video-director` → same folder)
- **Studio role:** creative direction inside a production: style board, `TASTE.md` (approved look/motion/sound values), `plan/beats.json` cue sheet, preview discipline, final QA, and **sound design**. The studio's production memory files come from MVD.
- **Not:** the router (the `motion-studio` director routes). Its own renderer is a fallback engine only.
- **Activate when:** a production needs a style board or taste lock; any piece over ~15 s that gets sound; final QA of any production; footage edits too small for Herk.
- **Open first:** its `SKILL.md` §2–§5, then only the guide the phase needs: `reference/visual-design.md`, `reference/local-sound-workflow.md`, `reference/reference-and-delivery.md`, `reference/voiceover.md`.
- **Tools (CPU, local):** `scripts/preflight.py`, `scripts/preview.mjs` (MVD renderer only), `scripts/analyze_ref.py`, `scripts/procedural_sfx.py`, `scripts/verify_sfx.py` (SFX catalog integrity).
- **Engine (fallback):** `templates/render/` Canvas→FFmpeg (`new-production.sh --engine mvd-canvas`); frame size is set in `src/data.js`.
- **Inputs → outputs:** brief, references, voice file → TASTE.md, beats.json, SFX/mix WAV, QA notes.
- **Cost/privacy:** ElevenLabs SFX helper is paid and approval-gated (`--allow-paid-request`); default is procedural/local. `librosa`/`soundfile` missing → audio analysis scripts unavailable until approved install.

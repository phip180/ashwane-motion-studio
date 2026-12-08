# Card: /watch · reference study and editor-eye review
- **Skill:** `watch` (Claude Code plugin; install `/plugin marketplace add gAmUssA/watch-skill` then `/plugin install watch@watch-skill`; MIT). Call it as `/watch <url-or-path> <why you are watching>`.
- **Choose when:** (1) **before the style frame:** study every reference video the brief names (pacing, cuts/min, shot length, hook, transitions); (2) **at QA:** watch our own preview and final the way an editor would, then compare with the reference report. Always give the reason, it steers the report.
- **Open first:** nothing; the skill runs its own pipeline. For on-screen text, add `--resolution 1024`. For one passage, `--start`/`--end`.
- **Tools:** yt-dlp, ffmpeg, local whisper.cpp (captions first; Whisper only when there are none).
- **Inputs → outputs:** video URL or local mp4 → scene-change frames, pacing metrics, 0–10 s hook breakdown, transcript, `report.md`. Copy the numbers that matter (cuts/min, mean shot length, hook) into the production's `TASTE.md`; QA findings go in `LOG.md`.
- **Pairs with:** `tools/motion-audit.py` (still frames, freezes, % moving) and `tools/film-check.py`. /watch judges pacing and story, the tools measure movement and format; neither replaces the person listening.
- **Cost/privacy:** free and local by default. Never pass `--whisper groq|openai` (paid upload) without approval. Watching a client's private video stays local; do not ingest client material into a shared vault.

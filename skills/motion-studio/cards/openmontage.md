# Card: OpenMontage (the "Open Motion" member) · heavy-production pipeline
- **Location:** repo `~/OpenMontage` (not a skill). Enter with `cd ~/OpenMontage`; its `AGENTS.md`/`CLAUDE.md` point to `AGENT_GUIDE.md` (734 lines — read only the sections the phase needs: "Rule Zero", "Available Pipelines", "Mandatory Preflight", "Composition Runtimes").
- **Choose when:** research-led or narrated long-form, documentary montage, localisation/dubbing, podcast repurposing, avatar/talking-head pipelines, provider-generated footage, or multi-output schedules. Not for short motion pieces.
- **Pipelines:** `pipeline_defs/*.yaml` (animated-explainer, screen-demo, cinematic, clip-factory, localization-dub, …). Stage directors in `skills/pipelines/`.
- **Runtimes:** FFmpeg, HyperFrames, Remotion. Its rule: present Remotion **and** HyperFrames before locking `render_runtime`. **Remotion is unavailable here until Node ≥ 24.22.1** (installed 24.15.0) — say so when presenting.
- **Local & free:** Piper TTS, FFmpeg, HyperFrames. **Never** install `requirements-gpu.txt`; local video-generation models (LTX/Wan/Hunyuan/CogVideo) need a GPU.
- **Cost/privacy:** provider calls (TTS, image/video gen, avatars) are paid → approval + cost estimate first. Keep `.env` blank unless the person chooses providers.
- **Output:** `~/OpenMontage/projects/<id>/renders/final.mp4` → copy the final into the studio production's `renders/` and record it.

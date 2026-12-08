# Motion Studio

A video-production studio for coding agents (Claude Code and Codex). One director skill routes a request ("make a 20-second launch reel for my app") to the right workflow, engine and specialist, then walks it through brief → reference study (`/watch`) → style frame → preview → final → QA (`/watch` again, on our own render). Videos are HTML scenes rendered with [HyperFrames](https://hyperframes.heygen.com).

Built and used on a CPU-only laptop, so every render path is tuned for that: draft previews, sectioned finals that survive a stop, thermal guards.

## What's inside
| Folder | What |
|---|---|
| `skills/motion-studio/` | The director skill (`SKILL.md`) + one card per specialist skill/engine |
| `workflows/` | One playbook per deliverable: product showcase, promo/launch, software explainer, cinematic product, kinetic typography, logo reveal, tutorial/demo, social cut, experimental motion, **doodle explainer**, **energy reel**; `_shared-loop.md` is the common loop |
| `standards/` | Motion typography, render/export, sound, QA & privacy checklist, **style principles** (the quality bar) |
| `components/hyperframes/` | Reusable scenes: kinetic-title, headline-xl, editorial-line, word-reveal, glitch-word, ui-showcase, site-scroll, screen-flurry, work-wall, card-cascade, stat-counter, step-list, founder-card, lower-third, hud-frame, logo-reveal, end-lockup, light-ribbon, iris-wipe, ground-flip |
| `components/doodle/` | Doodle kit: marker-pen ink engine (draws paths, handwrites text), Caveat font, sample scenes and voice script |
| `components/reel/` | Energy-reel kit: beat grid, spring/zoom helpers, four scenes, synthesised sound effects |
| `brand/` | `tokens.css` (starter palette, fonts, safe zones) and `BRAND.md` — replace with your brand |
| `templates/` | Starter film and `BRIEF.md` |
| `tools/` | `new-production.sh`, `render.sh` (check/stills/preview/final/blur/reel/qa/deliver/loudness/master), `narrate.py` (voice-over → timed scenes), `music-cut.py`, `motion-audit.py`, `film-check.py`, `import-media.sh` (strips EXIF/GPS), `capture/` (full-render screenshot gate), `make-sfx.sh`, `studio-check.sh` |

## Requirements
- Node 22+, `ffmpeg`/`ffprobe`, Python 3 with `numpy`, `git`, the `hyperframes` CLI (`npm i -g hyperframes`).
- Agent skills: `hyperframes` (+ `hyperframes-cli`, `hyperframes-registry`, `media-use`) are needed; `motion-video-director`, `brag`, `openfilm`, `scroll-craft` and the edit-kit skills are optional specialists — the cards say when each is used.
- **`/watch` plugin** (Claude Code) for studying reference videos and reviewing renders like an editor: `/plugin marketplace add gAmUssA/watch-skill`, then `/plugin install watch@watch-skill`. Needs `yt-dlp`, `ffmpeg` and (for videos without captions) local whisper.cpp.
- Optional: Playwright for `tools/capture/` (`npm i playwright` in this folder, or set `PLAYWRIGHT_FROM`).

## Setup
```bash
git clone <this repo> ~/motion-studio && cd ~/motion-studio
mkdir -p ~/.claude/skills ~/.agents/skills
ln -s ~/motion-studio/skills/motion-studio ~/.claude/skills/motion-studio     # Claude Code
ln -s ~/motion-studio/skills/motion-studio ~/.agents/skills/motion-studio     # Codex
hyperframes skills                                                            # HyperFrames + GSAP skills for both agents
tools/studio-check.sh
```
Then make it yours: put your logo at `brand/logo.svg`, set your colours in `brand/tokens.css`, fill in `brand/BRAND.md`.

Optional environment:
| Variable | Default | Use |
|---|---|---|
| `MOTION_STUDIO_VAULT` | `~/Documents/Motion Notes` | Markdown/Obsidian notes vault for asset manifests, briefs and records (hub: `Projects/Motion Studio/Motion Studio.md`). Not required. |
| `MOTION_FINISH_DIR` | `~/Videos/motion-studio-finals` | Where finished films are copied |
| `MOTION_STUDIO_LOGO` | `brand/logo.svg` | Logo copied into new productions |
| `HF_WORKERS` | 3 | Render workers; raise it on a machine with cooling to spare |

## Make a video
From Claude Code or Codex:
> Use the motion-studio skill: make a 15-second landscape kinetic-typography title saying "Ideas that move". Draft only.

The director routes it, scaffolds `productions/<YYYY-MM>-<slug>/`, asks you to approve the brief, previews, and renders on request. Productions keep `HANDOFF.md`, `TASTE.md`, `PROGRESS.md` and `LOG.md`, so either agent can pick up where the other stopped.

**Doodle (whiteboard) explainer**, the hand-drawn, narrated kind (set up the voice first, see below):
```bash
tools/new-production.sh my-doodle --starter doodle --title "My doodle"
cd productions/*-my-doodle && python3 -I ../../tools/narrate.py && ../../tools/render.sh preview
```
That renders the sample (a pen writes a title, draws a lightbulb, then three steps) with its voice-over. Then write your own `plan/vo-script.txt` and scenes, following `workflows/doodle-explainer.md`.

Voice: `hyperframes tts` uses Kokoro, local and free. It needs a Python with Kokoro: `python3 -m venv ~/.venvs/kokoro && ~/.venvs/kokoro/bin/pip install kokoro-onnx soundfile`, then `export HYPERFRAMES_PYTHON=~/.venvs/kokoro/bin/python`. The first run downloads the voice model.

Energy reel cut to music:
```bash
tools/new-production.sh my-reel --engine hyperframes --format landscape --starter reel --title "My reel"
```
then follow `workflows/energy-reel.md`.

## Licences
Studio code, docs, components and sound effects: MIT (`LICENSE`). Third-party files keep their own licences:
Fonts: Figtree, Caveat and Noto Serif Display, SIL Open Font License (licence files next to them). GSAP (`components/reel/js/`) is under the GreenSock standard licence (free, including commercial use). The reel sound effects are synthesised by `tools/make-sfx.sh` and are free to use; swap in your own licensed sounds for a richer mix. Music is never included: record each song's licence in the brief.

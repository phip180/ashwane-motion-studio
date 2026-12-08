---
type: governance
title: MOTION-STUDIO
applies_to: Claude Code, Codex
---

# Motion Studio — governing document

Shared rules for every video made in this studio by Claude Code or Codex. Agents read this file whole; everything else is loaded only when a task needs it.

## 1. Sources of truth
| What | Where | Rule |
|---|---|---|
| Project knowledge, asset manifests, briefs, production records | Optional notes vault (Obsidian-style Markdown folder) at `$MOTION_STUDIO_VAULT` (default `~/Documents/Motion Notes`). Hub: `Projects/Motion Studio/Motion Studio.md` | Read and link; never edit raw source notes. Without a vault, keep the brief and records in the production folder. |
| Brand decisions | `brand/BRAND.md` + `brand/tokens.css` | Change only when the brand owner changes them; never invent brand rules. |
| Raw project source (apps, sites, repos) | wherever the person keeps them | Read-only. Never move, rename, write into or edit. |
| Collected visual assets | Paths in each asset manifest | Reference in place. Copy into a production with `tools/import-media.sh` (strips metadata, logs the copy) only what a render needs. |
| Standards, brand tokens, components, templates, tools | this repo | Change by commit; the person approves standard changes. |
| Working productions | `productions/<YYYY-MM>-<slug>/` | Media and caches are gitignored. |

## 2. One director
The `motion-studio` skill (`skills/motion-studio/SKILL.md`) routes every request. Specialists are activated by phase and never direct each other. **Miftahul** (`motion-video-director`) is the creative-direction and production-standards lead *inside* a production (taste lock, cue sheet, sound, QA); its own pipeline instructions apply only within the phase it is given. Same for OpenMontage's stage directors.

## 3. Team and engines
| Member | Studio role | Activated by |
|---|---|---|
| Miftahul (MVD) | Creative direction, TASTE/beats/QA, sound design; fallback Canvas engine | new look, sound, final QA |
| HyperFrames | Primary motion engine (typography, UI, logos, social) | default engine |
| OpenFilm | Editorial engine: human-editable timeline, footage cuts, NLE export | person wants to edit the cut / footage-heavy |
| OpenMontage ("Open Motion") | Heavy pipeline: research, narration, localisation, provider footage, long-form | research/narration/long-form briefs |
| Brag | Product marketing & launch story from a codebase | launch/promo with repo |
| Scroll Craft | Websites and scroll experiences (web output) | site/page requests; feeds Brag |
| /watch | Reference study and editor-eye review of our own renders (pacing, cuts/min, hook) | before every style frame; at QA |
| Herk Edit Kit | Footage & talking-head editing | real footage, transcripts |
| Remotion | Secondary engine — **blocked** until Node ≥ 24.22.1 | after approved upgrade |

One engine renders a given final. A production activates at most 4 skills.

## 4. Non-negotiables
1. **Privacy:** no passwords, keys, tokens, `.env` values, capability/admin URLs, customer or student records, identifiable children in any frame, caption, filename or log. Synthetic/demo data only. Manifest *Exclusions* are copied into every brief.
2. **Truth:** label prototypes; no claim beyond the evidence; a logo or mark that is not approved is shown as *proposed*.
3. **Assets:** use only assets cleared for use (client screens: hide client branding). Never delete, overwrite, move or rename source assets; never fabricate assets; never mark a manifest `reviewed` without listing real files.
4. **Cost:** no paid API calls, uploads, installs or model downloads without explicit approval per request.
5. **Hardware:** written for a CPU-only laptop: previews draft/15 fps; finals 1080p30 (60 for reels); `HF_WORKERS=3`; no GPU flags; telemetry off. Relax these only on a machine that can take it.
6. **Gates:** brief → style frame/storyboard → preview → final → QA → record. The person may waive gates explicitly.

## 5. Handover (Claude Code ⇄ Codex)
Each production keeps `HANDOFF.md` (owner, done, next step, open questions), `TASTE.md`, `PROGRESS.md`, `LOG.md`, `BRIEF.md`, `plan/beats.json`. An agent arriving reads those four files first and does not repeat recorded analysis. Before stopping it updates `HANDOFF.md` and appends one `LOG.md` line.

## 6. Where things are
`workflows/` (one per deliverable + `_shared-loop.md`) · `skills/motion-studio/cards/` (one per specialist) · `standards/` (motion-typography, render-export, sound, qa-privacy, **style-principles**) · `brand/` (BRAND.md, tokens.css) · `components/hyperframes/` · `components/reel/` · `templates/` · `tools/` · `docs/maintenance.md`.

## Delivery folder
Every finished video is copied — never moved or overwritten — to `$MOTION_FINISH_DIR` (default `~/Videos/motion-studio-finals`) as `<date> <production> - <file>.mp4`. `tools/render.sh final`, `master` and `deliver` do this.

## Style bar
`standards/style-principles.md`: 8 principles and the movement targets for energetic reels. Read it before any style frame; check renders against it before showing the person. Collect your own reference videos in the notes vault (`Projects/Motion Studio/References/`) and study techniques only — never copy their artwork.

---
name: motion-studio
description: Director of the Motion Studio. Use when asked to make, plan, edit or render a company video or motion graphic — product showcase, promo/ad, explainer, cinematic product piece, kinetic typography, logo/brand reveal, tutorial/demo, social clip, experimental motion — or when "Motion Studio", "motion graphics studio" or "motion graphics team" is named. Routes to the right specialist and engine; does not render by itself.
---

# Motion Studio — director

Studio root: `~/motion-studio` (wherever this repo is cloned) (call it `<studio>`). Governing rules: `<studio>/MOTION-STUDIO.md` (read once per session, ~70 lines).

## 1. Resume, never redo
If the request concerns an existing production in `<studio>/productions/`, read only that folder's `HANDOFF.md`, `TASTE.md`, `PROGRESS.md` and the last 20 lines of `LOG.md`, then continue from **Next step**. Do not re-audit skills, re-scan the notes or re-read specialist manuals already summarised there.

## 2. Route a new request (read nothing else first)
Match the deliverable to one row, open **only** that workflow file, and the cards it names in `cards/`.

| Deliverable | Workflow (`<studio>/workflows/`) |
|---|---|
| Product showcase from existing screenshots/recordings | `product-showcase.md` |
| Launch / promo / ad for a product with a codebase | `promo-launch.md` |
| Software explainer (concept, architecture, how it works) | `software-explainer.md` |
| Cinematic product presentation | `cinematic-product.md` |
| Kinetic typography | `kinetic-typography.md` |
| Animated logo / brand reveal | `logo-reveal.md` |
| Software tutorial / demo (step-by-step, footage or UI) | `tutorial-demo.md` |
| Social media cut (vertical/square, ≤ 60 s) | `social-video.md` |
| Doodle / whiteboard explainer (hand-drawn, narrated) | `doodle-explainer.md` |
| Energy reel cut to music, beat-locked (15–35 s, landscape) | `energy-reel.md` |
| Experimental motion / visual effects | `experimental-motion.md` |
| Website or scroll experience (not a video) | card `scroll-craft.md` only |
| Research-heavy, narrated long-form, localisation, provider footage | card `openmontage.md` only |

No match → ask one question: "Which of these is closest?" listing the rows.

## 3. Assets (notes vault is the source of truth, when there is one)
Asset index: `$MOTION_STUDIO_VAULT/Projects/Motion Studio/Motion Studio.md` (default vault `~/Documents/Motion Notes`). Read its table, then only the manifests of the projects in the brief. Never scan the person's project folders when a manifest exists; no vault → ask the person which files to use; if a manifest says `status: not-started`, tell the person and ask before capturing anything. Copy **Exclusions** from each manifest into the brief.

## 4. Start the production
```bash
<studio>/tools/new-production.sh <kebab-slug> --engine hyperframes|mvd-canvas|openfilm|none --format landscape|portrait|square --title "<Title>"
```
Fill `BRIEF.md` (routing, ≤ 4 skills, engine + why, final-render owner) and get approval before building. If there is a notes vault, record the brief there too (`Projects/Motion Studio/Briefs/`).

## 5. Activate specialists by phase, one at a time
Load a specialist skill only when its phase starts; name it in `HANDOFF.md` as **Current owner**. `watch` (`/watch`, Claude Code plugin) studies references and reviews renders. Skill names are the same in Claude Code and Codex: `motion-video-director`, `hyperframes` (+ `hyperframes-cli`, `hyperframes-registry`, `media-use`), `brag`, `openfilm`, `scroll-craft`, Herk `edit-video` / `short-form-edit` / `video-storytelling`. OpenMontage is not a skill: work inside `~/OpenMontage` per its card.
When a specialist's own instructions claim the director/orchestrator role (Miftahul §3, OpenMontage `AGENT_GUIDE.md`), apply them only inside the assigned phase.

## 6. Gates (person may waive explicitly)
Brief → reference study (`/watch`, card `watch.md`) → style frame/storyboard → range preview (`tools/render.sh check` + `stills`, then `preview`) → final (`tools/render.sh final <name> <v>`) → QA (`standards/qa-privacy.md` + `/watch` on the final) → production record (notes vault, or `PROGRESS.md`).

## 7. Handover between agents (Claude Code ⇄ Codex)
Before stopping, always update `HANDOFF.md` (owner, done, next step, open questions) and append one line to `LOG.md`. The next agent starts at §1.

## Hard rules
CPU only (no `--gpu`, no GPU models). `HYPERFRAMES_NO_TELEMETRY=1` for every HyperFrames call (`tools/render.sh` sets it). No paid calls, uploads, installs or model downloads without approval. Never move, rename or overwrite source assets. An unapproved logo is shown as *proposed*.

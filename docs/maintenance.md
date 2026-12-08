# Maintaining and extending the studio

## Health check (run after any change)
```bash
~/motion-studio/tools/studio-check.sh          # tools, skills for both agents, studio files, notes vault
python3 ~/motion-studio/tools/check-manifests.py   # notes-vault side only (MOTION_STUDIO_VAULT)
```
Agent discovery, offline and free: `cd ~/motion-studio && codex debug prompt-input | grep motion-studio` (Codex). In Claude Code the skill list shows `motion-studio` in any session.

## How the pieces are installed
| Piece | Where | Claude Code | Codex |
|---|---|---|---|
| Director skill | `~/motion-studio/skills/motion-studio/` | symlink into `~/.claude/skills/motion-studio` | symlink into `~/.agents/skills/motion-studio` (Codex follows symlinks) |
| Studio rules | `~/motion-studio/AGENTS.md` | `CLAUDE.md` → `@AGENTS.md` | `AGENTS.md` (loaded when the working directory is the studio) |
| Specialist skills (HyperFrames family, motion-video-director, brag, openfilm, scroll-craft, edit-video …) | installed separately from their own sources | `~/.claude/skills/` | `~/.codex/skills/` or `~/.agents/skills/` |

The studio never edits a specialist's own installation; cards in `skills/motion-studio/cards/` say when to call each one. `studio-check.sh` marks missing specialists as optional.

## Render-safe scene scripting (learned 2026-11-30)
- Scene scripts may set `textContent`, `style.*` and attributes on elements that exist in the source markup. Nodes injected with `innerHTML` and `var()` colours on injected nodes are lost or unresolved at render time even though the Studio preview shows them. Put every span you need in the markup; resolve tokens with `getComputedStyle(document.documentElement)` and apply literal values.
- Animated numbers (timecodes, counters): tween ONE registered `<number>` custom property linearly and derive integers in CSS (`@property … <integer>` + `calc(x - 0.4999)`, `mod()`), shown with `counter()`. `steps()` eases and repeat loops gave off-by-one digits at whole seconds.
- Nested media: a `<video data-start>` must not sit inside another element with `data-start` (check error `video_nested_in_timed_element`); time the siblings instead and toggle the wrapper with `tl.set(visibility)`.
- The `check` command's `line_unread` floor applies to the closing line too (≈ 2.85 s for 11 words): budget end cards accordingly.

## Common changes
- **New workflow:** add `workflows/<name>.md` (Activate · Engine · Inputs · Steps · Validate · CPU), add one row to the table in `skills/motion-studio/SKILL.md`, run `studio-check.sh` (it fails on unresolved references).
- **New specialist:** add `skills/motion-studio/cards/<name>.md` (≤ 25 lines: skill name, choose-when, open-first, tools, inputs→outputs, cost/privacy), add it to MOTION-STUDIO §3 and `studio-check.sh`'s skill list.
- **New component:** add `components/hyperframes/<name>.html` following the existing files (one `<template>`, unique composition id, ids prefixed, `fromTo` tweens, tokens for sizes/colours, variables for copy/media). Prove it: scaffold a throwaway production, mount it, `tools/render.sh check` must be `ok` with no warnings in all three formats, look at `stills`. Add it to the copy loop in `tools/new-production.sh`.
- **Brand change:** update `brand/tokens.css` + `brand/BRAND.md` only after the brand owner changes the brand. Existing productions keep their own copied tokens.
- **Photos/video into a production:** only via `tools/import-media.sh` (strips EXIF/GPS, verifies, logs); never copy originals directly.
- **New captures:** always through `tools/capture/capture.mjs` (full-render gate, see `tools/capture/README.md`); keep only exit-0 captures.
- **New project manifest / refresh:** copy an existing manifest in the notes vault (`Projects/Motion Studio/Asset Manifests/`), list real files only, keep `reviewed: none` until the person confirms; add a row to the hub; run `check-manifests.py`.

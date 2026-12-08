#!/usr/bin/env bash
# Studio doctor (read-only): tools, skills for both agents, notes vault, components. Exit 1 if anything required is missing.
STUDIO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VAULT="${MOTION_STUDIO_VAULT:-$HOME/Documents/Motion Notes}"
fail=0
ok()   { printf '  ✓ %s\n' "$*"; }
bad()  { printf '  ✗ %s\n' "$*"; fail=1; }
warn() { printf '  ! %s\n' "$*"; }

echo "Tools"
for t in node ffmpeg ffprobe hyperframes git python3; do
  command -v "$t" >/dev/null && ok "$t $($t --version 2>&1 | head -1 | cut -c1-60)" || bad "$t missing"
done
nv=$(node -v 2>/dev/null | tr -d v); IFS=. read -r a b c <<<"$nv"
if (( a > 24 || (a == 24 && b >= 22) )); then ok "Node $nv ≥ 24.22.1: Remotion usable"; else warn "Node $nv < 24.22.1: Remotion blocked (see cards/remotion.md)"; fi
[ -x "$HOME/OpenMontage/.venv/bin/python" ] && ok "OpenMontage venv" || warn "OpenMontage venv missing"
ls "$HOME"/.cache/ms-playwright/chromium-* >/dev/null 2>&1 && ok "Playwright Chromium cache" || warn "no Playwright Chromium in ~/.cache/ms-playwright"
{ [ -n "${PLAYWRIGHT_FROM:-}" ] || [ -d "$STUDIO/node_modules/playwright" ]; } && ok "Playwright package" || warn "Playwright package missing: npm i playwright in the studio, or set PLAYWRIGHT_FROM (tools/capture)"
[ -d "$HOME/.openfilm" ] && ok "OpenFilm data dir" || warn "OpenFilm browser not downloaded yet (first 'openfilm open' fetches ~100 MB; ask first)"

echo "Skills (Claude Code: ~/.claude/skills · Codex: ~/.codex/skills + ~/.agents/skills)"
for s in motion-studio motion-video-director hyperframes hyperframes-cli hyperframes-registry media-use brag openfilm scroll-craft edit-video short-form-edit video-storytelling; do
  c=no; x=no
  [ -f "$HOME/.claude/skills/$s/SKILL.md" ] && c=yes
  { [ -f "$HOME/.codex/skills/$s/SKILL.md" ] || [ -f "$HOME/.agents/skills/$s/SKILL.md" ]; } && x=yes
  if [[ $c == yes || $x == yes ]]; then ok "$s (claude=$c codex=$x)"
  elif [[ $s == motion-studio || $s == hyperframes ]]; then bad "$s not installed (required)"
  else warn "$s not installed (optional specialist)"; fi
done

ls "$HOME"/.claude/plugins/cache/*/watch/*/SKILL.md >/dev/null 2>&1 && ok "watch plugin (/watch)" || warn "watch plugin missing: /plugin marketplace add gAmUssA/watch-skill, then /plugin install watch@watch-skill"

echo "Studio files"
for f in MOTION-STUDIO.md AGENTS.md CLAUDE.md skills/motion-studio/SKILL.md brand/tokens.css templates/hyperframes/index.html templates/BRIEF.md \
         components/hyperframes/kinetic-title.html components/hyperframes/ui-showcase.html components/hyperframes/logo-reveal.html components/hyperframes/lower-third.html; do
  [ -f "$STUDIO/$f" ] && ok "$f" || bad "$f missing"
done
for w in $(grep -o '`[a-z-]*\.md`' "$STUDIO/skills/motion-studio/SKILL.md" | tr -d '`' | sort -u); do
  [ -f "$STUDIO/workflows/$w" ] || [ -f "$STUDIO/skills/motion-studio/cards/$w" ] || bad "director references missing file: $w"
done
ok "director references resolve"

echo "Notes vault (optional)"
if [ -f "$VAULT/Projects/Motion Studio/Motion Studio.md" ]; then ok "notes hub: $VAULT"; python3 -I "$STUDIO/tools/check-manifests.py" --vault "$VAULT" | sed 's/^/  /' || fail=1
else warn "no notes vault at $VAULT (optional; set MOTION_STUDIO_VAULT, see README)"; fi
[ -f "$STUDIO/brand/logo.svg" ] && ok "brand/logo.svg" || warn "no brand/logo.svg (logo scenes need one)"

echo; [[ $fail == 0 ]] && echo "STUDIO OK" || echo "STUDIO HAS PROBLEMS"
exit $fail

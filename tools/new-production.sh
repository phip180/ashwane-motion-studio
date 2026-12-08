#!/usr/bin/env bash
# Create a studio production folder. Never overwrites: refuses if the target exists.
#
#   tools/new-production.sh <slug> [--engine hyperframes|mvd-canvas|openfilm|none]
#                                  [--format landscape|portrait|square] [--logo <file>] [--title "<title>"] [--starter standard|reel|doodle]
#
# Always writes: BRIEF.md, TASTE.md, PROGRESS.md, LOG.md, HANDOFF.md, plan/beats.json
# hyperframes : official `hyperframes init` scaffold + studio template, components, brand tokens, logo, placeholder screen
# --starter doodle (hyperframes, landscape): whiteboard doodle explainer kit from components/doodle/. Workflow: workflows/doodle-explainer.md
# --starter reel (hyperframes, landscape): the energy reel kit from components/reel/ instead of the standard scenes. Workflow: workflows/energy-reel.md
# mvd-canvas  : Miftahul (MVD) deterministic Canvas renderer starter in src/
# openfilm    : empty OpenFilm project folder (assets/); open it with the pinned OpenFilm command in HANDOFF.md
# none        : planning-only (Scroll Craft site, OpenMontage pipeline, brief or storyboard work)
set -euo pipefail

STUDIO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VAULT="${MOTION_STUDIO_VAULT:-$HOME/Documents/Motion Notes}"
DEFAULT_LOGO="${MOTION_STUDIO_LOGO:-$STUDIO/brand/logo.svg}"
MVD="${MVD_SKILL:-$HOME/.claude/skills/motion-video-director}"
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_UPDATE_CHECK=1

slug="${1:-}"; shift || true
[[ "$slug" =~ ^[a-z0-9][a-z0-9-]{1,60}$ ]] || { echo "usage: $0 <kebab-slug> [--engine E] [--format F] [--logo FILE] [--title T]" >&2; exit 2; }
engine=hyperframes; format=landscape; logo="$DEFAULT_LOGO"; title="$slug"; starter=standard
while [[ $# -gt 0 ]]; do
  case "$1" in
    --engine) engine="$2"; shift 2;;
    --format) format="$2"; shift 2;;
    --logo) logo="$2"; shift 2;;
    --title) title="$2"; shift 2;;
    --starter) starter="$2"; shift 2;;
    *) echo "unknown option: $1" >&2; exit 2;;
  esac
done
case "$format" in
  landscape) W=1920; H=1080;; portrait) W=1080; H=1920;; square) W=1080; H=1080;;
  *) echo "format must be landscape|portrait|square" >&2; exit 2;;
esac

[[ "$starter" == standard || "$starter" == reel || "$starter" == doodle ]] || { echo "starter must be standard|reel|doodle" >&2; exit 2; }
[[ "$starter" != standard && ( "$engine" != hyperframes || "$format" != landscape ) ]] && { echo "the reel and doodle starters are hyperframes, landscape only" >&2; exit 2; }

dir="$STUDIO/productions/$(date +%Y-%m)-$slug"
[[ -e "$dir" ]] && { echo "refusing: $dir already exists" >&2; exit 1; }
today="$(date +%F)"; now="$(date '+%F %H:%M')"

mkdir -p "$dir/plan"
case "$engine" in
  hyperframes)
    command -v hyperframes >/dev/null || { echo "hyperframes CLI not found (see standards/render-export.md)" >&2; exit 1; }
    hyperframes init "$dir/.hf-init" --example blank --non-interactive --skip-skills --resolution "$format" >/dev/null
    shopt -s dotglob; mv "$dir/.hf-init/"* "$dir/"; shopt -u dotglob; rmdir "$dir/.hf-init"
    if [[ "$starter" == doodle ]]; then
      K="$STUDIO/components/doodle"; mkdir -p "$dir/assets/js" "$dir/assets/fonts" "$dir/assets/media" "$dir/compositions"
      cp "$K/index.html" "$dir/index.html"; cp "$K"/js/* "$dir/assets/js/"; cp "$K"/fonts/* "$dir/assets/fonts/"
      cp "$K"/compositions/*.html "$dir/compositions/"; cp "$K"/plan/* "$dir/plan/"; logo_note="doodle starter, no logo copied"
    elif [[ "$starter" == reel ]]; then
      K="$STUDIO/components/reel"; mkdir -p "$dir/assets/brand" "$dir/assets/takes" "$dir/assets/shots" "$dir/compositions"
      cp "$K/index.html" "$dir/index.html"; cp -r "$K/js" "$K/fonts" "$K/sfx" "$dir/assets/"; cp "$K/film.css" "$dir/assets/brand/film.css"
      cp "$K"/compositions/*.html "$dir/compositions/"; cp "$K"/plan/* "$dir/plan/"; sed -i "s/\"name\": \"reel\"/\"name\": \"$slug\"/" "$dir/plan/reel.json"
      python3 "$dir/plan/sync.py" >/dev/null; logo_note="energy reel starter, no logo copied"
    else
      sed -e "s/__W__/$W/g" -e "s/__H__/$H/g" "$STUDIO/templates/hyperframes/index.html" > "$dir/index.html"
      mkdir -p "$dir/compositions" "$dir/assets/brand" "$dir/assets/shots" "$dir/assets/media"
      for c in kinetic-title:title ui-showcase:showcase logo-reveal:logo lower-third:lower founder-card:founder screen-flurry:flurry headline-xl:headline work-wall:wall site-scroll:site step-list:steps end-lockup:end ground-flip:flip; do
        sed -e "s/data-width=\"1920\" data-height=\"1080\"/data-width=\"$W\" data-height=\"$H\"/" \
          "$STUDIO/components/hyperframes/${c%%:*}.html" > "$dir/compositions/${c##*:}.html"
      done
      cp "$STUDIO/brand/tokens.css" "$dir/assets/brand/tokens.css"
      mkdir -p "$dir/assets/fonts" && cp "$STUDIO"/brand/fonts/*.ttf "$dir/assets/fonts/" && sed -i 's#url("fonts/#url("../fonts/#' "$dir/assets/brand/tokens.css"
      cp "$STUDIO/templates/hyperframes/placeholder-screen.svg" "$dir/assets/shots/screen.svg"
      cp "$STUDIO/templates/hyperframes/placeholder-portrait.svg" "$dir/assets/media/portrait-placeholder.svg"
      if [[ -f "$logo" ]]; then cp "$logo" "$dir/assets/brand/logo.svg"; logo_note="copied logo from \`$logo\`"
      else logo_note="NO LOGO: $logo not found; add assets/brand/logo.svg"; fi
    fi
    open_cmd="hyperframes preview   # Studio preview; then tools/render.sh preview|final"
    [[ "$starter" == reel ]] && open_cmd="read workflows/energy-reel.md, then tools/music-cut.py find <song>"
    [[ "$starter" == doodle ]] && open_cmd="read workflows/doodle-explainer.md, write plan/vo-script.txt, then python3 -I tools/narrate.py"
    ;;
  mvd-canvas)
    [[ -d "$MVD/templates/render" ]] || { echo "MVD skill not found at $MVD" >&2; exit 1; }
    cp -r "$MVD/templates/render" "$dir/src"
    printf '{\n  "name": "%s",\n  "private": true,\n  "type": "module"\n}\n' "$slug" > "$dir/package.json"
    mkdir -p "$dir/.mvd" "$dir/assets"
    printf '{\n  "toolkit_dir": "%s"\n}\n' "$HOME/herk-edit-kit" > "$dir/.mvd/config.json"
    logo_note="no logo copied (Canvas starter); frame size and duration are set in src/data.js, --format is not applied"
    open_cmd="node src/render.js --from 0 --to 3 --fps 4 --scale 0.25 --out cache/smoke-v1 --jpg"
    ;;
  openfilm)
    mkdir -p "$dir/assets"; logo_note="no logo copied"
    open_cmd="npx -y openfilm@0.5.0 open .   # pinned; read \`npx -y openfilm@0.5.0 skill film\` first"
    ;;
  none) logo_note="planning only"; open_cmd="(no engine yet: the director picks one in BRIEF.md)";;
  *) echo "engine must be hyperframes|mvd-canvas|openfilm|none" >&2; exit 2;;
esac

if [[ -f "$MVD/templates/TASTE.md" ]]; then cp "$MVD/templates/TASTE.md" "$dir/TASTE.md"
else printf '# TASTE – %s\n\n(approved look, motion and sound values)\n' "$title" > "$dir/TASTE.md"; fi
sed -e "s/{{TITLE}}/$title/g" -e "s/{{DATE}}/$today/g" -e "s/{{SLUG}}/$(basename "$dir")/g" \
    -e "s/{{ENGINE}}/$engine/g" -e "s/{{FORMAT}}/$format ${W}x${H}/g" "$STUDIO/templates/BRIEF.md" > "$dir/BRIEF.md"
cat > "$dir/PROGRESS.md" <<EOF
# Progress — $title
| Gate | Status | Evidence |
|---|---|---|
| Brief approved | pending | BRIEF.md |
| Style frame / storyboard approved | pending | |
| Range previews clean | pending | cache/ |
| Final render + QA | pending | renders/ |
| Production record in notes | pending | |
EOF
cat > "$dir/LOG.md" <<EOF
# Log — $title
- $now · scaffolded by tools/new-production.sh · engine=$engine · format=$format ${W}x${H} · $logo_note
EOF
cat > "$dir/HANDOFF.md" <<EOF
# Handoff — $title
Read this file, then TASTE.md, PROGRESS.md and the last 20 lines of LOG.md. Do not re-analyse anything already recorded.

- **Engine:** $engine · **Format:** $format ${W}x${H}
- **Next command:** \`$open_cmd\`
- **Current owner:** (agent + phase)
- **Done:**
- **Next step:**
- **Open questions for the person:**
- **Do not touch:** approved scenes listed in TASTE.md
EOF
[[ "$starter" == reel ]] || printf '{\n  "fps": 30,\n  "events": []\n}\n' > "$dir/plan/beats.json"
echo "$dir"

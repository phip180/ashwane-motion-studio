#!/usr/bin/env python3
"""Validate the vault side of the studio (read-only).

Checks every wikilink and source path in the Motion Studio hub and asset manifests resolves to a real
file, every manifest has the required sections and frontmatter, and the hub lists every manifest.
Usage: python3 tools/check-manifests.py [--vault PATH]     Exit 1 on any broken link or missing section.
"""
import os, re, sys
from pathlib import Path

vault = Path(sys.argv[sys.argv.index("--vault") + 1]) if "--vault" in sys.argv else Path(os.environ.get("MOTION_STUDIO_VAULT", Path.home() / "Documents/Motion Notes"))
hub = vault / "Projects/Motion Studio/Motion Studio.md"
mdir = vault / "Projects/Motion Studio/Asset Manifests"
SECTIONS = ["## Description", "## Screenshots", "## Screen recordings", "## Logos and branding",
            "## Key interfaces and interactions", "## Illustrations, graphics, media", "## Missing assets",
            "## Video-production potential", "## Exclusions — never show", "## Links"]
FRONT = ["type: asset-manifest", "status:", "reviewed:", "asset_count:", "source_folder:"]

def resolve(link: str) -> bool:
    target = link.split("|")[0].split("#")[0].strip().rstrip("\\")
    p = vault / target
    return p.exists() or p.with_suffix(".md").exists() or (vault / (target + ".md")).exists()

errors, links_checked = [], 0
files = [hub] + sorted(mdir.glob("*.md"))
for f in files:
    if not f.exists():
        errors.append(f"missing file: {f}"); continue
    t = f.read_text(encoding="utf-8")
    for link in re.findall(r"\[\[([^\]]+)\]\]", t):
        links_checked += 1
        if not resolve(link):
            errors.append(f"{f.name}: broken link [[{link}]]")
    if f.parent == mdir:
        for s in SECTIONS:
            if s not in t: errors.append(f"{f.name}: missing section '{s}'")
        for k in FRONT:
            if k not in t: errors.append(f"{f.name}: missing frontmatter '{k}'")
        m = re.search(r'^source_folder: "(.+)"$', t, re.M)
        if m and not Path(m.group(1)).is_dir():
            errors.append(f"{f.name}: source_folder not found: {m.group(1)}")
        st = re.search(r"^status: (\S+)", t, re.M); rv = re.search(r"^reviewed: (\S+)", t, re.M)
        if st and st.group(1) == "reviewed" and rv and rv.group(1) == "none":
            errors.append(f"{f.name}: status reviewed but no review date")
hub_text = hub.read_text(encoding="utf-8") if hub.exists() else ""
for m in sorted(mdir.glob("*.md")):
    if f"Asset Manifests/{m.stem}" not in hub_text:
        errors.append(f"hub does not list manifest {m.stem}")

print(f"files: {len(files)} · wikilinks checked: {links_checked} · problems: {len(errors)}")
for e in errors: print("  ✗", e)
sys.exit(1 if errors else 0)

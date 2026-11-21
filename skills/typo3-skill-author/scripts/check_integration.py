#!/usr/bin/env python3
"""Check a new TYPO3 skill against the local conventions and the installed skills.

Complements the upstream validator (structure, README, evals, links) with
checks that only make sense in this skills directory.

Usage: check_integration.py <skill_dir> [--skills-dir ~/.claude/skills]
Exit code 1 on errors, 0 otherwise (warnings do not fail).
"""
import argparse
import os
import re
import sys
from pathlib import Path

NOT_SKILLS = {"typo3-cms-extension", "typo3-rector", "typo3-fractor"}
SKILL_REF = re.compile(r"`(typo3-[a-z0-9-]+)`")
PACKAGE = re.compile(r"\b([a-z0-9][a-z0-9_.-]*/[a-z0-9][a-z0-9_.-]*)\b")
IGNORED_PACKAGES = {"typo3/cms-core", "typo3/cms", "and/or"}


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}
    data, key = {}, None
    for line in m.group(1).splitlines():
        km = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if km:
            key = km.group(1)
            data[key] = km.group(2).strip().strip('"')
        elif key:
            data[key] += " " + line.strip()
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("skill_dir")
    ap.add_argument("--skills-dir", default="~/.claude/skills")
    args = ap.parse_args()
    skill = Path(args.skill_dir).expanduser().resolve()
    skills_dir = Path(args.skills_dir).expanduser().resolve()
    errors, warnings = [], []

    skill_md = skill / "SKILL.md"
    if not skill_md.is_file():
        sys.exit(f"ERROR: {skill_md} not found")
    text = skill_md.read_text(encoding="utf-8")
    fm = frontmatter(text)
    name = fm.get("name", "")

    if name != skill.name:
        errors.append(f"name '{name}' differs from folder '{skill.name}'")
    if not name.startswith("typo3-"):
        warnings.append("name does not start with 'typo3-'")
    if not fm.get("license"):
        errors.append("license field missing")
    elif fm.get("license") != "CC-BY-4.0":
        warnings.append(f"license is '{fm.get('license')}', upstream uses CC-BY-4.0 — fine if intended")
    if not fm.get("compatibility"):
        errors.append("compatibility field missing")
    if "Do not use" not in fm.get("description", "") and "Not for" not in fm.get("description", ""):
        warnings.append("description has no near-miss boundary ('Do not use for …')")
    if "Complete when" not in text:
        warnings.append("workflow steps have no 'Complete when' criteria")
    if "## Safety" not in text:
        warnings.append("no '## Safety' section")

    sources = skill / "references" / "sources.md"
    if not sources.is_file():
        errors.append("references/sources.md (evidence log) missing")
    else:
        st = sources.read_text(encoding="utf-8")
        if not re.search(r"^Verified:", st, re.M):
            errors.append("sources.md has no 'Verified:' line")
        if not re.search(r"^Practical test:", st, re.M):
            errors.append("sources.md has no 'Practical test:' line")
        if "references/sources.md" not in text:
            errors.append("sources.md is not linked from SKILL.md")

    unverified = len(re.findall(r"(?<![\"`])Unverified", text))
    for ref in (skill / "references").glob("*.md") if (skill / "references").is_dir() else []:
        unverified += len(re.findall(r"(?<![\"`])Unverified", ref.read_text(encoding="utf-8")))
    if unverified:
        warnings.append(f"{unverified} 'Unverified' marker(s) left — resolve or keep deliberately")

    # skill references must resolve
    all_text = "\n".join(p.read_text(encoding="utf-8") for p in skill.rglob("*.md"))
    if not skills_dir.is_dir():
        sys.exit(f"ERROR: skills directory {skills_dir} not found (use --skills-dir)")
    installed = {d.name for d in skills_dir.iterdir() if (d / "SKILL.md").is_file()}
    for ref in sorted(set(SKILL_REF.findall(all_text)) - NOT_SKILLS - {name}):
        if ref not in installed:
            errors.append(f"referenced skill `{ref}` is not installed")

    # duplicates / overlaps with installed skills
    if name in installed and (skills_dir / name).resolve() != skill:
        errors.append(f"a different skill named '{name}' is already installed")
    own_packages = set(PACKAGE.findall(fm.get("description", ""))) - IGNORED_PACKAGES
    for other in sorted(installed - {name}):
        ofm = frontmatter((skills_dir / other / "SKILL.md").read_text(encoding="utf-8"))
        shared = own_packages & set(PACKAGE.findall(ofm.get("description", "")))
        if shared:
            warnings.append(f"overlap with `{other}` (both mention {', '.join(sorted(shared))}) — check boundaries")

    for w in warnings:
        print(f"WARNING: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    print(f"RESULT: {len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

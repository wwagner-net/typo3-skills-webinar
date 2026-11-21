#!/usr/bin/env python3
"""Compare local TYPO3 skills with the upstream plugin repositories.

Read-only with respect to the skills directory: it only clones/fetches the
upstream repositories into a work directory and prints a classification.

Usage:
  compare_upstream.py --workdir DIR [--state sync-state.json] [--json]
"""
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_STATE = HERE.parent / "references" / "sync-state.json"

IGNORED_NAMES = {".DS_Store", "README.md", "openai.yaml"}
IGNORED_DIRS = {"evals", "__pycache__", ".git"}
RISKY = re.compile(
    r"curl |wget |rm -rf|base64 |\beval\b|/dev/tcp|authorized_keys|sudo |git push|"
    r"nc -|mkfifo|chmod 777|\.ssh/id_"
)
EXEC_SUFFIXES = {".sh", ".py", ".php", ".js", ".ts", ".mjs", ".rb", ".pl"}


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def sync_clone(url, target):
    if (target / ".git").is_dir():
        run(["git", "fetch", "-q", "--depth", "200", "origin"], cwd=target)
        branch = run(["git", "rev-parse", "--abbrev-ref", "origin/HEAD"], cwd=target)
        run(["git", "reset", "-q", "--hard", branch], cwd=target)
    else:
        run(["git", "clone", "-q", "--depth", "200", url, str(target)])
    return run(["git", "rev-parse", "HEAD"], cwd=target)


def changed_since(repo, commit, skills_path):
    """Skill names touched upstream since commit; None if commit unknown."""
    if not commit:
        return None
    try:
        run(["git", "cat-file", "-e", commit + "^{commit}"], cwd=repo)
    except subprocess.CalledProcessError:
        return None
    out = run(["git", "diff", "--name-only", commit, "HEAD", "--", skills_path], cwd=repo)
    names = set()
    for line in out.splitlines():
        parts = Path(line).parts
        if len(parts) > 1:
            names.add(parts[1])
    return names


def content_files(skill_dir):
    files = {}
    for p in sorted(skill_dir.rglob("*")):
        if not p.is_file() or p.name in IGNORED_NAMES:
            continue
        rel = p.relative_to(skill_dir)
        if any(part in IGNORED_DIRS for part in rel.parts):
            continue
        files[str(rel)] = p
    return files


def read_lines(path):
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        return []


def diff_counts(local_dir, remote_dir):
    lf, rf = content_files(local_dir), content_files(remote_dir)
    removed = added = 0
    only_local, only_remote = [], []
    for rel in sorted(set(lf) | set(rf)):
        a = read_lines(lf[rel]) if rel in lf else []
        b = read_lines(rf[rel]) if rel in rf else []
        if rel not in rf:
            only_local.append(rel)
        if rel not in lf:
            only_remote.append(rel)
        for line in difflib.unified_diff(a, b, lineterm="", n=0):
            if line.startswith("-") and not line.startswith("---"):
                removed += 1
            elif line.startswith("+") and not line.startswith("+++"):
                added += 1
    return removed, added, only_local, only_remote


def skill_lines(skill_dir):
    p = skill_dir / "SKILL.md"
    return len(read_lines(p)) if p.is_file() else 0


def risky_hits(skill_dir):
    hits = []
    for p in sorted(skill_dir.rglob("*")):
        if p.is_file() and (p.suffix in EXEC_SUFFIXES or os.access(p, os.X_OK)):
            for no, line in enumerate(read_lines(p), 1):
                if RISKY.search(line):
                    hits.append(f"{p.relative_to(skill_dir)}:{no}: {line.strip()[:120]}")
    return hits


def classify(removed, added, local_lines, remote_lines):
    if removed == 0 and added == 0:
        return "IDENTICAL"
    if removed <= 3:
        return "ADDITIONS"
    shrink = remote_lines < 0.6 * local_lines if local_lines else False
    if removed > 60 or shrink:
        return "HEAVY_CHANGE"
    return "REWORDED"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True, help="directory for upstream clones (scratch)")
    ap.add_argument("--state", default=str(DEFAULT_STATE))
    ap.add_argument("--skills-dir", help="override skills_dir from the state file")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    state = json.loads(Path(args.state).read_text())
    skills_dir = Path(os.path.expanduser(args.skills_dir or state["skills_dir"]))
    if not skills_dir.is_dir():
        sys.exit(f"ERROR: skills directory {skills_dir} not found (use --skills-dir)")
    workdir = Path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    renames = state.get("renames", {})
    decisions = state.get("decisions", {})
    local_only = set(state.get("local_only", {}))

    rows, seen_local, heads = [], set(), {}
    for up in state["upstreams"]:
        repo = workdir / up["key"]
        heads[up["key"]] = sync_clone(up["url"], repo)
        changed = changed_since(repo, up.get("last_synced_commit"), up["skills_path"])
        for remote_dir in sorted((repo / up["skills_path"]).iterdir()):
            if not (remote_dir / "SKILL.md").is_file():
                continue
            name = remote_dir.name
            old_names = [o for o, n in renames.items() if n == name]
            local_name = name if (skills_dir / name).is_dir() else next(
                (o for o in old_names if (skills_dir / o).is_dir()), None)
            row = {"upstream": up["key"], "remote": name, "local": local_name,
                   "changed_since_sync": None if changed is None else name in changed,
                   "decision": decisions.get(name, {}).get("choice"),
                   "remote_dir": str(remote_dir)}
            if local_name is None:
                row.update(status="NEW", risky=risky_hits(remote_dir))
            else:
                seen_local.add(local_name)
                ld = skills_dir / local_name
                rem, add, ol, orr = diff_counts(ld, remote_dir)
                ll, rl = skill_lines(ld), skill_lines(remote_dir)
                row.update(status=classify(rem, add, ll, rl), removed=rem, added=add,
                           skill_md_lines=f"{ll}->{rl}", only_local=ol, only_remote=orr,
                           rename_pending=local_name != name,
                           risky=risky_hits(remote_dir) if orr else [])
            rows.append(row)

    orphans = sorted(
        d.name for d in skills_dir.iterdir()
        if d.is_dir() and d.name.startswith("typo3-") and d.name not in seen_local
        and d.name not in local_only)

    result = {"heads": heads, "rows": rows, "orphans": orphans}
    if args.json:
        print(json.dumps(result, indent=2))
        return

    print("Upstream heads:")
    for k, v in heads.items():
        print(f"  {k}: {v}")
    print()
    print("| status | remote | local | -/+ | SKILL.md | changed since sync | decision | notes |")
    print("|---|---|---|---|---|---|---|---|")
    order = {"NEW": 0, "HEAVY_CHANGE": 1, "REWORDED": 2, "ADDITIONS": 3, "IDENTICAL": 4}
    for r in sorted(rows, key=lambda r: (order[r["status"]], r["remote"])):
        notes = []
        if r.get("rename_pending"):
            notes.append(f"rename {r['local']} -> {r['remote']}")
        if r.get("only_local"):
            notes.append("only local: " + ", ".join(r["only_local"]))
        if r.get("risky"):
            notes.append(f"{len(r['risky'])} risky script line(s)")
        csync = {None: "unknown", True: "yes", False: "no"}[r["changed_since_sync"]]
        pm = f"-{r['removed']}/+{r['added']}" if "removed" in r else ""
        print(f"| {r['status']} | {r['remote']} | {r['local'] or ''} | {pm} | "
              f"{r.get('skill_md_lines', '')} | {csync} | {r['decision'] or ''} | {'; '.join(notes)} |")
    if orphans:
        print("\nLocal typo3-* skills with no upstream counterpart and not listed as local_only:")
        for o in orphans:
            print(f"  - {o}")
    risky_all = [(r["remote"], h) for r in rows for h in r.get("risky", [])]
    if risky_all:
        print("\nScript lines to review before installing:")
        for name, h in risky_all:
            print(f"  {name}: {h}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(f"git failed: {' '.join(e.cmd)}\n{e.stderr}")

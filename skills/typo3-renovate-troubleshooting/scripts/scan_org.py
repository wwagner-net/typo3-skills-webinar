#!/usr/bin/env python3
"""Scan every repository of a GitHub organisation for Renovate setups that
fail silently ("Detected empty commit - aborting git push").

Checks per repository with a renovate.json:
  hostrule   private Composer repository without a host rule, or a host rule
             without "hostType": "packagist" (Composer never gets credentials)
  php        composer.json pins neither config.platform.php nor require.php
             (Renovate then runs Composer on the newest PHP release)
  submodule  .gitmodules exists but renovate.json lacks "cloneSubmodules": true
  automerge  automerge is configured (informational; with automergeType "branch"
             Renovate merges to main by itself and the deploy follows)
  schedule   a Renovate schedule window is still set (informational)
With --deep also:
  transitive locked typo3/cms-* package that pins an exact core version but is
             missing from the root require (blocks the TYPO3 Core group)

Read-only. Needs the gh CLI, authenticated with read access to the org.

Usage: scan_org.py --org <your-org> [--deep] [--only hostrule,php]
       (or export GITHUB_ORG=<your-org> and omit --org)
"""

import argparse
import json
import os
import re
import subprocess
import sys



def file_text(org, repo, path):
    # raw media type: no base64, and no 1 MB limit (composer.lock can be larger)
    res = subprocess.run(
        ["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{org}/{repo}/contents/{path}"],
        capture_output=True, text=True,
    )
    return res.stdout if res.returncode == 0 else None


def loads_lenient(text):
    """json.loads that tolerates the JSON5-isms Renovate accepts:
    invalid escapes like "\\." and trailing commas."""
    text = re.sub(r"\\(.)", lambda m: m.group(0) if m.group(1) in '\\"/bfnrtu' else "\\\\" + m.group(1), text)
    text = re.sub(r",(\s*[\]}])", r"\1", text)
    return json.loads(text, strict=False)


def list_repos(org):
    res = subprocess.run(
        ["gh", "api", "--paginate", "--slurp", f"orgs/{org}/repos?type=all&per_page=100"],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        sys.exit(f"Cannot list repositories of {org}: {res.stderr.strip()}")
    pages = json.loads(res.stdout)
    return sorted(r["name"] for page in pages for r in page if not r["archived"])


def check_repo(org, repo, deep):
    findings = []
    rj_text = file_text(org, repo, "renovate.json")
    if rj_text is None:
        return findings
    try:
        rj = loads_lenient(rj_text)
    except ValueError as exc:
        return [("parse", f"renovate.json unreadable: {exc}")]
    cj_text = file_text(org, repo, "composer.json")
    cj = None
    if cj_text:
        try:
            cj = loads_lenient(cj_text)
        except ValueError as exc:
            findings.append(("parse", f"composer.json unreadable: {exc}"))

    if cj is not None:
        repos = cj.get("repositories") or []
        if isinstance(repos, dict):
            repos = list(repos.values())
        hosts = [
            re.sub(r"^https?://", "", r.get("url", "")).split("/")[0]
            for r in repos if isinstance(r, dict) and r.get("type") == "composer"
        ]
        rules = {r.get("matchHost"): r for r in rj.get("hostRules", []) if isinstance(r, dict)}
        for host in (h for h in hosts if "packagist.org" not in h):
            if host not in rules:
                findings.append(("hostrule", f"{host}: no host rule"))
            elif rules[host].get("hostType") != "packagist":
                findings.append(("hostrule", f"{host}: host rule without hostType packagist"))

        if not (cj.get("config", {}).get("platform", {}).get("php") or cj.get("require", {}).get("php")):
            findings.append(("php", "no config.platform.php / require.php"))

        if deep:
            lock_text = file_text(org, repo, "composer.lock")
            if lock_text:
                lock = json.loads(lock_text)
                root = cj.get("require", {})
                for pkg in lock.get("packages", []):
                    core = pkg.get("require", {}).get("typo3/cms-core", "")
                    if pkg["name"].startswith("typo3/cms-") and re.fullmatch(r"v?\d+\.\d+\.\d+", core) \
                            and pkg["name"] not in root:
                        parents = [p["name"] for p in lock["packages"] if pkg["name"] in p.get("require", {})]
                        findings.append(("transitive", f"{pkg['name']} (pulled in by {', '.join(parents) or '?'})"))

    if file_text(org, repo, ".gitmodules") is not None and rj.get("cloneSubmodules") is not True:
        findings.append(("submodule", ".gitmodules present, cloneSubmodules not set"))
    # automerge is usually set inside packageRules, not at the top level
    scopes = [rj] + [r for r in rj.get("packageRules", []) if isinstance(r, dict)]
    merging = [s for s in scopes if s.get("automerge") is True]
    if merging:
        kind = merging[0].get("automergeType", rj.get("automergeType", "pr"))
        where = "top level" if merging[0] is rj else "packageRules"
        findings.append(("automerge", f"automerge on ({kind}, {where})"))
    if rj.get("schedule"):
        findings.append(("schedule", f"schedule {rj['schedule']}"))
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--org", default=os.environ.get("GITHUB_ORG"),
                    help="GitHub organisation to scan (default: $GITHUB_ORG)")
    ap.add_argument("--deep", action="store_true", help="also download composer.lock (slower)")
    ap.add_argument("--only", help="comma-separated finding kinds to print")
    args = ap.parse_args()
    if not args.org:
        ap.error("no organisation given: pass --org <your-org> or set GITHUB_ORG")
    only = set(args.only.split(",")) if args.only else None

    total = 0
    for repo in list_repos(args.org):
        for kind, text in check_repo(args.org, repo, args.deep):
            if only and kind not in only:
                continue
            total += 1
            print(f"{kind:10} {repo}: {text}")
    print(f"-- {total} finding(s)", file=sys.stderr)


if __name__ == "__main__":
    main()

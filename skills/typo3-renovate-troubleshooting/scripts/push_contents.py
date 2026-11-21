#!/usr/bin/env python3
"""Commit prepared files to many repositories through the GitHub contents API.

Input is a directory with one file per repository plus a meta.json:

  <dir>/meta.json        {"<repo>": {"path": "renovate.json", "sha": "<blob sha>", "branch": "main"}, ...}
  <dir>/files/<repo>     new file content for that repository

The blob sha in meta.json is the one read when the file was downloaded; the
API rejects the write if the file changed in the meantime, so nothing is
overwritten blindly. Progress is stored in <dir>/done.json, a re-run skips
repositories already pushed. After pushing, every commit is checked for
workflow runs: with "[skip ci]" in the message there must be none.

Usage:
  push_contents.py <dir> --org <your-org> --message-file msg.txt [--only repo1,repo2]
  (or export GITHUB_ORG=<your-org> and omit --org)
"""

import argparse
import base64
import json
import os
import subprocess
import time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--message-file", required=True)
    ap.add_argument("--only")
    ap.add_argument("--org", default=os.environ.get("GITHUB_ORG"),
                    help="GitHub organisation that owns the repositories (default: $GITHUB_ORG)")
    args = ap.parse_args()
    if not args.org:
        ap.error("no organisation given: pass --org <your-org> or set GITHUB_ORG")

    meta = json.load(open(os.path.join(args.dir, "meta.json")))
    message = open(args.message_file).read()
    done_path = os.path.join(args.dir, "done.json")
    done = json.load(open(done_path)) if os.path.exists(done_path) else {}
    only = set(args.only.split(",")) if args.only else None

    for repo, m in meta.items():
        if repo in done or (only and repo not in only):
            continue
        content = open(os.path.join(args.dir, "files", repo), "rb").read()
        payload = {
            "message": message,
            "content": base64.b64encode(content).decode(),
            "sha": m["sha"],
            "branch": m["branch"],
        }
        res = subprocess.run(
            ["gh", "api", "-X", "PUT", f"repos/{args.org}/{repo}/contents/{m['path']}", "--input", "-"],
            input=json.dumps(payload), capture_output=True, text=True,
        )
        if res.returncode == 0:
            done[repo] = json.loads(res.stdout)["commit"]["sha"]
            print(f"pushed   {repo}")
        else:
            print(f"FAILED   {repo}: {(res.stdout or res.stderr).strip()[:200]}")
        json.dump(done, open(done_path, "w"), indent=1)

    if "[skip ci]" in message and done:
        time.sleep(15)  # give GitHub a moment to register runs
        for repo, sha in done.items():
            if only and repo not in only:
                continue
            res = subprocess.run(
                ["gh", "api", f"repos/{args.org}/{repo}/actions/runs?head_sha={sha}", "-q", ".total_count"],
                capture_output=True, text=True,
            )
            if res.stdout.strip() not in ("", "0"):
                print(f"WORKFLOW {repo}: {res.stdout.strip()} run(s) despite [skip ci]")
    print(f"done: {len(done)} of {len(meta)}")


if __name__ == "__main__":
    main()

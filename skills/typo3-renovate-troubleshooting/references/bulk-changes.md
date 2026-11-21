# Changing Renovate config in many repositories

Used on 2026-10-23 for 81 repositories (schedule removed), 24 (`hostType` added, one missing rule created) and 1 (a single fix). No deploy was triggered.

## Why not one PR per repository

In these projects a push or merge to `main` starts the deploy workflow. 81 PRs would mean 81 merges and 81 production deploys for a file that changes nothing on the server. A direct commit with `[skip ci]` in the message makes GitHub start no push-triggered workflow at all. Get the user's go-ahead for direct pushes each time; it is their decision, not a default.

## Procedure

1. **Survey.** List the repositories and the current state, read-only:

   ```bash
   gh api --paginate --slurp "orgs/<your-org>/repos?type=all&per_page=100" \
     | jq -r '.[][] | select(.archived|not) | .name+" "+.default_branch'
   python3 scripts/scan_org.py --org <your-org> --only hostrule
   ```

   Count repositories, not findings: one repository can have two host rule findings (ELTS and MONT3). A miscount by lines happened once.

2. **Prepare locally.** Download each file with its blob sha (`gh api repos/<org>/<repo>/contents/renovate.json` → `.content`, `.sha`), change the text, write it to `<dir>/files/<repo>` and record `{"path", "sha", "branch"}` in `<dir>/meta.json`. Change text, not parsed JSON: `renovate.json` files keep their tab indentation and JSON5-isms (`"\."` escapes, trailing commas) that a JSON round trip would rewrite. Assert that every substitution matched exactly once and skip the repository otherwise.

3. **Validate all files** in one run (the validator expects the file name `renovate.json`):

   ```bash
   for f in <dir>/files/*; do mkdir -p val/$(basename $f); cp $f val/$(basename $f)/renovate.json; done
   npx --yes --package renovate@44 renovate-config-validator val/*/renovate.json
   ```

   Must end with `Config validated successfully against N file(s)`. Also check the intended invariant directly, e.g. every `"matchHost"` has a `"hostType": "packagist"`.

4. **Test one repository first.** Push only one repository and confirm no workflow ran:

   ```bash
   python3 scripts/push_contents.py <dir> --org <your-org> --message-file msg.txt --only <test-repo>
   ```

5. **Push the rest** with the same command without `--only`. The script uses the contents API with the stored blob sha (a file changed in the meantime is rejected, not overwritten), stores progress in `done.json` and, when the message contains `[skip ci]`, reports any workflow run for the new commits.

6. **Re-scan** and confirm the finding is gone everywhere.

Commit message shape (adapt to your own commit conventions; the essential part is `[skip ci]` on its own line before any trailer):

```
[BUGFIX] Pass private repo credentials to Composer

<two or three lines why>

- <change>

[skip ci]
Co-Authored-By: …
```

## Side effects to tell the user

- Every change to `renovate.json` on the default branch makes Mend queue a run for that repository. After a bulk change, pending updates arrive as PRs within minutes to hours, and Mend's queue can be slow (jobs stayed PENDING for 45 minutes).
- Where `automerge` with `automergeType: "branch"` is set (inside `packageRules`, with `ignoreTests: true`), Renovate does merge on its own: the update lands on `main` as a commit without PR (committer `GitHub`, because Mend uses platform commits) and the deploy runs. On 2026-10-23 that was the case in 19 repositories. Only two of them deploy to a testing instance and run Playwright before production; the others deploy straight to production. Repositories with `automerge` but without `automergeType: "branch"` (PR automerge) showed no merges without PR. Find the effective ones by checking whether recent `renovate[bot]` commits on `main` have no associated PR (`gh api repos/<org>/<repo>/commits/<sha>/pulls` returns `[]`); `scan_org.py --only automerge` only shows where the setting exists.
- Local clones are one commit behind; `git pull` before working on a project.

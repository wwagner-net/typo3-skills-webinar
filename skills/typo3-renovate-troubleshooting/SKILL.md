---
name: typo3-renovate-troubleshooting
description: "Diagnose and fix TYPO3 projects where Renovate (Mend-hosted GitHub App) silently opens no PRs, and maintain Renovate config across all repositories of a GitHub organisation. Reads Mend job logs via the portal API, maps the Composer error to one of four causes (no PHP platform version so Renovate uses PHP 8.5, private host rule missing or without \"hostType\": \"packagist\", transitive typo3/cms-* package outside the Core group, Git submodule), reproduces Renovate's composer update locally, scans the org and rolls out changes with [skip ci]. Use when the Dependency Dashboard shows \"Detected empty commit - aborting git push\", an update sits under \"Other Branches\" without branch or PR, a scheduled monitoring check (if you run one) lists affected repos, or a renovate.json change must reach many repos. Do not use for first-time ELTS/MONT3 setup (typo3-elts-renovate, typo3-mont3-monitoring) or single-repo review and lookup failures (typo3-renovate-optimization)."
license: CC-BY-4.0
compatibility: Verified with Mend-hosted Renovate 44.x (Community plan) on TYPO3 v12/v13/v14 Composer projects across a 140-repository agency organisation, October 2026. Needs gh CLI with org read access, Composer and PHP locally, Node (npx renovate-config-validator), and a logged-in browser session on developer.mend.io for logs.
---

# TYPO3 Renovate Troubleshooting

Owns the question "why does Renovate open no PR here, and how do we fix it everywhere". The source of truth is the `stderr` of Renovate's own `composer update` in the Mend job log, never the Dependency Dashboard alone. Project setup for private hosts belongs to `typo3-elts-renovate` and `typo3-mont3-monitoring`; the baseline config to `typo3-renovate-optimization`.

## Workflow

1. **Confirm the symptom.** On GitHub, the repository's issue "Dependency Dashboard" shows the update under **Other Branches**, and the branch does not exist:

   ```bash
   gh api repos/<your-org>/<repo>/git/ref/heads/renovate/typo3-core   # 404 = Renovate failed to build it
   ```

   Do not rely on the "Repository Problems" section: it is missing after some runs although the failure persists. If you run a scheduled monitoring check across your repositories (e.g. a workflow in a dedicated monitoring repo that opens a weekly issue), base it on exactly this branch test.
   **Complete when:** an update is listed and its branch is missing, or a PR exists (then there is nothing to diagnose).

2. **Read the Mend log.** The error is logged at DEBUG level; the portal's default view looks error-free. Open `https://developer.mend.io/github/<your-org>/<repo>` in a browser that is logged in (the user logs in; never sign in for them) and run [scripts/mend_job_summary.js](scripts/mend_job_summary.js) in the page. It reads `/api/repos/github/<org>/<repo>/jobs/<uuid>/logs` with the session cookie and returns the installed PHP version, the Composer `stderr`, the branches that ended in an empty commit and the repository result. Manually: job view → **Log Level → Debug**. With a downloaded log file, `typo3-renovate-optimization` provides `scripts/renovate-diagnose.py`, which also covers "Package lookup failures".
   **Complete when:** you have the Composer `stderr` and the `install-tool php` line, or the job shows `external-host-error` (temporary, retry later).

3. **Map the error to a cause** with the table in [references/causes.md](references/causes.md): PHP 8.5 conflict → no platform version; HTTP 401 → host rule missing or without `hostType`; `typo3/cms-core … not loaded` → transitive core package; `… not in remote repositories` for a local `@dev` package → Git submodule. Check the repository files to confirm (`composer.json` `config.platform.php`, `renovate.json` `hostRules`, `composer.lock`, `.gitmodules`).
   **Complete when:** the cause is named and confirmed in the files.

4. **Reproduce when the cause is not obvious.** Clone into the scratchpad, copy the user's local `auth.json` from their project checkout (never commit it), and run Renovate's exact command from the log with an isolated Composer home, plus `--dry-run`:

   ```bash
   export COMPOSER_HOME=$PWD/../composer-home   # the global config may hold unrelated credentials
   composer update typo3/cms-core:12.4.51 <… all packages from the log …> --with-dependencies \
     --ignore-platform-req='ext-*' --ignore-platform-req='lib-*' --no-interaction --no-scripts \
     --no-autoloader --no-plugins --minimal-changes --dry-run
   ```

   Add `--ignore-platform-req=php` only to rule PHP out. In zsh, run the command through `bash -c` or the package list is not split into words.
   **Complete when:** the local run fails like Renovate's, then succeeds with the fix applied.

5. **Fix.** Apply the fix from [references/causes.md](references/causes.md). For one repository open a PR. For several repositories follow [references/bulk-changes.md](references/bulk-changes.md). Validate every changed `renovate.json` with `npx --yes --package renovate@44 renovate-config-validator`. When a fix references Mend secrets, check in the portal (repository → Settings → Credentials) that they exist before pushing.
   **Complete when:** the change is validated and pushed or the PR is open.

6. **Verify.** After the merge or push Mend starts a run within minutes (or the user ticks the checkbox at the bottom of the dashboard). Wait for a Renovate PR with a real `composer.lock` change:

   ```bash
   gh pr list -R <your-org>/<repo> --author app/renovate --json title,files
   ```

   No PR → read the next log (step 2). Causes stack; fixing one can reveal the next.
   **Complete when:** the PR exists with `composer.lock` in its files, or the next cause is identified.

7. **Sweep the organisation.** Once a cause is found, check every repository for it, read-only:

   ```bash
   python3 scripts/scan_org.py --org <your-org>          # hostrule, php, submodule, automerge, schedule
   python3 scripts/scan_org.py --org <your-org> --deep   # adds transitive core packages (downloads composer.lock)
   ```

   Instead of `--org` you can export `GITHUB_ORG=<your-org>` once (applies to `scan_org.py` and `push_contents.py`); the scripts stop with an error if neither is set.

   Report findings grouped by kind and propose one bulk change per kind.
   **Complete when:** the user has the list and has decided which kinds to fix.

## Not a Renovate problem

A failed deploy after a Renovate merge is a separate issue. `Connection closed by <host> port 22` right after `ssh … <user>@<host>` happened on one client project because the hosting account had been deactivated at the hosting provider; `Permission denied` means the deploy key is rejected. Check the server account and keys, not `renovate.json`. A repository whose project is gone should be archived; Renovate skips archived repositories.

## Safety

- Read-only freely: GitHub API, Mend logs, local dry runs in the scratchpad.
- Ask before: opening PRs, pushing to any default branch (it deploys unless the message contains `[skip ci]`), archiving repositories, re-running deploy workflows.
- Never print or commit `auth.json` content or Mend secret values; never write credentials into `renovate.json`; use Mend secret references (`secrets.NAME` in double curly braces).
- The user creates Mend secrets and changes GitHub App installation scope; you only check that secrets exist.
- With `automerge` + `automergeType: "branch"` Renovate merges on its own and the deploy follows (in one organisation 19 of 25 repositories with automerge did so); only a few of them gated that with a testing deploy and Playwright. Mention this before changes that trigger Renovate runs.

## References

- [references/causes.md](references/causes.md) — error-to-cause table and the fix for each of the four causes. Read in step 3.
- [references/bulk-changes.md](references/bulk-changes.md) — survey, prepare, validate, push with `[skip ci]`, side effects. Read before changing more than one repository.
- [references/sources.md](references/sources.md) — evidence log.
- [scripts/mend_job_summary.js](scripts/mend_job_summary.js) — browser snippet for step 2.
- [scripts/scan_org.py](scripts/scan_org.py) — organisation scan for step 7.
- [scripts/push_contents.py](scripts/push_contents.py) — contents API push with workflow check.

## Related skills

- `typo3-elts-renovate` — ELTS repository, its host rule and Mend secrets.
- `typo3-mont3-monitoring` — MONT3 extension, its host rule and Mend secrets.
- `typo3-renovate-optimization` — baseline `renovate.json` and single-repo review.
- `typo3-playwright-deploy-pipeline` — testing stage with Playwright and rollback; prerequisite before switching automerge (back) on.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

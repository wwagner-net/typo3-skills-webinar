---
name: typo3-renovate-optimization
description: "Review and optimise the Renovate configuration of a Composer-based TYPO3 project and diagnose Renovate problems from a downloaded Mend log: hostRules throttling, ignorePaths vs. the additive managerFilePatterns trap, silent allowedVersions caps, grouping and rangeStrategy, schedule, and the failure modes \"Detected empty commit - aborting git push\" and \"Package lookup failures\"/no-result. Use when a TYPO3 project's renovate.json should be reviewed or aligned with the reference config, when Renovate silently stops creating PRs, when the Dependency Dashboard shows repository problems, when lookups fail with no-result or ERR_SOCKET_CLOSED_BEFORE_CONNECTION, or when checking Renovate during a TYPO3 major upgrade. Not for private Composer credentials (use typo3-elts-renovate or typo3-mont3-monitoring) or org-wide empty-commit fixes (use typo3-renovate-troubleshooting)."
license: CC-BY-4.0
---

# TYPO3 Renovate Optimization

## Overview

This skill has two lanes. Pick the one the user actually needs — they are independent:

- **Lane A — Configuration review.** Read the project's Renovate config, compare it against [references/reference-config.md](references/reference-config.md), and propose concrete changes. This is the default when the user asks to "optimize" or "review" Renovate.
- **Lane B — Diagnosis.** A concrete problem is reported (no PRs, a repository problem in the Dependency Dashboard, failing lookups). Find the actual cause from a downloaded Mend log before changing any configuration.

If a problem is reported, **always run Lane B first.** Renovate's user-facing messages name the symptom, never the cause — changing the config off a symptom means fixing the wrong thing.

**Scope boundary:** credentials for private Composer repositories (`elts.typo3.com`, `composer.mont3.de`, Satis, private VCS) belong to `typo3-elts-renovate` and `typo3-mont3-monitoring`. This skill **detects** that a private host lacks authentication and names it, then hands over. Do not duplicate the portal instructions or secret names from those skills — they change independently.

**Do not trust Renovate option names from memory.** Renovate renames configuration options between releases and keeps the old ones working for a while, so stale names look correct until they silently stop matching: `fileMatch` became `managerFilePatterns`, `matchPaths`/`matchFiles` became `matchFileNames`, `matchPackagePatterns` was folded into glob support in `matchPackageNames`. Verify every option you write against the current documentation linked below, and note the `renovateVersion` from the log (it appears in every Mend log's first line).

## Lane A: Configuration Review

### Step 1: Inventory

1. Find the config — Renovate accepts several locations, and a project may have exactly one:

```bash
ls renovate.json .renovaterc .renovaterc.json .github/renovate.json .gitlab/renovate.json 2>/dev/null
grep -l '"renovate"' package.json 2>/dev/null
```

   If none exists, **do not create one.** Ask first whether Renovate/the Mend app is installed for this repository at all — a config file in a repo without the app does nothing and misleads the next person.

2. Read `composer.json` alongside it. Three things matter:

```bash
jq -r '.repositories[]? | select(.type=="composer") | .url' composer.json   # private Repos?
jq -r '.config.platform.php // "nicht gesetzt"' composer.json               # PHP-Pin
find . -name composer.json -not -path './vendor/*' -not -path './node_modules/*'
```

3. If the user has access to GitHub, read the Dependency Dashboard issue — repository problems are rendered there and nowhere else:

```bash
gh issue list --search "Dependency Dashboard" --state open --json number,title
```

### Step 2: Compare against the reference config

Load [references/reference-config.md](references/reference-config.md) and walk the checklist below. Report each point as **passt** / **weicht ab** / **nicht anwendbar** — a review that only lists problems leaves the user unsure whether the rest was even looked at.

**1. `hostRules` for every private Composer repository.** Each `composer`-type URL from `composer.json` needs a matching `matchHost`. A missing one breaks lock file generation for the **whole project**, not just for packages from that host — Composer loads every registered repository on every `composer update`.
→ Finding only; hand over to `typo3-elts-renovate` (which checks all hosts, not just ELTS) or `typo3-mont3-monitoring` (Phase 4).

**2. `hostRules` throttling for `repo.packagist.org`.** Renovate defaults to 16 concurrent requests per host. Under that burst, Packagist drops connections and Renovate reports the packages as `no-result`, indistinguishable from "package does not exist".

```json
{ "matchHost": "repo.packagist.org", "concurrentRequestLimit": 4 }
```

   Add this when the log shows `ERR_SOCKET_CLOSED_BEFORE_CONNECTION`, or preventively in projects with many dependencies. Escalate to an additional `"maxRequestsPerSecond": 5` only if throttling alone does not help — change one lever at a time, otherwise the next log tells you nothing.

**3. `composer.managerFilePatterns` used as a restriction.** A block like this is a very common and completely silent mistake:

```json
"composer": { "managerFilePatterns": ["/^composer\\.json$/"] }
```

   It reads as "only the root composer.json" and does nothing of the sort: the option is **additive** — the pattern is added to the manager's defaults instead of replacing them, and the defaults already match nested `composer.json` files. Verify against the log or the extraction result rather than against the intent: if `packageFiles with updates` lists more than one `composer.json`, the block is not restricting.
   → To actually exclude a directory, use `ignorePaths`, and **repeat the defaults**, because `ignorePaths` replaces them instead of extending them:

```json
"ignorePaths": [
  "**/node_modules/**",
  "**/bower_components/**",
  "**/vendor/**",
  "Repository/**"
]
```

   Two options that look symmetric behaving in opposite ways is exactly why this must be checked, never assumed. Removing an ineffective `managerFilePatterns` block afterwards is safe **only** when the log proves it was not restricting anything.

**4. `allowedVersions` as a silent cap.** A cap like `"<=14.3.99"` blocks every minor release inside v14, on top of what `:disableMajorUpdates` already blocks. Nothing reports this — no PR, no dashboard entry, no warning. It is legitimate as a deliberate hold, and a trap once forgotten.
   → **Never remove or change it on your own.** It is a policy decision, not a technical defect. Name it, say what it currently blocks, and ask. After a major upgrade it is almost always stale — see the note in the `typo3-v13-to-v14-upgrade` skill.

**5. `rangeStrategy: "update-lockfile"` and its consequence.** Correct for the TYPO3 Core group, because the `^14.3`-style constraints in `composer.json` should stay put. Do not change it. But state the consequence when reviewing, because it explains most confusing Renovate behavior in TYPO3 projects: `composer.lock` becomes the only file that ever changes, so **any** failure of `composer update` leaves zero changes to commit, and Renovate's own fallback (`raise PR with lock file errors`) can never fire. Every possible cause then looks identical: `Detected empty commit - aborting git push`.

**6. Group size.** A `groupName` spanning all `typo3/cms-*` packages plus `--with-dependencies` means one extension with a too-narrow `typo3/cms-core` constraint blocks the entire Core update. Symptom in the log: `Your requirements could not be resolved to an installable set of packages`. The fix is the blocking extension, never the Renovate config — but the grouping is why a single extension can stall all 30+ packages, so name the trade-off.

**7. `automerge` together with `ignoreTests: true`.** With `automergeType: "branch"` this merges straight into the base branch without a PR and without any check. Not a defect if the repo has no CI. If the repo **does** have CI, ask whether `ignoreTests` is still wanted — it removes the only signal that would surface a broken update, and with it the early warning for everything in this checklist.

**8. `schedule`.** A window, not an interval — Mend decides when to run, `schedule` only decides whether Renovate is allowed to create branches and PRs. With Mend's irregular run times a window like `["* 7-17 * * *"]` delays new releases by up to a day or more. The baseline has no `schedule` anymore; recommend removing it (merges are manual anyway).

**9. `prConcurrentLimit` / `prHourlyLimit` set to `0`.** Means unlimited, not disabled. Fine as a deliberate choice; worth confirming it was one.

### Step 3: Apply

1. Show the complete proposed file, not a diff fragment — the user needs to see the result in context.
2. Validate before committing. Prefer Renovate's own validator over a plain JSON parse, since it also catches unknown and renamed options:

```bash
npx --yes --package renovate -- renovate-config-validator renovate.json
```

   If npx is unavailable, fall back to `python3 -m json.tool renovate.json > /dev/null` and say explicitly that only the JSON syntax was checked, not the option names.

3. Commit message: `[TASK] Renovate-Konfiguration optimiert`, with the individual changes in the body. Never bundle a policy change (point 4) into such a commit without the user having agreed to it explicitly.
4. Roll out to one repository first and watch the next run, then to the rest. A throttling value that is wrong everywhere at once is harder to attribute than one that is wrong in a single place.

## Lane B: Diagnosis

### Get the log

[developer.mend.io](https://developer.mend.io) → repository → **Logs** → the run **in which the problem occurred** (not simply the latest), then download it. The web UI never shows the underlying error; it lives in the log's JSON fields.

### Run the analyzer

```bash
python3 scripts/renovate-diagnose.py <renovate-log.json>
```

It prints the relevant log lines, extracts the raw Composer `stderr` (field `err.stderr` — invisible in the web UI), and distinguishes the two failure modes.

### The two failure modes

| Symptom in the dashboard | What it actually means | Where to look |
| --- | --- | --- |
| `Detected empty commit - aborting git push` | The resulting tree equals the base branch. With `update-lockfile` this almost always means `composer update` failed. | `Failed to generate composer.lock` and the `err.stderr` above it |
| `Package lookup failures` / `no-result` | Renovate got no answer. **Not** "package does not exist". | `Datasource connection error` with its `errCode`, on the line before each failure |

**Empty commit — decide first whether it is real:** if the log contains `Failed to generate composer.lock`, it is a genuine error and the Composer `stderr` names it. If that line is absent, the empty commit is harmless — the update is already in the base branch (manual push, or already automerged) and Renovate simply had nothing left to do. Do not change any configuration for the harmless case.

Common causes behind a genuine one, in rough order of frequency: a private host without `hostRules` (HTTP 401), a dependency conflict inside the grouped update, `config.platform.php` pinned below what the new release requires, an unreachable VCS/Satis repository. The full cause catalogue with fixes (including a host rule without `"hostType": "packagist"`, no PHP pin so Renovate uses the newest PHP, transitive core packages and Git submodules), reading logs through the Mend API, org-wide scans and bulk fixes live in `typo3-renovate-troubleshooting`; hand over to it once the Composer `stderr` is known.

**Lookup failures — decide whether it is the network:** if each failed package is preceded by a `Datasource connection error` carrying an `errCode` such as `ERR_SOCKET_CLOSED_BEFORE_CONNECTION`, the cause is the connection between the Mend runner and the registry — no configuration and no package is broken. Mitigate with throttling (checklist point 2) and tell the user plainly that this is a mitigation, not a guaranteed fix, because the cause sits on a network path outside their control.

If a failure has **no** connection error attached, treat it as a real lookup miss: check the package name for typos or a rename, or whether it comes from a private repository that is not registered.

**Before escalating, check whether it repeats.** Rotating package names across runs confirm a network cause and usually self-heal. The same package failing run after run is a different problem and worth pursuing.

`hostRules: no authentication for repo.packagist.org` in a log is normal and harmless — Packagist is public. Only a *private* host in that message is a finding.

## Guardrails

- Never write credentials into `renovate.json` — the file is git-tracked. Always `{{ secrets.NAME }}`, and the secrets themselves belong to the skills named under Companion Skills.
- Never change `allowedVersions` on your own initiative. Report what it blocks and ask — it is a release-policy decision, and silently lifting a deliberate hold can pull a project onto a version it was kept away from for a reason.
- When setting `ignorePaths`, always include the defaults you are replacing. Forgetting them can pull `vendor/` or `node_modules/` into extraction in projects that commit those directories.
- Only remove an ineffective `managerFilePatterns` block once a log has shown it was not restricting anything. Do not infer it from the option's documented behavior alone.
- Never create a Renovate config file in a repository that has no Renovate installed — ask first.
- Do not restate the auth setup from `typo3-elts-renovate` / `typo3-mont3-monitoring` here or in project files. Detect, name the host, hand over. Duplicated instructions drift apart, and credential instructions that drift are worse than none.
- Diagnose before configuring. Every Renovate repository problem names a symptom whose cause is in the log; changing config off the symptom fixes the wrong thing and destroys the evidence for the next run.

## Official Documentation To Check

Renovate renames and deprecates configuration options regularly, so verify option names and semantics against current documentation on every real run rather than trusting this file or a previous run:

- Configuration options reference: `https://docs.renovatebot.com/configuration-options/`
- `hostRules` (throttling and authentication): `https://docs.renovatebot.com/configuration-options/#hostrules`
- `ignorePaths`: `https://docs.renovatebot.com/configuration-options/#ignorepaths`
- `packageRules` incl. `matchFileNames`: `https://docs.renovatebot.com/configuration-options/#packagerules`
- `rangeStrategy`: `https://docs.renovatebot.com/configuration-options/#rangestrategy`
- Composer manager specifics: `https://docs.renovatebot.com/modules/manager/composer/`
- Config presets (`config:recommended`, `:disableMajorUpdates`): `https://docs.renovatebot.com/config-presets/`
- Config validation (`renovate-config-validator`): `https://docs.renovatebot.com/config-validation/`
- Mend Developer Portal (logs, credentials/secrets): `https://developer.mend.io`

## Companion Skills

- **`typo3-renovate-troubleshooting`** — cause catalogue for "Detected empty commit", Mend log API, org-wide scans and bulk config changes across all repositories.
- **`typo3-elts-renovate`** — credentials for `elts.typo3.com`; also checks every other private Composer repository in `composer.json` against the existing `hostRules`. Use it as soon as this skill finds a private host without authentication.
- **`typo3-mont3-monitoring`** — Phase 4 covers the `composer.mont3.de` credentials and the Mend secret names for that host.
- **`typo3-v13-to-v14-upgrade`** — calls this skill before and after a major upgrade; the post-upgrade step is where stale `allowedVersions` caps surface. The earlier upgrade skills (`typo3-v11-to-v12-upgrade`, `typo3-v12-to-v13-upgrade`) deliberately have **no** Renovate hook: they are intermediate hops on the way to the current target version, and adjusting Renovate at a version the project will leave again within the same upgrade project is wasted work. Do not "fix" that gap — add the hook to whichever skill leads to the then-current target major instead.

## Load References As Needed

- Reference configuration with per-option rationale: [references/reference-config.md](references/reference-config.md)
- Log analyzer for both failure modes: [scripts/renovate-diagnose.py](scripts/renovate-diagnose.py)

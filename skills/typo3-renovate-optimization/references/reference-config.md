# Reference Renovate Configuration for TYPO3 Projects

This is the baseline a Composer-based TYPO3 project is measured against. It is a **template, not a mandate**: deviations are fine, but a review must name each one and say why it exists, so that configurations do not drift apart silently across projects.

Verify option names against the current Renovate documentation before writing them — they get renamed (see the SKILL.md note on `fileMatch` → `managerFilePatterns`).

## Baseline

```json
{
    "extends": [
       "config:recommended",
       ":disableMajorUpdates"
    ],
    "enabledManagers": [
       "composer"
    ],
    "hostRules": [
       {
          "matchHost": "repo.packagist.org",
          "concurrentRequestLimit": 4
       }
    ],
    "ignorePaths": [
       "**/node_modules/**",
       "**/bower_components/**",
       "**/vendor/**"
    ],
    "packageRules": [
       {
          "matchPackageNames": [
             "typo3/cms-**"
          ],
          "groupName": "TYPO3 Core",
          "rangeStrategy": "update-lockfile"
       }
    ],
    "prHourlyLimit": 0,
    "prConcurrentLimit": 0,
    "commitMessagePrefix": "[RENOVATE] ",
    "commitMessageTopic": "{{depName}}",
    "commitMessageExtra": " ({{{displayFrom}}} => {{{displayTo}}})",
    "timezone": "Europe/Berlin"
}
```

## Why each block is in the baseline

### `extends`

`config:recommended` brings the Dependency Dashboard, which is the **only** place repository problems ever surface. Never drop it without replacing that visibility. `:disableMajorUpdates` keeps major version jumps out of automated PRs — for TYPO3 those are upgrade projects, not dependency updates, and belong to the `typo3-v*-to-v*-upgrade` skills.

### `enabledManagers: ["composer"]`

TYPO3 site packages usually also carry `package.json`, GitHub Actions workflows and Dockerfiles. Limiting Renovate to Composer keeps the noise down and the runs short. **Legitimate deviation:** a project whose frontend build is actually maintained through Renovate — then add `npm` deliberately, and expect roughly twice the lookup volume.

### `hostRules` with `concurrentRequestLimit`

Renovate defaults to 16 concurrent requests per host. Packagist drops connections under that burst, which Renovate reports as `no-result` — visually identical to "package does not exist". Throttling to 4 costs a few seconds per run and removes a whole class of phantom failures.

This array is also where credentials for private Composer repositories go — as **sibling objects in the same array**, never as a second `hostRules` key:

```json
"hostRules": [
   { "matchHost": "repo.packagist.org", "concurrentRequestLimit": 4 },
   {
      "matchHost": "elts.typo3.com",
      "hostType": "packagist",
      "username": "{{ secrets.ELTS_USERNAME }}",
      "password": "{{ secrets.ELTS_PASSWORD }}"
   }
]
```

Credential entries need `"hostType": "packagist"`, otherwise Renovate uses them for its own lookups but never passes them to Composer. Each host needs its own pair of Mend secrets. The credential half belongs to `typo3-elts-renovate` and `typo3-mont3-monitoring` — this file only fixes the shape.

### `ignorePaths`

The three defaults are listed explicitly because **setting `ignorePaths` replaces the defaults rather than extending them**. Omitting them can pull `vendor/` into extraction in projects that commit it.

Extend this list for directories that hold a second `composer.json` which is not meant to be maintained — a vendored template, a mirrored repository, a fixture project:

```json
"ignorePaths": [
   "**/node_modules/**",
   "**/bower_components/**",
   "**/vendor/**",
   "Repository/**"
]
```

This is also the correct tool for the job that `composer.managerFilePatterns` is often mistakenly used for. Two consequences worth stating in a review: the extra `composer.json` roughly doubles the lookups per run, and a `packageRules` entry disabling the *package* (e.g. `acme/site-template`) does **not** disable the dependencies declared *inside* that package's `composer.json` — those are different things.

**Surgical alternative** when the directory must stay extracted but should not produce PRs:

```json
{ "matchFileNames": ["Repository/**"], "enabled": false }
```

Prefer `ignorePaths` when the directory is irrelevant altogether — it avoids the work instead of discarding its result.

### `packageRules` — the TYPO3 Core group

Grouping all `typo3/cms-*` packages is right: they are released in lockstep and must move together. `rangeStrategy: "update-lockfile"` is right too — it updates `composer.lock` and leaves the `^14.3`-style constraint in `composer.json` alone.

Both have a cost that belongs in every review:

- **Group size.** One extension with a too-narrow `typo3/cms-core` constraint blocks the entire Core update. The fix is the extension, not this config — but this is why a single extension can stall 30+ packages.
- **`update-lockfile` makes failures invisible.** `composer.lock` becomes the only file that ever changes, so any failure of `composer update` leaves nothing to commit, and the user sees only `Detected empty commit - aborting git push` with no PR and no error text.

**`allowedVersions` is deliberately absent from the baseline.** A cap like `"<=14.3.99"` blocks every minor release inside v14 on top of what `:disableMajorUpdates` already blocks, and nothing reports that it is doing so. It is legitimate as a conscious hold — during a migration, or while an extension is not yet ready — but it must be a decision with an owner, not an inherited leftover. When a project has one, ask; never remove it unprompted, and re-check it after every major upgrade.

### `prHourlyLimit` / `prConcurrentLimit` set to `0`

`0` means unlimited, not disabled. Appropriate for projects with few dependencies where updates should land promptly. Worth confirming it was intentional rather than copied.

### Commit message options

`commitMessagePrefix: "[RENOVATE] "` matches the `[TASK]`/`[FEATURE]`/`[BUGFIX]` convention used in these projects and makes Renovate commits filterable in the history. Keep it consistent across repositories — inconsistent prefixes defeat the purpose.

### No `schedule`

`schedule` is deliberately absent from the baseline (removed from all of the author's client projects in October 2026). It is a **permission window, not an interval**: Mend decides when a repository runs, and on the free plan those runs are irregular, sometimes days apart for quiet repositories. `schedule` only decides whether a run may create branches and PRs. The old `["* 7-17 * * *"]` therefore let new releases wait a day or longer whenever the next Mend runs fell outside the window. Merges stay manual in these projects, so a PR arriving at night does no harm. If an existing project still has a window, recommend removing it.

`timezone` stays: it is harmless and keeps any later time-based option in local time.

## Variant: project with CI and branch automerge

Some projects add:

```json
"automergeType": "branch",
"ignoreTests": true,
```

…with `"automerge": true` on the Core rule. This merges straight into the base branch without a PR and without any check.

Defensible when the repository has no CI. When it **does** have CI, `ignoreTests: true` throws away the only signal that would surface a broken update — and with it the early warning for every problem in the review checklist. Flag it and ask; do not change it unprompted, since it is a workflow decision.

## Checking a project against this baseline

```bash
# Which options does the project set that the baseline does not, and vice versa?
jq -S 'keys' renovate.json

# Do all private Composer repos have a hostRules entry?
jq -r '.repositories[]? | select(.type=="composer") | .url' composer.json
jq -r '.hostRules[]?.matchHost // "(keine hostRules)"' renovate.json

# Validate after editing - also catches unknown and renamed options
npx --yes --package renovate -- renovate-config-validator renovate.json
```

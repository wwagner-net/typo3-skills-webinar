---
name: typo3-v13-to-v14-upgrade
description: "Use when analyzing, planning, or executing a Composer-based TYPO3 13 to 14 upgrade, including extension compatibility, Composer blockers, PHP/database readiness, Rector or Fractor migrations, and deprecated APIs. Not for patch updates, production deployment, or an unrelated site-package merge."
license: CC-BY-4.0
---

# TYPO3 v13 to v14 Upgrade

Use this skill to analyze, plan, and execute a TYPO3 13 to TYPO3 14 upgrade in Composer-based projects. Treat the upgrade as a staged engineering change: first remove uncertainty, then plan the migration, then execute in small reversible steps.

## Scope and safety

- Start in `analyze` mode when the user has not chosen a mode. `analyze` and `plan` are read-only: do not alter project files, Composer state, caches, or the database.
- `execute` requires a local, DDEV, or parallel non-production copy, a recoverable database and file-storage backup, and a dedicated branch or an explicitly chosen alternative. Preserve unrelated worktree changes and do not run destructive Git commands.
- Ask for explicit approval immediately before database-changing commands or backend actions, including database schema updates, upgrade wizards, reference-index updates, data conversions, cleanup, and production deployment. Explain the intended effect first.

## Required start

1. Read applicable repository instructions. If they require DDEV, Playwright, Rector, Fractor, or browser checks, apply those rules before editing.
2. Inspect the Composer manifests/lock file, runtime, DDEV configuration, installed TYPO3 packages, local extensions, test scripts, and Git status. Confirm current and target TYPO3, PHP, and database versions.
3. Fetch current documentation before planning version-specific changes:
   - Resolve and query TYPO3 documentation via Context7 when available.
   - Prefer official TYPO3 docs for v14 upgrade notes, pre-upgrade tasks, system requirements, changelogs, and extension scanner guidance.
   - Verify Rector and Fractor commands against the project's installed packages and config.

   **Complete when** the project type, execution mode, target environment, and constraints are recorded.

## Operating Modes

- `analyze`: Inventory the project, installed extensions, constraints, deprecations, and blockers. Do not change project files, Composer state, caches, or the database.
- `plan`: Produce a detailed migration plan with ordered phases, commands, risks, rollback points, and acceptance criteria.
- `execute`: Perform the upgrade incrementally. Keep changes focused, run dry-runs before applying automated refactors, and verify after every phase.

If the user does not specify a mode, start with `analyze`, then ask before executing Composer or code changes unless the user already requested implementation. Pause at every unapproved consequential boundary.

## Analysis Workflow

### 1. Project Baseline

Collect the current state using DDEV-first commands when the project uses DDEV:

```bash
ddev describe
ddev composer show typo3/cms-core
ddev composer show --direct
ddev composer show -t
ddev composer outdated --direct
ddev php -v
ddev typo3 --version
```

Also inspect these files when present:

- `composer.json`, `composer.lock`, `rector.php`, `fractor.php`, `.ddev/config.yaml`
- `config/system/settings.php`, `config/sites/*/config.yaml`
- `packages/*/ext_emconf.php`, `packages/*/composer.json`, `packages/*/Configuration/**`
- `packages/*/Resources/Private/**/*.html`, `*.typoscript`, `*.tsconfig`, `*.yaml`, `*.xml`, `*.xlf`
- `public/typo3conf/ext/*` only for non-Composer or legacy extension layouts

### 2. Extension Inventory

Build a table of installed extensions and classify each one:

| Extension | Package | Type | Current version | TYPO3 14 compatible? | Evidence | Action |
| --- | --- | --- | --- | --- | --- | --- |
| `customer_sitepackage` | `packages/customer_sitepackage` | custom | local | unknown | local analysis | migrate |

Use these checks:

```bash
ddev composer why-not typo3/cms-core ^14.3
ddev composer prohibits typo3/cms-core ^14.3
ddev composer why-not typo3/cms-backend ^14.3
```

For each direct extension, inspect Packagist/TER/vendor docs as needed. Do not assume compatibility from package names. For local extensions, inspect composer constraints, `ext_emconf.php`, service configuration, event listeners, TCA, TypoScript, Fluid, XLF, and custom PHP APIs.

Classify actions as:

- `ready`: supports target TYPO3 14 version with no known changes.
- `update`: compatible version exists; update before or during core upgrade.
- `migrate`: local extension or sitepackage requires code/config changes.
- `replace`: extension is unmaintained or blocks v14.
- `remove`: extension is unused or no longer needed.
- `blocked`: no compatible version or unresolved Composer conflict.

**Hard blocker check — Mask:** if `mask/mask` is installed, classify it as `migrate` regardless of any other status, and set the required action to "migrate to Content Blocks via the `typo3-mask-to-content-blocks` skill, then remove `mask/mask`". Mask has no TYPO3 v14-compatible version and cannot be updated around; the Content Block migration must run while the project is still on v13 (see that skill's "Critical Sequencing" section) before Composer constraints move to v14. Do not mark the project upgrade-ready while `mask/mask` is still present in `composer.json`.

### 3. Deprecation And Breaking-Change Scan

Run inspection and dry-run scans first. Do not run database-writing commands during `analyze`:

```bash
ddev exec vendor/bin/rector process --dry-run
ddev php vendor/bin/fractor process --dry-run
```

If TYPO3's extension scanner is available, run it from the backend Upgrade module or via an installed CLI scanner. Capture findings and map each issue to a changelog entry when possible.

Review TYPO3 v14 changelogs for these categories:

- Breaking Changes
- Important
- Deprecation removals from v13
- System extension additions, removals, and behavior changes
- Upgrade Wizards, including scheduler/task migrations when `typo3/cms-scheduler` is installed

### 4. Code And Configuration Hotspots

Pay special attention to:

- `ext_localconf.php`, `ext_tables.php`, event listeners, middleware, DI services, hooks, signals, and PSR-14 events
- TCA definitions and FormEngine customizations
- TypoScript setup/constants, Page TSconfig, site sets, routing, and language config
- Fluid ViewHelpers, templates, layouts, partials, content blocks, and Form YAML
- Scheduler tasks, CLI commands, backend modules, workspaces, redirects, SEO, indexed search, and form integrations
- Mask content elements (`mask/mask`), if installed — see the "Hard blocker check — Mask" note in Extension Inventory and the `typo3-mask-to-content-blocks` skill
- Third-party extensions with custom database schema or upgrade wizards
- Accessibility and bilingual/RTL behavior after template or frontend changes

## Pre-Upgrade Preparation

For `execute`, produce the checklist before changing Composer constraints. Obtain approval at the stated database-action boundaries:

1. Backups:
   - Export database.
   - Preserve uploaded files and generated assets if needed.
   - Save current `composer.json` and `composer.lock` state through Git.
2. Current v13 health:
   - Update to the latest TYPO3 13.4 patch release first.
   - Run all pending v13 upgrade wizards only after approval.
   - Update the reference index only after approval.
   - Flush and warm caches.
   - Fix existing test failures before upgrading.
3. Dependency readiness:
   - Update direct extensions to the latest versions compatible with v13.
   - Resolve Composer blockers shown by `why-not` and `prohibits`.
   - Decide replace/remove strategy for incompatible extensions.
   - If `mask/mask` is installed, apply the `typo3-mask-to-content-blocks` skill now: install `nhovratov/mask-to-content-blocks` and `friendsoftypo3/content-blocks`, run `mask-to-content-blocks:migrate`, then **immediately remove `mask/mask` and `nhovratov/mask-to-content-blocks`** (per that skill's sequencing — otherwise Mask's definitions silently win over the migrated Content Blocks), then validate with `content-blocks:lint` and complete the manual review checklist. This must be fully done before Phase 4 (Composer upgrade to v14).
4. Automated refactors:
   - Run Rector dry-run and review output.
   - Run Fractor dry-run for Fluid, TypoScript, XML, and YAML changes.
   - Apply automated changes only after reviewing the dry-run scope.
5. Renovate (only if the repository has a Renovate config — check, do not assume):

```bash
ls renovate.json .renovaterc .renovaterc.json .github/renovate.json 2>/dev/null
```

   If one exists, apply the `typo3-renovate-optimization` skill now, before changing any Composer constraint. Two things matter at this point in the upgrade, both of which are cheap now and expensive later:
   - **Verify that Renovate can currently build the lock file at all.** A project whose Renovate has been silently failing (a private Composer repository without `hostRules` is the usual cause) is very likely not on the latest v13.4 patch release either, which contradicts step 2 above. `Detected empty commit - aborting git push` in the Dependency Dashboard is the symptom to look for — it names no cause, so read the log, not the dashboard.
   - **Note any `allowedVersions` cap now, and record it in step 6's risk list.** A cap such as `"<=13.4.99"` will silently block every v14 update after the upgrade, and nothing will report it. It gets lifted in Phase 5, not here — during the upgrade it is a useful brake against Renovate opening competing PRs.

   Renovate PRs landing mid-upgrade also cause avoidable merge conflicts. If the upgrade branch will be open for more than a day, consider pausing Renovate for the repository in the Mend portal instead of editing the config — a pause is trivially reversible, a config change is one more thing to remember to undo.

6. Documentation:
   - Record known risks, blocked extensions, target TYPO3 version, target PHP version, and rollback plan.

## Migration Plan Output

When asked for a plan, use this structure:

```markdown
# TYPO3 13 to 14 Migration Plan

## Executive Summary
- Current TYPO3/PHP versions:
- Target TYPO3/PHP versions:
- Upgrade readiness:
- Primary blockers:
- Recommended approach:

## Extension Compatibility Matrix
| Extension | Current | Target | Status | Evidence | Required action |

## Pre-Upgrade Checklist
- [ ] Backup database and files
- [ ] Update to latest v13.4 patch
- [ ] Run v13 upgrade wizards
- [ ] Update reference index
- [ ] Resolve Composer blockers
- [ ] If `mask/mask` is installed: migrate to Content Blocks (`typo3-mask-to-content-blocks` skill) and remove `mask/mask`
- [ ] Run Rector dry-run
- [ ] Run Fractor dry-run
- [ ] Confirm test baseline

## Step-by-Step Execution
1. Create branch and baseline evidence
2. Update PHP/DDEV if required while staying on TYPO3 13
3. Update extensions compatible with v13 and v14
4. Apply Rector and Fractor pre-upgrade changes
5. Change TYPO3 Composer constraints to target v14
6. Run Composer update with all dependencies
7. Run TYPO3 upgrade wizards
8. Apply post-upgrade Rector and Fractor changes
9. Fix extension and sitepackage issues
10. Run full verification
11. Prepare deployment and rollback notes

## Commands
Provide exact DDEV-first commands for this project.

## Risks And Rollback Points
List risk, impact, detection method, mitigation, rollback point.

## Verification Matrix
| Area | Command/manual check | Expected result |
```

## Execution Protocol

### Phase 1: Baseline And Branch

```bash
git status --short
git switch -c codex/typo3-v14-upgrade
ddev start
ddev composer install
ddev npm install
```

Only create the branch if the user has not already chosen one. If the worktree is dirty, identify unrelated changes and do not overwrite them.

### Phase 2: Current v13 Stabilization

```bash
ddev composer update "typo3/*" --with-all-dependencies
# Requires approval: upgrade wizards can modify persisted data.
ddev typo3 upgrade:run
# If the project uses a different command name, inspect `ddev typo3 list upgrade` first.
# Requires approval: reference-index updates write to the database.
ddev typo3 referenceindex:update
ddev typo3 cache:flush
ddev typo3 cache:warmup
ddev exec vendor/bin/phpunit
ddev playwright test
```

Adapt command names to the installed TYPO3 console version. If an upgrade command is unavailable, use the backend Upgrade module and document manual steps.

### Phase 3: Rector And Fractor Before Composer Upgrade

Run dry-runs, inspect the diff, then apply only relevant changes:

```bash
ddev exec vendor/bin/rector process --dry-run
ddev exec vendor/bin/rector process
ddev php vendor/bin/fractor process --dry-run
ddev php vendor/bin/fractor process
```

After changing Fluid, TypoScript, YAML, XML, XLF, or `.htaccess`, run Fractor dry-run again to confirm no remaining automated findings.

### Phase 4: Composer Upgrade To TYPO3 14

Generate the exact Composer command from installed TYPO3 core packages. Prefer upgrading all installed TYPO3 core packages together:

```bash
ddev composer require --update-with-all-dependencies \
  "typo3/cms-core:^14.3" \
  "typo3/cms-backend:^14.3" \
  "typo3/cms-frontend:^14.3"
```

Do not blindly use this sample. Include every installed `typo3/cms-*` package from the project and remove packages that no longer exist in v14. Use `composer why-not` to resolve conflicts before forcing changes.

### Phase 5: Post-Upgrade Wizards And Refactors

```bash
ddev composer dump-autoload
ddev typo3 cache:flush
ddev typo3 upgrade:list
# Requires approval: upgrade wizards can modify persisted data.
ddev typo3 upgrade:run
# Requires approval: schema updates write to the database.
ddev typo3 database:updateschema
# Requires approval: reference-index updates write to the database.
ddev typo3 referenceindex:update
ddev exec vendor/bin/rector process --dry-run
ddev php vendor/bin/fractor process --dry-run
```

Run relevant upgrade wizards. For TYPO3 14, check official docs for current required wizards; scheduler task migration is one known area when `typo3/cms-scheduler` is installed.

**Adjust Renovate before closing the upgrade** (only if the repository has a Renovate config). Any `allowedVersions` cap recorded during pre-upgrade preparation now points at the old major and blocks every v14 patch release — silently, with no PR and no warning:

```bash
grep -n "allowedVersions" renovate.json
```

Raise or remove it deliberately together with the user (it is a release-policy decision, never an automatic edit), and re-check the config with `typo3-renovate-optimization` — the PHP platform constraint and the set of installed `typo3/cms-*` packages both changed in Phase 4, and Renovate reads both. An upgrade that leaves Renovate capped at the previous major looks finished and quietly stops delivering security patches.

### Phase 6: Verification

Use the repository's completion gates. Typical checks:

```bash
ddev composer ci:composer:normalize
ddev exec vendor/bin/phpunit
ddev npm run build
ddev playwright test
ddev typo3 cache:flush
ddev typo3 cache:warmup
```

Manually verify:

- TYPO3 backend login and key modules
- Frontend pages in all configured languages
- Language switcher, hreflang, routes, and redirects
- Forms, scheduler tasks, CLI commands, and custom content blocks
- Accessibility: keyboard navigation, focus, labels, contrast, screen reader smoke checks
- RTL rendering for Urdu or other RTL site languages
- Error logs, deprecation logs, and browser console

## Using Rector

Before using Rector, inspect `rector.php` and installed packages. Upgrade or add TYPO3 Rector sets only when compatible with the target. Use dry-run output to separate safe mechanical changes from changes needing human review.

Good practice:

- Commit or checkpoint before applying Rector.
- Run Rector on focused paths if the full run is too noisy.
- Review changes to public APIs, dependency injection, event listeners, and TCA carefully.
- Run PHPUnit and selected Playwright tests after applying Rector.

## Using Fractor

Fractor is required after changes to Fluid, TypoScript, XML, YAML, XLF, and `.htaccess` when available in the project. Use it for automated modernization and formatting where rules exist.

Good practice:

- Run Fractor dry-run before and after major upgrade edits.
- Review template changes for accessibility and translation behavior.
- Verify TypoScript and site set changes in both frontend and backend.
- Keep Fractor changes separate from hand-written functional changes when possible.

## Completion Report

When done, report:

- TYPO3/PHP versions before and after
- Composer packages changed
- Extension compatibility outcomes
- Rector and Fractor changes applied
- Upgrade wizards run
- Database/schema/reference-index actions
- Tests and manual checks performed
- Known residual risks or follow-up tasks
- Deployment and rollback instructions

If the upgrade is not fully completed, clearly separate completed work, blockers, and next executable steps.

## Official Documentation To Check

Use current official documentation during each real upgrade because TYPO3 14 guidance and extension compatibility can change:

- TYPO3 14 major upgrade notes: `https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/Administration/Upgrade/Major/Version14.html`
- TYPO3 pre-upgrade tasks: `https://docs.typo3.org/m/typo3/reference-coreapi/14.3/en-us/Administration/Upgrade/Major/PreupgradeTasks/Index.html`
- TYPO3 Composer major upgrade workflow: `https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/Administration/Upgrade/Major/UpgradeCore.html`
- TYPO3 Composer migration and version constraints: `https://docs.typo3.org/m/typo3/reference-coreapi/14.3/en-us/Administration/Upgrade/MigrateToComposer/MigrationSteps.html`

## Companion Skills

- **`typo3-mask-to-content-blocks`** — required whenever `mask/mask` is installed; migrates Mask content elements to Content Blocks before the Composer upgrade to v14 (Mask has no v14-compatible version).
- **`typo3-content-blocks`** — for creating, editing, or troubleshooting any Content Block (`config.yaml`, templates, `content-blocks:lint`) encountered during the upgrade, including ones produced by the Mask migration.
- **`typo3-renovate-optimization`** — whenever the repository has a Renovate config. Used twice: in pre-upgrade preparation (step 5) to confirm Renovate is not silently broken and to record any version cap, and in Phase 5 to lift that cap and re-check the configuration against the new major. Credentials for private Composer repositories stay with `typo3-elts-renovate` and `typo3-mont3-monitoring`.

## License

This skill is licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](../../LICENSE).

Copyright (c) 2026 Sven Kalbhenn ([https://www.skom.de](https://www.skom.de)).

## Load References As Needed

- Rector and Fractor command reference: [references/command-reference.md](references/command-reference.md)
- Upgrade plan template and documentation links: [references/plan-template.md](references/plan-template.md)
- Evaluation cases: [evals/evals.json](evals/evals.json)

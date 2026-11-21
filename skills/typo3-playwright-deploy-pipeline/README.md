# TYPO3 Playwright Deploy Pipeline

## What this skill solves

Projects that deploy every push to `main` straight to production have no safety net, which also rules out Renovate automerge. This skill adds a pipeline proven in production TYPO3 projects: a testing instance, Playwright smoke tests before production, production smoke tests with automatic rollback, Slack alerts and serialised runs, and finally TYPO3 Core automerge.

## Use when

- A project should get a testing stage with smoke tests in front of production.
- Renovate automerge should be switched on (or back on) safely.
- An existing pipeline skips its rollback job, its workflow file is rejected, or it rolled back a good deploy.

## Expected outputs

- A filled-in server checklist for the user (subdomain, database, shared files, Basic Auth).
- Repository changes: site config, `.hosts.yml`, `deploy.php`, Playwright files, workflow, `.gitignore`.
- Project-specific smoke tests for the pages the user lists (optionally with hints like "Kontaktformular"), verified against DDEV and production.
- GitHub secrets set, a green first run, Renovate automerge for the Core group, a `CLAUDE.md` section.

## Context requirements

- Composer-based TYPO3 project with Deployer and a GitHub Actions deploy workflow.
- SSH access to the server for the user; gh CLI with repository admin rights.
- Node, DDEV and `actionlint` locally.

## Installation

Lives in the user's skills repository (`~/.claude/skills/typo3-playwright-deploy-pipeline/`).

## Example prompts

- "Bau in <projekt> das Testing mit Playwright ein, mit Testing-Instanz vor Production."
- "Ich will für <projekt> den Automerge wieder einschalten, dafür braucht es vorher eine Testing-Stufe."
- "Der Rollback-Job in unserer Pipeline wird immer übersprungen, obwohl die Production-Tests fehlschlagen."
- "Add a testing instance with smoke tests before production to this TYPO3 project."

## Validation

- `actionlint .github/workflows/deployment.yml` reports nothing.
- Both smoke test files pass locally against DDEV and production.
- The first workflow run is green with `rollback-on-failure`, `notify-testing-failure` and `notify-production-cancelled` skipped.

## Related skills

- `typo3-deployer-deployment` — Deployer recipe and single-stage deploy.
- `typo3-playwright-ddev` — local Playwright in DDEV.
- `typo3-playwright-workflow` — local verification after frontend changes.
- `typo3-renovate-troubleshooting` — Renovate opens no PRs or does not merge.

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

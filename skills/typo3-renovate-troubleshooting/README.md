# TYPO3 Renovate Troubleshooting

## What this skill solves

Renovate (Mend-hosted GitHub App) sometimes opens no PR for a TYPO3 project and leaves only "Detected empty commit - aborting git push" in the Dependency Dashboard. This skill finds the real Composer error in the Mend log, maps it to one of four known causes, verifies the fix by reproducing Renovate's command locally, and rolls fixes out across all repositories of the organisation without triggering deploys.

## Use when

- The Dependency Dashboard shows "Detected empty commit - aborting git push".
- An update is listed under "Other Branches" but no branch or PR appears.
- A scheduled monitoring check (if you run one, e.g. a weekly issue in a monitoring repository) lists affected repositories.
- A `renovate.json` change has to reach many repositories at once.

## Expected outputs

- The cause per repository, backed by the Composer `stderr` from the Mend log.
- A validated fix as PR (one repository) or direct commits with `[skip ci]` (many repositories, after approval).
- Confirmation that Renovate opened the PR with a `composer.lock` change.
- An organisation-wide list of repositories with the same problem.

## Context requirements

- `gh` CLI with read access to the organisation (write access for fixes).
- Composer, PHP and Node locally.
- A browser session logged in on developer.mend.io for the job logs.
- The user's local project checkouts with `auth.json` for reproductions with private repositories.

## Installation

Lives in the user's skills repository (`~/.claude/skills/typo3-renovate-troubleshooting/`).

## Example prompts

- "Renovate macht bei acme/website keinen PR für das neue TYPO3, was ist da los?"
- "Im Dashboard steht wieder 'Detected empty commit - aborting git push'."
- "Unser Renovate-Monitoring listet acht Repos, bitte die Ursachen finden und fixen."
- "Prüf mal alle Projekte, ob irgendwo hostType in den hostRules fehlt."

## Validation

- `python3 scripts/scan_org.py --org <your-org> --only hostrule` reports no finding after a host rule sweep.
- `gh pr list --author app/renovate` shows the new PR with `composer.lock` in its files.

## Related skills

- `typo3-elts-renovate` — ELTS repository, host rule and Mend secrets.
- `typo3-mont3-monitoring` — MONT3 extension, host rule and Mend secrets.
- `typo3-renovate-optimization` — baseline `renovate.json` and single-repo review.

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

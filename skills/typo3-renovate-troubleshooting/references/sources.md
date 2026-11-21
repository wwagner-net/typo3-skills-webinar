# Sources

Verified: 2026-10-23 against Mend-hosted Renovate 44.164–44.176 (Community plan), Renovate source 44.178.5 (npm), Composer 2.10.3, on TYPO3 12.4 / 13.4 / 14.3 projects
Practical test: passed on 2026-10-23 — live diagnosis and fix of 15+ client repositories in one agency GitHub organisation; scripts run against that organisation (see bottom)

## Official documentation

- Renovate configuration options (`hostRules`, `rangeStrategy`, `cloneSubmodules`, `automerge`, `automergeType`, `schedule`): https://docs.renovatebot.com/configuration-options/
- Renovate Composer manager: https://docs.renovatebot.com/modules/manager/composer/
- Renovate config validation: https://docs.renovatebot.com/config-validation/
- Mend-hosted app, secrets and logs: https://docs.renovatebot.com/mend-hosted/overview/ and https://developer.mend.io
- Composer platform config (`config.platform.php`): https://getcomposer.org/doc/06-config.md#platform
- GitHub contents API: https://docs.github.com/en/rest/repos/contents
- Skipping workflow runs with `[skip ci]`: https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-workflow-runs/skipping-workflow-runs

## Evidence per claim

| Claim / section | Source |
|---|---|
| Empty commit when `composer update` fails with `rangeStrategy: update-lockfile`; log sequence `Composer requirements cannot be resolved` / `Failed to generate composer.lock` → `No updated lock files in branch` → `Detected empty commit - aborting git push` | Mend job logs of several client projects, 2026-10-23 |
| Composer error only at DEBUG level, default log view looks clean | Mend portal job view; a failing job was reported as "no error in the log", 2026-10-23 |
| "Repository Problems" missing although the warning persists | dashboards vs. logs of two client projects after manual runs, 2026-10-23 |
| Branch test (update under Other Branches, branch missing) | dashboards and `git/ref/heads/...` API of the affected repos; also used by a scheduled monitoring check |
| Log endpoint `/api/repos/github/<org>/<repo>/jobs/<uuid>/logs` works with session cookie; job list endpoint returns `Missing Auth Header` | browser fetch on developer.mend.io, 2026-10-23 |
| Without PHP pin Renovate installs newest PHP (`install-tool php 8.5.11`) | Mend log of a client project; fix (`config.platform.php`) confirmed by Core PRs in three further projects |
| `news 12.3.1 requires php >= 8.1 < 8.5` example | Mend log of a client project; local reproduction with PHP 8.5.12 |
| `getAuthJson()` uses `findAll({ hostType: "packagist" })`; `findAll` filters `rule.hostType === hostType` | renovate 44.178.5 `dist/modules/manager/composer/artifacts.js` lines 24–61, `dist/util/host-rules.js` line 451 |
| Rule without `hostType`: lookups authenticated, Composer 401; fix opens PR within a minute | two client projects (fix PR → Renovate PR within a minute), 2026-10-23; 8 further repos |
| Missing host rule after adding MONT3 | `renovate.json` vs. `composer.json` of two client projects, 2026-10-23 |
| Transitive core package (`jweiland/events2` → `typo3/cms-reactions`) blocks Core group; direct require fixes it | one client project: Mend log, local reproduction with Renovate's command, fix PR → Renovate Core PR |
| Submodule not cloned by default; `cloneSubmodules: true`; clone log line | Mend logs of one client project before/after the fix; `composer update` after the change not yet observed |
| `external-host-error` / ETIMEDOUT on packagist.org is temporary | failed job of a client project, success on the next manual run |
| `[skip ci]` prevents push-triggered workflows | 106 commits via contents API, `actions/runs?head_sha=` total_count 0 for each, 2026-10-23 |
| 25 repositories carry automerge (in packageRules) | `scan_org.py --only automerge`, 2026-10-23 |
| Branch automerge effective in 19 repositories (renovate[bot] commits on main without PR, committer GitHub); Playwright gate only in two of them; PR automerge repos showed no such merges | commit/PR API check of the last 6 Renovate commits per repository and deployment workflow contents, 2026-10-23 (corrects the initial assumption that only the Playwright projects merge) |
| Deploy failure `Connection closed` caused by deactivated hosting account | one client project whose hosting account had been deactivated, 2026-10-23 |
| Mend queue: manual jobs PENDING up to ~45 min | Mend portal job lists of two client projects, 2026-10-23 |
| zsh does not word-split `$PKGS` | local reproduction, 2026-10-23 |
| Global `COMPOSER_HOME` interfered (unrelated credentials for another private host) | local reproduction, 2026-10-23 |

Script tests on 2026-10-23:
- `scan_org.py --deep` against an organisation with 142 repositories: 0 hostrule, 0 submodule, 0 transitive findings after the day's fixes; 20 php findings; automerge detection fixed after the first run missed rules inside `packageRules` (re-run: 25).
- `mend_job_summary.js`: same logic used live for 10 repositories.
- `push_contents.py`: same logic used for 106 commits (81 + 24 + 1).

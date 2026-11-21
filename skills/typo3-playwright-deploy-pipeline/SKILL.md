---
name: typo3-playwright-deploy-pipeline
description: "Add a testing stage with Playwright smoke tests in front of production to a Composer-based TYPO3 project deployed with Deployer and GitHub Actions: deploy to testing.<domain>, run tests/e2e/smoke.spec.ts against it, deploy production only if green, run production-smoke.spec.ts, roll back automatically on failure, notify Slack, serialise runs with concurrency, and only then enable Renovate automerge for the TYPO3 Core group. Templates are derived from pipelines running in production TYPO3 projects. Use when a project should get a testing pipeline in front of production, a testing instance before production, automatic rollback, safe Renovate automerge, or when such a pipeline skips its rollback job, rejects the workflow file, or rolls back a good deploy. Do not use for local Playwright setup in DDEV (typo3-playwright-ddev), routine frontend checks (typo3-playwright-workflow) or a plain Deployer setup without testing stage (typo3-deployer-deployment)."
license: CC-BY-4.0
compatibility: Derived from production pipelines of TYPO3 13.4 (PHP 8.3) and TYPO3 14.3 (PHP 8.5) projects on shared hosting (Mittwald in the reference projects; other hosts with SSH work the same way), Deployer 8 via `composer global require deployer/deployer:^8`, GitHub Actions with Node 24 and @playwright/test, Renovate via the Mend GitHub App. Needs SSH access to the server (user), gh CLI, Node and DDEV locally.
---

# TYPO3 Playwright Deploy Pipeline

Turns a single-stage "push to main → deploy production" project into a proven two-stage pipeline: testing deploy → Playwright smoke tests → production deploy → production smoke tests → automatic rollback, with Slack alerts and serialised runs. `templates/` is derived from workflows running in real projects; adjust every `ADJUST`/`example.org` value to the target project. Server work (subdomain, database, shared files) is done by the user.

## Workflow

1. **Survey the project, read-only.** Read `.github/workflows/*.yml`, `deploy.php`, `.hosts.yml`, `config/sites/*/config.yaml`, `composer.json` (is `helhum/dotenv-connector` installed, are there private Composer repositories), `renovate.json`, `.ddev/config.yaml` and `gh secret list -R <org>/<repo>`. Note production URL, PHP version from the existing workflow, server, SSH user, production deploy path and the complete `shared_files`/`shared_dirs` lists of `deploy.php` (each shared file needs a testing copy). Check for committed credentials with `git ls-files config.sh auth.json .env 'config/system/additional.php'` and read what is tracked: report a committed `config.sh` with database passwords to the user (remove from Git, rotate the password) before going on.
   **Complete when:** you can fill every `ADJUST`/`example.org` value of the templates.

2. **Agree the testing instance with the user.** Propose `testing.<domain>` and `<…>/testing` next to the production deploy path, and hand over the server checklist from [references/server-setup.md](references/server-setup.md) with the concrete values filled in: subdomain with document root `<testing>/current/public` and SSL, own database, shared `additional.php` and `.env`, a testing copy of every other shared file from `deploy.php` (e.g. `public/.htaccess`, `config/sites/<site>/settings.yaml`), `fileadmin` as a symlink to production's (warn: never delete files in testing), Basic Auth, copy of the production database. Show these three as ready-to-paste blocks in the dialog, with project paths and hosts filled in and only secrets left as placeholders: the testing `shared/config/system/additional.php`, the Basic Auth `.htaccess` plus the `htpasswd` commands, and the `mysqldump … | mysql …` command that copies the production database into the testing database (all three in [references/server-setup.md](references/server-setup.md)). Check the result read-only afterwards: in auto mode the classifier blocks SSH reads on the production server even after the user agreed, so hand the check over as a `! ssh …` command for the user to run instead of trying it first. Also ask which testing domain the user can route with SSL (see server-setup item 1).
   **Complete when:** the user confirms the server side and the read-only checks pass (`shared/.env` and `shared/config/system/additional.php` exist in both deploy paths, the subdomain answers).

3. **Change the repository** as in [references/repo-changes.md](references/repo-changes.md): `helhum/dotenv-connector` (Composer change, ask first), `baseVariants` in the site configuration, `testing` host in `.hosts.yml`, `.env` as shared file, the test tooling in the rsync excludes, the `rollback:if_live` task and a non-fatal `language:update` in `deploy.php`, `package.json` + committed `package-lock.json`, `playwright.config.ts`, `tests/e2e/smoke.spec.ts`, `tests/e2e/production-smoke.spec.ts`, `.gitignore`, and `.github/workflows/deployment.yml` from [templates/deployment.yml](templates/deployment.yml). Keep URLs identical in site config, workflow `env:` and `playwright.config.ts`.
   **Complete when:** no `example.org` or `ADJUST` is left (`grep -rn -e example.org -e ADJUST .github playwright.config.ts tests`).

4. **Write the project-specific tests.** Keep the generic checks of the templates (backend login form, start page, `/impressum`, `/datenschutz`, 404, robots.txt, sitemap.xml). Then **ask the user which additional pages to test**: one or any number of URLs, one per line, each optionally followed by a hint what exactly to check on it (e.g. `/kontakt: Kontaktformular`, `/shop/bestellung: Bestellformular`). Wording of the question, URL normalisation and how hints become checks: [references/test-scope.md](references/test-scope.md). Paths without a hint go into `SUBPAGES`; paths with a hint get their own test in both spec files, with selectors read from the real page. Forms are never submitted. Add a site-wide check such as the logo, and do not match bare `404`/`500` in the body text (see pitfalls). Run them locally against DDEV and against the live production URL:

   ```bash
   npm ci && npx playwright install chromium
   CI=1 BASE_URL=https://<project>.ddev.site npx playwright test tests/e2e/smoke.spec.ts --project=chromium
   CI=1 BASE_URL=https://<production-domain> npx playwright test tests/e2e/production-smoke.spec.ts --project=chromium
   ```

   Every assertion in `production-smoke.spec.ts` must pass against production now; a wrong assertion rolls back a good deploy later (see [references/pitfalls.md](references/pitfalls.md)).
   **Complete when:** the user's page list is answered (or explicitly empty), every listed page is covered in both spec files, and both runs are green.

5. **Validate the workflow** with `actionlint .github/workflows/deployment.yml`. Keep the template's pinned `deployer/deployer:^8`, `ubuntu-24.04` runners and the Chromium-only install with browser cache. Check the `if:` conditions of `notify-testing-failure`, `rollback-on-failure` and `notify-production-cancelled` against [references/pitfalls.md](references/pitfalls.md): scoped to the `needs` results, timeouts (`cancelled`) alert but never roll back, no `secrets` in any `if:`, and the rollback step calls `dep rollback:if_live`, never a plain `dep rollback`.
   **Complete when:** actionlint reports nothing.

6. **Set the GitHub secrets.** `HTTP_AUTH_USER`, `HTTP_AUTH_PASS`, `SLACK_WEBHOOK_URL` (an Incoming Webhook from the team's Slack workspace, usually kept in the team's password manager) and, with private Composer repositories, `COMPOSER_AUTH_JSON`. Values come from the user; set them with `gh secret set <NAME> --repo <org>/<repo>` after checking `git remote -v`, then report which ones were set.
   **Complete when:** `gh secret list` shows every secret the workflow references.

7. **First run.** Pushing to `main` deploys testing and then production, so get the user's go-ahead, push, and watch the run (`gh run watch`). All of `deploy-testing`, `playwright-tests`, `deploy-production`, `production-smoke-tests` must succeed; `notify-testing-failure`, `rollback-on-failure` and `notify-production-cancelled` must be skipped. On some hosts (e.g. Mittwald) a new testing domain can only be routed after this first testing deploy: then `playwright-tests` fails once (production untouched), the user routes the domain, and a push or `gh run rerun <id> --failed` continues. Open the testing URL with Basic Auth and confirm it shows the testing context.
   **Complete when:** the run is green and production serves the new release.

8. **Enable Renovate automerge**, only now and only for the TYPO3 Core group (`automerge: true`, top-level `automergeType: "branch"` and `ignoreTests: true`, see [references/repo-changes.md](references/repo-changes.md)). Remove a leftover "re-enable" `description`. Validate with `npx --yes --package renovate@44 renovate-config-validator renovate.json`.
   **Complete when:** the config validates and is pushed (with the user's go-ahead).

9. **Document** in the project `CLAUDE.md` and `README.md` (pipeline order, exact test paths, `if:` rule, URLs to keep in sync, shared `fileadmin` warning) and delete an outdated setup guide copied over from another project, if there is one; this skill replaces it. Best done in step 3, inside the same commit as the code: GitHub skips the whole push when the newest commit carries `[skip ci]`, so a documentation commit with `[skip ci]` on top of unpushed code suppresses the first pipeline run.
   **Complete when:** the section is committed.

## Safety

- Every push to `main` deploys; ask before each push, including the documentation commit (or use `[skip ci]` for pure documentation with the user's consent; only when no unpushed code commits sit below it, because `[skip ci]` on the newest commit skips the run for the whole push).
- Composer changes (`helhum/dotenv-connector`) need approval.
- Never commit database credentials, `config.sh`, `auth.json` or Basic Auth passwords; they live in server shared files, local ignored files or GitHub secrets.
- Testing never uses the production database.
- Do not enable automerge before the pipeline has run green and Slack alerts work: an automerged update that breaks testing leaves `main` broken, and every later push fails at the same point.
- Server changes (subdomain, `.htaccess`, shared files, database copy) are done by the user.

## References

- [references/server-setup.md](references/server-setup.md) — layout, checklist and read-only checks for the testing instance.
- [references/test-scope.md](references/test-scope.md) — asking for the pages to test, turning hints (forms, news, search) into checks, no form submits.
- [references/repo-changes.md](references/repo-changes.md) — every file change with snippets, secrets table, Renovate step.
- [references/pitfalls.md](references/pitfalls.md) — `if:` conditions, concurrency, Playwright filters, false rollbacks, Slack.
- [references/sources.md](references/sources.md) — evidence log.
- [templates/deployment.yml](templates/deployment.yml), [templates/playwright.config.ts](templates/playwright.config.ts), [templates/package.json](templates/package.json), [templates/smoke.spec.ts](templates/smoke.spec.ts), [templates/production-smoke.spec.ts](templates/production-smoke.spec.ts) — files to copy.

## Related skills

- `typo3-deployer-deployment` — Deployer recipe and single-stage CI deploy; prerequisite.
- `typo3-playwright-ddev` — local Playwright inside DDEV.
- `typo3-playwright-workflow` — routine local verification after frontend changes.
- `typo3-renovate-troubleshooting` — when Renovate opens no PRs or automerge does not happen.
- `typo3-mont3-monitoring` — MONT3 keys in the production shared `additional.php`.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

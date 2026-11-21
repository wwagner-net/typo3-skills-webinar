# Pitfalls (all hit in the reference projects)

## GitHub Actions `if:` conditions

- A job `if:` that only compares `needs.*.result` is implicitly ANDed with `success()`: the job is skipped as soon as any `needs` did not succeed, although the comparison would be true. Plain `if: failure()` has the opposite problem: it also fires when an earlier job in the chain failed and the jobs in `needs` were merely skipped, which would roll back a production that was never touched. Use both together, scoped:

  ```yaml
  if: failure() && (needs.deploy-production.result == 'failure' || needs.production-smoke-tests.result == 'failure')
  ```

  Same pattern for `notify-testing-failure` with `deploy-testing` / `playwright-tests`.
- A job that exceeds `timeout-minutes` ends as `cancelled`, not `failure`, and so does the whole run. `failure() && (… == 'failure')` then skips the Slack alert (one reference project: Playwright hung 15 minutes, no message). `notify-testing-failure` therefore uses `(failure() || cancelled())` and accepts both results; a manual cancel also alerts, which is acceptable. `rollback-on-failure` deliberately stays on `failure` only: after a timeout it is unclear whether Deployer passed `deploy:symlink`, so a rollback could reset a good release. `notify-production-cancelled` alerts instead and points at `dep deploy:unlock production` (an aborted deploy keeps its lock).
- The `secrets` context is not allowed in any `if:`. GitHub rejects the whole workflow file and the run ends after 0 seconds without a single job ("This run likely failed because of a workflow file issue"). Check secrets inside `run:` (`if [ -z "$SLACK_WEBHOOK_URL" ]; then exit 0; fi`).
- Validate with `actionlint` (`brew install actionlint`, `actionlint .github/workflows/deployment.yml`). A plain YAML linter catches neither of the two points above.

## Concurrency and timeouts

```yaml
concurrency:
  group: deploy-${{ github.ref }}
  cancel-in-progress: false
```

Without it, two quick pushes (e.g. back-to-back Renovate automerges) race and an older, slower run can deploy its code to production after a newer one. `cancel-in-progress: false` queues runs instead of aborting a deploy or rollback midway. Every job has `timeout-minutes` (GitHub's default is 360), so a hanging SSH or rsync does not block the queue.

## Playwright

- The CLI file filter is a substring match: `playwright test smoke.spec.ts` also runs `production-smoke.spec.ts`. Always pass the path (`tests/e2e/smoke.spec.ts`), in the workflow and in `package.json` scripts.
- Use the `request` fixture for `robots.txt`, `sitemap.xml` and 404 checks. Chromium transforms TYPO3's `/sitemap.xml` (XML with XSLT) into rendered HTML on `page.goto()`.
- `ignoreHTTPSErrors: !process.env.CI`: the `request` fixture uses Node's TLS stack, which does not trust DDEV's mkcert certificate (`unable to verify the first certificate` locally). Certificate checks stay on in CI.
- Install only Chromium in CI (`npx playwright install --with-deps chromium`). The config runs only the `chromium` project when `CI` is set; a plain `--with-deps` also pulls Firefox, WebKit and their apt packages and hung for more than ten minutes in a reference project until the 15-minute job timeout.
- `Cannot find module '@playwright/test'` with an existing `package.json`: `node_modules` is empty (e.g. only `npm ci --dry-run` ran); run `npm ci`.

## Production smoke tests and false rollbacks

A production smoke test that asserts something production never delivered rolls back a perfectly good deploy. One reference project expected an `X-Frame-Options` header on the frontend, which only the TYPO3 backend sets, and rolled back a clean release. Run `production-smoke.spec.ts` against the live URL **before** the first pipeline run and fix every failing assertion:

```bash
BASE_URL=https://example.org CI=1 npx playwright test tests/e2e/production-smoke.spec.ts --project=chromium
```

## Rollback after a deploy that never went live

`dep rollback` does not know which release the failed run built. It reads the live `current` symlink and steps back one release from there. When `deploy-production` fails *before* `deploy:symlink` (observed in a reference project: `language:update` hit `cURL error 28: SSL connection timeout` on `localize.typo3.org`), the previous release is still live and healthy, and `rollback-on-failure` then replaced release 131 with 130 and marked 131 `BAD_RELEASE`. The site silently ran an older release until the next deploy.

- Call `dep rollback:if_live production` (task in [repo-changes.md](repo-changes.md)): it compares `readlink current` with the newest entry of `releases_list`, skips the rollback when they differ and marks the unlinked release `BAD_RELEASE`, so a later rollback never lands on it (`rollback_candidate` only skips releases with that marker).
- Keep tasks that depend on external services out of the fatal path before `deploy:symlink`; `language:update` only warns (see [repo-changes.md](repo-changes.md)).
- If it already happened: `dep run '{{bin/symlink}} releases/<good> {{current_path}}' production`, or push to deploy a fresh release.

## Health checks

The workflow waits until the URL answers and the HTML contains `typo3`. A site whose markup never contains that string (e.g. with the generator meta tag removed) never becomes "ready"; adjust the `grep` to a string the site really renders.

## Slack

`curl` without `-f` exits 0 even when Slack rejects the payload. Check the step log for Slack's answer: `ok` on success, `invalid_payload` or `channel_not_found` otherwise. One webhook serves all projects; the repository name is in `username` and the headline so messages in a shared channel stay distinguishable.

## Runner, Deployer and browser install

- Pin the runner (`runs-on: ubuntu-24.04`). `ubuntu-latest` moves to Ubuntu 26 from 2026-10-19; a silent image switch can break `playwright install --with-deps` (apt packages) or PHP setup without any repository change.
- Pin Deployer's major version (`composer global require deployer/deployer:^8`). Unpinned, CI installed Deployer 8.0.5 in a reference project although the old workflow had `^7`; it worked, but the next major would arrive just as silently. Check the version in the "Install Deployer" log (`Locking deployer/deployer (vX)`).
- Cache `~/.cache/ms-playwright` keyed by the Playwright version and install only Chromium; on a cache hit only `npx playwright install-deps chromium` runs for the system packages.

## Body text checks

Do not match bare `404` or `500` in the page body: phone numbers, dates, prices or opening hours contain them, and in `production-smoke.spec.ts` that rolls back a healthy release. The HTTP status assertion covers real error pages; keep only phrases like "Seite nicht gefunden".

## `[skip ci]` and unpushed commits

GitHub decides by the newest commit of a push. A documentation commit with `[skip ci]` on top of unpushed code commits skips the run for all of them, including the first pipeline run. Put the documentation into the code commit, or push the code first.

## Action versions

Node runtime deprecation warnings come from old action versions. The references use `actions/checkout@v7`, `actions/setup-node@v7`, `actions/upload-artifact@v7`, `webfactory/ssh-agent@v0.10.0`.

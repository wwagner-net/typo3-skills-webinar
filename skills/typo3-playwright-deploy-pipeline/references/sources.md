# Sources

Templates and rules were derived from the deployment workflows of two production TYPO3 projects (TYPO3 13.4 / PHP 8.3 and TYPO3 14.3 / PHP 8.5, Deployer 8, GitHub Actions, shared hosting) and verified in a third rollout (TYPO3 13.4 / PHP 8.3) in October 2026. "Observed" below means: seen in workflow runs, job logs or commits of those reference projects. Customer repositories are not named; the behaviour can be reproduced with the official documentation listed.

## Official documentation

| Topic | Source |
|---|---|
| Job `if:`, implicit `success()`, `failure()` / `cancelled()` | GitHub Docs, Actions → "Expressions" (status check functions) and "Using conditions to control job execution" — https://docs.github.com/actions |
| `secrets` context not available in `if:` | GitHub Docs, Actions → "Contexts reference" (context availability table) |
| `concurrency`, `cancel-in-progress` | GitHub Docs, Actions → "Control the concurrency of workflows and jobs" |
| `timeout-minutes`, timed-out job ends as cancelled | GitHub Docs, Actions → "Workflow syntax" (`jobs.<job_id>.timeout-minutes`) |
| `[skip ci]` is evaluated on the newest commit of a push | GitHub Docs, Actions → "Skipping workflow runs" |
| Runner labels, `ubuntu-latest` migrations | https://github.com/actions/runner-images |
| Workflow linting | https://github.com/rhysd/actionlint |
| CLI file filter (regex/substring match on the path) | https://playwright.dev/docs/test-cli |
| `request` fixture for HTTP checks | https://playwright.dev/docs/api-testing |
| Installing a single browser with system deps | https://playwright.dev/docs/browsers |
| `httpCredentials`, `ignoreHTTPSErrors` | https://playwright.dev/docs/api/class-testoptions |
| Deployer rollback, `releases_list`, `BAD_RELEASE`, shared files | https://deployer.org/docs/8.x/recipe/deploy/rollback, https://deployer.org/docs/8.x/recipe/deploy/release, https://deployer.org/docs/8.x/recipe/deploy/shared; source `recipe/deploy/*.php` in https://github.com/deployphp/deployer |
| `.env` loading via Composer plugin | https://github.com/helhum/dotenv-connector |
| Composer `allow-plugins` | https://getcomposer.org/doc/06-config.md#allow-plugins |
| Site configuration `baseVariants` by application context | TYPO3 Core documentation, "Site handling" → "Base variants" — https://docs.typo3.org |
| `TYPO3_CONTEXT` / application context | TYPO3 Core documentation, "Application context" |
| Renovate `automerge`, `automergeType`, `ignoreTests`, `packageRules` | https://docs.renovatebot.com/configuration-options/ |
| Renovate config validation | https://docs.renovatebot.com/config-validation/ |
| Slack Incoming Webhooks and their error answers | https://api.slack.com/messaging/webhooks |
| `mysqldump --single-transaction`, `--no-tablespaces` | MySQL Reference Manual, "mysqldump" — https://dev.mysql.com/doc/ |
| Apache Basic Auth via `.htaccess` above the document root | Apache HTTP Server documentation, "Authentication and Authorization" and "AllowOverride" |

## Evidence from the reference projects

| Claim / section | Evidence |
|---|---|
| Job chain deploy-testing → playwright-tests → deploy-production → production-smoke-tests → rollback-on-failure, notify-testing-failure | Identical `deployment.yml` in both reference projects; `templates/deployment.yml` derived from it |
| `failure() && (…)` for rollback/notify; secrets not allowed in `if:` | Observed: rollback job never ran with a bare `needs.*.result` comparison; workflow rejected after 0 s with `secrets` in `if:` |
| Exact test file paths because the filter is a substring match | Observed: `smoke.spec.ts` also ran `production-smoke.spec.ts` |
| `request` fixture for sitemap/robots/404; `ignoreHTTPSErrors` only locally | Observed: Chromium rendered the XSLT sitemap as HTML; Node TLS rejected the local DDEV certificate |
| False rollback through a wrong header assertion | Observed: a frontend `X-Frame-Options` assertion (only the backend sets it) rolled back a clean release |
| Timeout ends as `cancelled`, alert skipped | Observed: Playwright job hit the 15-minute limit, `notify-testing-failure` skipped |
| `--with-deps` for all browsers hangs; Chromium only | Observed in the same run during "Install Playwright Browsers" |
| Unpinned Deployer installs the newest major | Observed: "Locking deployer/deployer (v8.0.5)" in a workflow that previously used `^7` |
| Plain `dep rollback` after a failure before `deploy:symlink` replaces the live release with an older one | Observed: `cURL error 28` in `language:update`, rollback job logged "Rolling back to" the previous-but-one release; explained by Deployer's `rollback_candidate` logic (official source above) |
| Extra shared files need testing copies | Deployer creates missing shared files empty (official docs above); observed with `public/.htaccess` and `settings.yaml` |
| dotenv-connector needs `allow-plugins` | Composer error "contains a Composer plugin which is blocked by your allow-plugins config" |
| Bare 404/500 body regex causes false failures | Observed: phone numbers and dates in page content matched |
| Hoster-internal preview domains without SSL; domain routable only after the first deploy | Observed on Mittwald shared hosting; check your own host |
| `fileadmin` symlink testing → production | Design decision of the reference projects to avoid copying gigabytes of media |
| Committed `config.sh` with database password | Observed via `git ls-files` during a rollout; hence the survey step |
| Auto-mode classifier blocks production SSH reads | Observed in Claude Code auto mode; hence the `!` command hand-over |

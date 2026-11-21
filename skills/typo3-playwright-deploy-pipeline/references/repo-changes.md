# Repository changes

All snippets are taken from two production reference projects with identical pipelines apart from URLs and PHP version. Every `example.org`, `<user>`, `<project>` and `<server-ip>` is a placeholder.

## composer.json

`helhum/dotenv-connector`, so the shared `.env` sets `TYPO3_CONTEXT` (Composer change: ask first):

```bash
ddev composer config allow-plugins.helhum/dotenv-connector true
ddev composer req helhum/dotenv-connector
```

The package is a Composer plugin; without the `allow-plugins` entry `composer req` aborts with "contains a Composer plugin which is blocked by your allow-plugins config".

## Site configuration — `config/sites/<site>/config.yaml`

The unconditioned `base` is production; variants switch by application context:

```yaml
base: 'https://example.org/'
baseVariants:
  -
    base: 'https://example.ddev.site/'
    condition: 'applicationContext == "Development"'
  -
    base: 'https://testing.example.org/'
    condition: 'applicationContext == "Development/Testing"'
```

Keep these URLs in sync with `TESTING_URL` / `PRODUCTION_URL` in `deployment.yml` and `playwright.config.ts`.

## `.hosts.yml`

Add a `testing` host next to `production` (same server and user in both references):

```yaml
hosts:
  testing:
    hostname: '<server-ip>'
    remote_user: '<user>'
    port: 22
    deploy_path: '/home/www/<user>/html/<project>/testing'
    url: 'https://testing.example.org'
    typo3_context: 'Development/Testing'
  production:
    hostname: '<server-ip>'
    remote_user: '<user>'
    port: 22
    deploy_path: '/home/www/<user>/html/<project>/production'
    url: 'https://example.org'
    typo3_context: 'Production'
```

## `deploy.php`

- `.env` becomes a shared file next to `additional.php`:

  ```php
  $sharedFiles = [
      'config/system/additional.php',
      '.env',
  ];
  set('shared_files', $sharedFiles);
  ```

- Add the test tooling to the rsync excludes so it never reaches the server:

  ```php
  'node_modules', 'package.json', 'package-lock.json', 'playwright.config.ts',
  '/tests/', '/test-results/', '/playwright-report/', '/blob-report/', '/playwright/.cache/',
  'npm-debug.log*', '.github', 'CLAUDE.md', '.claude', 'sync.sh', 'config.sh',
  ```

- Any other project-specific entry in `shared_files` (e.g. `public/.htaccess`, `config/sites/<site>/settings.yaml`) needs a copy in `testing/shared` before the first testing deploy; Deployer creates missing shared files empty, which breaks rewriting or site settings on testing.
- `keep_releases` at least 2 (the references use 5), otherwise `dep rollback` has nothing to go back to.
- Add `rollback:if_live`; the workflow template and `package.json` call it instead of `rollback`. A plain `dep rollback` always steps back from the live release, so after a deploy that failed before `deploy:symlink` it replaces the healthy release with an older one (see [pitfalls.md](pitfalls.md)):

  ```php
  // Roll back only if the newest release went live. A deploy that failed before
  // deploy:symlink left the previous release in place, a plain rollback would
  // replace that healthy release with an even older one.
  desc('Rollback only if the newest release is live');
  task('rollback:if_live', function () {
      $current = basename(run('readlink {{current_path}}'));
      $latest = get('releases_list')[0] ?? null;
      if ($current !== $latest) {
          info("Newest release $latest never went live, current release $current stays. Skipping rollback.");
          // Keep the half-finished release out of later rollback candidates
          run("echo '" . timestamp() . ",{{user}}' > {{deploy_path}}/releases/$latest/BAD_RELEASE");
          return;
      }
      invoke('rollback');
  });
  ```

- If `deploy.php` runs `language:update` before `deploy:symlink`, make it non-fatal: `localize.typo3.org` times out now and then and would abort an otherwise good deploy.

  ```php
  task('typo3:language_update', function () {
      // localize.typo3.org times out now and then; missing language packs must not abort a deploy
      try {
          run('{{bin/typo3}} language:update');
      } catch (\Deployer\Exception\RunException $e) {
          warning('Language update failed, keeping previous language packs: ' . $e->getMessage());
      }
  });
  ```
- The references run `upgrade:run`, `database:updateschema '*.add,*.change'`, `extension:setup` etc. before `deploy:symlink`; these hit the testing database first, which is the point of the stage.

## Node and Playwright files

Copy from `templates/`:

| Template | Target | Adjust |
|---|---|---|
| `templates/package.json` | `package.json` | `name` |
| `templates/playwright.config.ts` | `playwright.config.ts` | the three URL defaults |
| `templates/smoke.spec.ts` | `tests/e2e/smoke.spec.ts` | `SUBPAGES`, project-specific checks |
| `templates/production-smoke.spec.ts` | `tests/e2e/production-smoke.spec.ts` | same, only assertions production really satisfies |
| `templates/deployment.yml` | `.github/workflows/deployment.yml` (replaces the old single-stage workflow) | URLs, PHP version, remove the `auth.json` steps if there is no private Composer repository |

Then `npm install` once and commit `package-lock.json`: `actions/setup-node` with `cache: 'npm'` needs it, otherwise the pipeline stops with `Error: Dependencies lock file is not found`.

`.gitignore`:

```gitignore
/node_modules
npm-debug.log*
/test-results
/playwright-report
/blob-report
/playwright/.cache
```

## GitHub secrets

| Secret | Value | Note |
|---|---|---|
| `SSH_PRIVATE_KEY`, `SSH_HOST` | deploy key, server IP | usually exist from the old workflow |
| `COMPOSER_AUTH_JSON` | full `auth.json` | only with private Composer repositories |
| `HTTP_AUTH_USER`, `HTTP_AUTH_PASS` | Basic Auth of the testing instance | |
| `SLACK_WEBHOOK_URL` | shared deploy webhook | Slack Incoming Webhook, kept e.g. in the team's password manager; one webhook can serve all projects; must be set per private repository (org secrets are unavailable for private repos on the free plan) |

Set repository secrets with `gh secret set` once the user has supplied the values and agreed (check `git remote -v` first, report afterwards). Never invent or echo secret values.

## `renovate.json` — last step only

Switch TYPO3 Core automerge on only after the pipeline has run green and Slack is configured:

```json
"automergeType": "branch",
"ignoreTests": true,
"packageRules": [
  {
    "matchPackageNames": ["typo3/cms-**"],
    "groupName": "TYPO3 Core",
    "rangeStrategy": "update-lockfile",
    "automerge": true
  }
]
```

`ignoreTests: true` is correct here: the only workflow triggers on push to `main`, so there is no pre-merge check; the testing stage with rollback is the safety net. Keep automerge limited to the Core group. Projects where it was switched off carry a `description` in that rule ("Set automerge to true to re-enable"); remove it when switching back on.

## Project `CLAUDE.md`

Replace any setup guide copied over from another project with a short section: pipeline order, exact test paths, the `if:` rule, where URLs must stay in sync, and that `smoke.spec.ts` runs on testing and `production-smoke.spec.ts` on production.

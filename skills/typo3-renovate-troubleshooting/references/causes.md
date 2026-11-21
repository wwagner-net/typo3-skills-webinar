# Causes of "Detected empty commit - aborting git push"

All causes share one mechanism. TYPO3 projects use `"rangeStrategy": "update-lockfile"` for the Core group, so `composer.lock` is the only file an update changes. When Renovate's `composer update` fails, nothing is left to commit: Renovate logs `No updated lock files in branch`, its fallback "raise PR with lock file errors" cannot fire, and it ends with

```
WARN: Detected empty commit - aborting git push
```

No PR, no error PR. The Dependency Dashboard lists the update under **Other Branches** although the branch does not exist, and the **Repository Problems** section appears only sometimes (it was missing after manually requested runs). The real error is the `stderr` of the `composer update` call, logged at DEBUG level.

First decide whether it is a failure at all: if the log has no `Failed to generate composer.lock` / `Composer requirements cannot be resolved` and no Composer `stderr`, the empty commit is harmless — the update is already on the base branch (merged by hand or automerged) and nothing needs fixing (documented in `typo3-renovate-optimization`, Lane B).

Otherwise identify the cause from that `stderr` and the PHP version Renovate installed (`install-tool php …`):

| `stderr` / log shows | Cause | Section |
|---|---|---|
| `… your php version (8.5.x) does not satisfy that requirement` and `install-tool php 8.5.x` in a project running 8.3 | no PHP platform version pinned | 1 |
| `The 'https://<host>/packages.json' URL required authentication (HTTP 401)` | host rule missing, or without `hostType` | 2 |
| `typo3/cms-core … but these were not loaded, likely because it conflicts with another require` | transitive core package outside the Core group | 3 |
| `… @dev, found … in the lock file but not in remote repositories` | local package is a Git submodule | 4 |
| `external-host-error`, `ETIMEDOUT` on packagist.org, job FAILED | temporary outage at Packagist/Mend | nothing to fix, next run retries |
| new release requires a higher PHP than `config.platform.php` allows | platform pinned too low | Unverified here — listed in `typo3-renovate-optimization`; raise the pin only if production runs that PHP |

Several causes can stack: one project had both 1 and 2; another showed 3 only after 2 was fixed. After every fix, read the next log again.

## 1. No PHP platform version

If `composer.json` sets neither `require.php` nor `config.platform.php`, Renovate installs the **newest** PHP release for `composer update` (log: `install-tool php 8.5.x`). As soon as a locked extension does not allow that release, every update fails:

```
georgringer/news 12.3.1 requires php >= 8.1 < 8.5 -> your php version (8.5.11) does not satisfy that requirement.
```

Renovate logs only `INFO: Composer requirements cannot be resolved`. This cause exists without any private repository and explains failures that predate ELTS or MONT3.

Fix: pin the production PHP version. Take it from the deploy workflow (`php-version:`) and DDEV (`php_version` in `.ddev/config.yaml`); if they differ, ask which one production runs. Refresh the lock hash without updating packages:

```bash
composer config platform.php 8.3
composer update --lock --no-install --no-scripts --no-plugins
composer validate --no-check-publish   # must not report an outdated lock file
```

When `composer update --lock` cannot load a private repository locally, compute the hash with Composer's own class and replace it in `composer.lock`:

```bash
php -r 'copy($argv[1], sys_get_temp_dir()."/c.phar"); require "phar://".sys_get_temp_dir()."/c.phar/vendor/autoload.php";
  echo Composer\Package\Locker::getContentHash(file_get_contents("composer.json"));' "$(readlink -f "$(command -v composer)")"
```

A project that deliberately pins `8.5` (e.g. on a PHP 8.5 server) is fine; the log then shows `install-tool php 8.5.0` and no PHP conflict.

## 2. Host rule missing or without `hostType`

Two variants, both ending in HTTP 401 from the private host:

- **Missing rule.** The host is in `composer.json` `repositories`, but `renovate.json` has no `hostRules` entry for it. Log: `hostRules: no authentication for <host>`. Seen on two projects after MONT3 was added to `composer.json` without updating `renovate.json`.
- **Rule without `hostType`.** The rule exists and the Mend secrets are right, but Renovate's Composer manager builds `COMPOSER_AUTH` only from rules with `"hostType": "packagist"` (`getAuthJson()` → `findAll({ hostType: "packagist" })`; `findAll` compares `rule.hostType === hostType`). Renovate's own lookups do use the rule, so the log shows `authentication already set for <host>` and even finds ELTS-only versions, yet Composer gets 401. Re-entering the secrets changes nothing.

Fix: every private host gets an entry with `hostType`:

```json
{
  "matchHost": "composer.mont3.de",
  "hostType": "packagist",
  "username": "{{ secrets.MONT3_USERNAME }}",
  "password": "{{ secrets.MONT3_PASSWORD }}"
}
```

Before adding an entry, check in the Mend portal (repository → Settings → Credentials) that the referenced secrets exist; ask the user to create missing ones first. Host-specific setup: `typo3-elts-renovate` (ELTS) and `typo3-mont3-monitoring` (MONT3).

## 3. Transitive core package outside the Core group

Authentication and PHP are fine, but the TYPO3 Core group fails:

```
Root composer.json requires typo3/cms-core ^12.4, found typo3/cms-core[v12.4.0, ..., v12.4.51]
but these were not loaded, likely because it conflicts with another require.
```

followed by one "… is locked to version … and an update of this package was not requested" line per extension. Cause: a `typo3/cms-*` package not in the root `require`, pulled in by an extension (live case: `jweiland/events2` → `typo3/cms-reactions`). Every core package requires the **exact** core version. Renovate's Core group only contains core packages from the root `require`, and `--with-dependencies` does not update packages that depend on the listed ones, so the transitive package keeps the core at the old version.

Find it:

```bash
jq -r '.packages[] | select(.name|startswith("typo3/cms-")) | select((.require["typo3/cms-core"] // "") | test("^v?[0-9]+\\.[0-9]+\\.[0-9]+$")) | .name' composer.lock \
  | while read p; do jq -e --arg p "$p" '.require[$p]' composer.json >/dev/null || echo "$p"; done
jq -r --arg p typo3/cms-reactions '.packages[] | select(.require[$p]) | .name' composer.lock   # who pulls it in
```

`scripts/scan_org.py --deep` runs the same check for every repository.

Fix: require the package directly with the project's core constraint (`composer require typo3/cms-reactions:^12.4 --no-update`), refresh the lock hash (section 1), and note in the project's `CLAUDE.md` why it is there, so nobody removes it as unused. Verify with Renovate's command (SKILL.md step 4): core and the transitive package must both move to the new version.

## 4. Local package as Git submodule

A local extension under a `path` repository (e.g. `./packages/*`) is a Git submodule. Renovate does not clone submodules by default, so the directory is empty in its run:

```
Root composer.json requires acme/deepl_translate @dev, found acme/deepl_translate[dev-main]
in the lock file but not in remote repositories, make sure you avoid updating this package to keep the one from the lock file.
```

Check: `.gitmodules` lists a path inside the `path` repository; `composer.lock` shows that package with `"dist": {"type": "path", …}`.

Fix: `"cloneSubmodules": true` in `renovate.json`. The Mend app needs access to the submodule's repository (with "All repositories" it has; the repository is then listed in the Mend portal). On the affected project (submodule URL in SSH form `git@github.com:…`) the log afterwards shows `Cloning git submodule at packages/deepl_translate` without an error. Unverified — a `composer update` with the cloned package has not been observed yet (no pending update since the change); confirm on the next update run.

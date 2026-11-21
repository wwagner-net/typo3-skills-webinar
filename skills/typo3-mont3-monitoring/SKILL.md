---
name: typo3-mont3-monitoring
description: "Install and configure the crontis/mont3 TYPO3 extension (v0.4.x) for centralised logging/monitoring via mont3.de: private Composer repository and auth.json credentials, extension configuration (API domain/key, pinned instance identifier), the Production-only reporting gate, a mandatory check that SYS/sitename is project-specific before any push, the Scheduler task, CI secrets for GitHub Actions/Deployer and Mend hostRules for Renovate. Use when adding MONT3 monitoring to a TYPO3 project, upgrading crontis/mont3 to 0.4, fixing \"API Domain not configured\"/\"instance not registered\"/\"Invalid signature for mont3 agent\", when mont3:send-reports only prints \"Skipped\", when a new MONT3 instance appears after every deploy, when Renovate reports \"Detected empty commit - aborting git push\" in a project with the mont3 repository, or to set up the auth.json-as-CI-secret pattern for any private Composer repository."
license: CC-BY-4.0
---

# TYPO3 MONT3 Monitoring Setup

## Overview

[MONT3](https://mont3.de) is a hosted monitoring/metrics service. The TYPO3 side is the `crontis/mont3` extension, distributed via a **private Composer repository** (`https://composer.mont3.de`) that requires HTTP-Basic credentials. Those credentials must never be committed — they live in a gitignored `auth.json` locally, and (if the project has CI/CD) as a repository secret that gets written to `auth.json` right before `composer install` runs.

This skill is written against **crontis/mont3 v0.4.0** (released 2026-09). Facts verified against that version's source:

| Topic | v0.4.0 behavior |
|---|---|
| CLI | exactly one command, `mont3:send-reports`, **no options** (no `--force`; the service description string "CLI with options" is stale) |
| Reporting gate | sends **only** when `Environment::getContext()->isProduction()` — also true for sub-contexts like `Production/Staging`. Everywhere else it prints `Skipped: mont3 only reports from a Production application context (current: Development).` and exits **0** |
| Config keys | `api_domain`, `api_key`, `instance_identifier` (snake_case) |
| Identifier | a single `instance_identifier`, a random UUID v4 generated **client-side** on the first run if empty (or via the **Generate** button in Extension Configuration). The old `instance_identifier_development` key is gone |
| Agent | if class `Crontis\Mont3Agent\Agent\Agent` is missing, a signed `mont3-agent.phar` is downloaded at runtime into `vendor/crontis/mont3/Resources/Private/Libs/` (needs write access there; re-downloaded after every deploy since `vendor/` is per release) |
| Dependencies | requires `typo3/cms-scheduler` (pulled in automatically if missing → run `extension:setup` afterwards) |

**Do not trust these facts blindly for any other version.** The package's CLI surface and identifier handling have changed between every minor release so far (older versions had `mont3:send-reports-scheduler --force`, a separate development identifier, server-issued identifiers). Always check what is actually installed first:

```bash
ddev composer show crontis/mont3 | grep -E '^versions'
cat vendor/crontis/mont3/CHANGELOG.md | head -30
ddev exec vendor/bin/typo3 list mont3
grep -n "get('" vendor/crontis/mont3/Classes/Configuration/ExtConf.php
grep -n "isProduction\|getContext" -r vendor/crontis/mont3/Classes
```

If the installed version is not 0.4.x, read its `README.md` and `CLAUDE.md` in `vendor/crontis/mont3/` and adapt; if they contradict this file, the vendor source wins.

This skill covers four independent phases. Do only the phases the user actually needs:

1. **Local Composer setup** — always needed.
2. **TYPO3 extension configuration** — always needed (where credentials go, pinned identifier, connection test, Scheduler task).
3. **CI/CD wiring** — only if the project deploys through a pipeline that runs `composer install` (e.g. GitHub Actions).
4. **Renovate / Mend hostRules** — only if the project uses Renovate. **Check** rather than assume: this is the phase that gets forgotten, and its failure is silent.

Phases 3 and 4 solve the same underlying problem — a cloud runner cannot read the developer's local `auth.json` — but separately: a GitHub Actions secret does nothing for Renovate, and Mend secrets do nothing for the deploy pipeline. A project that deploys via CI **and** uses Renovate needs both.

Independent of the phases, the **site name check** (Phase 0.1) is **mandatory** in every run and blocks the push until it is resolved.

At the end, **always** produce the closing report described in "Final Report to the User".

## Phase 0: Survey the project first

Run these before changing anything — the answers decide Phase 2's storage location and whether Phases 3/4 apply:

```bash
grep -n -A12 '"repositories"' composer.json
ls auth.json; grep -n '^auth.json$' .gitignore; git ls-files auth.json
git ls-files config/system/                       # is settings.php / additional.php tracked?
grep -n "shared_files\|'additional.php'\|'auth.json'\|settings.php" deploy.php
ls .github/workflows/ 2>/dev/null && grep -ln "composer install" .github/workflows/*
ls renovate.json .renovaterc .renovaterc.json .github/renovate.json 2>/dev/null
git remote -v
grep -n "'sitename'" config/system/settings.php typo3conf/LocalConfiguration.php 2>/dev/null
```

## Phase 0.1: Site name check (mandatory, blocks the push)

`$GLOBALS['TYPO3_CONF_VARS']['SYS']['sitename']` is transmitted to MONT3 and shown in the **MONT3 dashboard** as the name of the instance (confirmed by the user on a live project; `grep sitename vendor/crontis/mont3` finds nothing in v0.4.0, presumably because the downloaded agent phar reads it). It also appears in the backend title bar, on the login screen and in system mails. Projects created from a template or site package often still carry the template's name, so several customer instances show up in the dashboard with the same meaningless label and can't be told apart.

1. Read the value from the **local** `config/system/settings.php` (v12+) or `typo3conf/LocalConfiguration.php` (v11 and earlier), see the last line of the Phase 0 survey.
2. Treat it as **not acceptable** if it is empty or generic, i.e. it does not name the customer or project. Examples: `Acme Base`, `acmebase`, `sitepackage`, `Site Package`, `New TYPO3 site`, `New TYPO3 Project`, `TYPO3`, `TYPO3 CMS`, `Introduction Package`, `My Site`, `Website`, `Test`, `Demo`, `Default`, `Base`, a template or package name, or a bare DDEV hostname. When in doubt, ask instead of passing it.
3. If it is not acceptable: tell the user what is there now and suggest 2–3 concrete, project-related names. Derive them from the domain/repo name (`git remote -v`, directory name), the site config (`config/sites/*/config.yaml` → `websiteTitle`, `base`) and the root page title. Example for `example.com`: `Bäckerei Müller`, `Bäckerei Müller – Website`. Then **ask** which one to use, or for a different name. Do not pick one yourself.
4. Set the confirmed value locally (with helhum/typo3-console: `ddev exec vendor/bin/typo3 configuration:set SYS/sitename '<Name>'`; otherwise edit the `'sitename'` line directly) and check with `git diff config/system/settings.php` that **only** that line changed.
5. A git-tracked `settings.php` ships with the deploy and overwrites the server copy, so the local value is the one that reaches production. Commit the change separately, e.g. `[TASK] Set project-specific site name`. If `settings.php` is not deployed from the repo (gitignored / shared), name the server file in the Final Report as a manual step instead.

If the value is already project-specific, say so in one line (current value) and move on. **No push** (see "Commit order") until the site name is either confirmed as fine or changed to a value the user chose.

## Phase 1: Local Composer Setup

1. Add the repository to `composer.json`. If `repositories` is an **object** (keyed by name), convert it to an **array** first. **Append**/prepend the entry, never replace existing ones (e.g. a `path` repo for `./packages/*`, an `elts` repo):

```json
"repositories": [
    {
        "type": "composer",
        "url": "https://composer.mont3.de"
    },
    {
        "name": "local",
        "type": "path",
        "url": "./packages/*"
    }
]
```

2. Make sure `auth.json` is gitignored **and not already tracked**:

```bash
grep -q '^auth.json$' .gitignore || echo 'auth.json' >> .gitignore
git ls-files auth.json
```

If `git ls-files` prints `auth.json`, it is **already committed** — a real credential leak (has happened on a live project). Stop and tell the user; fix with `git rm --cached auth.json` in a separate, explicitly named commit. Credentials already in history stay there — flag it, don't rewrite history without the user's go-ahead.

3. Get the credentials into the **project** `auth.json`. `composer require` in a non-interactive agent shell cannot answer the HTTP-Basic prompt, so let the user run this themselves (the `!` prefix runs it in the session):

```
! ddev composer config http-basic.composer.mont3.de <USERNAME> <PASSWORD>
```

Without `--global`, `composer config http-basic.*` writes to `./auth.json` and merges into an existing file (other hosts such as `elts.typo3.com` stay intact). Verify without printing secrets:

```bash
python3 -c "import json;print(list(json.load(open('auth.json'))['http-basic']))"
```

`curl -s -o /dev/null -w '%{http_code}' https://composer.mont3.de/packages.json` returning `401` without credentials is normal.

4. Install: `ddev composer require crontis/mont3` (resolves to `^0.4.0` at the time of writing). Then re-run the version checks from the Overview.

## Phase 2: TYPO3 Extension Configuration

### 2.1 Understand the Production gate before testing anything

v0.4.0 never reports from a non-Production context. A DDEV/local install runs in `Development`, so:

- `ddev exec vendor/bin/typo3 mont3:send-reports` printing `Skipped: … (current: Development)` with exit code 0 is the **expected, successful** result locally. It proves the extension is installed and the command is wired — nothing more.
- **Do not** force a local test with `TYPO3_CONTEXT=Production`. A local install is a clone of production; reporting from it either creates a duplicate instance in MONT3 or — if it shares production's pinned identifier — merges two machines into one record. The extension's own README warns against exactly this.
- Consequently there is **no reason to configure `api_domain`/`api_key` locally at all**. Don't build env-var plumbing for DDEV (it was tried on a live project and removed again as dead config). The real connection test happens on the production server (2.5).

The Production gate is also what you check first when a user reports "the Scheduler task runs but nothing arrives in MONT3": `vendor/bin/typo3 --version` on that server prints the active Application Context.

### 2.2 Obtain the values (user action)

From the MONT3 dashboard the user gets the **API Domain** (dashboard hostname without protocol, e.g. `customer.mont3.de`) and the **API Key**. Generate the instance identifier yourself:

```bash
uuidgen | tr 'A-Z' 'a-z'
```

**Give the user the block before the push — as the last message of a turn (user preference, mandatory).** As soon as the UUID exists and the storage location (2.3) is clear, **end the turn** with a final message that contains the ready-to-paste `additional.php` block (literal server path, placeholders for `api_domain`/`api_key`, the real UUID). Do **not** push in the same turn. Text written between tool calls (before a `git push`, `gh run watch` etc.) is not reliably shown to the user — on several live runs the block was "output" that way and the user never saw it. Only the closing message of a turn is guaranteed to be visible. So: commit, then stop with the block plus a one-line question („Block eingefügt bzw. notiert? Dann pushe ich."), and push/deploy only in the next turn after the user answers. The user pastes it on the server while the deploy runs. Showing it here does **not** replace showing it again in the Final Report: repeat the full block verbatim there (see there).

### 2.3 Decide where the three values live

Pin **all three** (`api_domain`, `api_key`, `instance_identifier`) in the production environment's hand-maintained config file — normally `config/system/additional.php` (v12+) / `typo3conf/AdditionalConfiguration.php` (v10/v11). Decide by what Phase 0 showed, not by where other extensions keep their secrets (another extension's key in a tracked `settings.php` is not precedent, it may itself be a leak):

| Situation (from Phase 0) | Where the values go |
|---|---|
| `additional.php` is **gitignored** and lives only on the server | put the block in the server's `additional.php` |
| `additional.php` is **git-tracked**, but Deployer lists it in `shared_files` **and** excludes it from rsync (a common agency setup) | the server copy is independent of the repo — put the block **only in the server's copy**, by hand. Never write the real key into the tracked repo file |
| `additional.php` is git-tracked **and** deployed from the repo | don't commit the key; read it from an environment variable set on the server (`getenv('MONT3_API_KEY')`) or ask the user |
| no deployment tooling, backend-only project | Admin Tools → Settings → Extension Configuration → mont3 is fine; still check 2.6 afterwards |

The block — assign individual keys (or `array_replace` onto the existing array), **never** replace the whole `EXTENSIONS['mont3']` array:

```php
// MONT3 monitoring (crontis/mont3) — only reports in Production context
$GLOBALS['TYPO3_CONF_VARS']['EXTENSIONS']['mont3']['api_domain'] = 'customer.mont3.de';
$GLOBALS['TYPO3_CONF_VARS']['EXTENSIONS']['mont3']['api_key'] = '...';
$GLOBALS['TYPO3_CONF_VARS']['EXTENSIONS']['mont3']['instance_identifier'] = 'a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11';
```

Wrong (replaces everything else in the array, including an identifier TYPO3 may have persisted):

```php
$GLOBALS['TYPO3_CONF_VARS']['EXTENSIONS']['mont3'] = ['api_domain' => ..., 'api_key' => ...];
```

**Why pinning the identifier is mandatory in deployed projects.** If `instance_identifier` is empty, the first run generates a UUID and calls `ExtensionConfiguration::set()`, which writes the **whole merged** mont3 array into `config/system/settings.php`. Two failures follow:

1. **New instance per deploy.** When `settings.php` is git-tracked and shipped with every release (normal for TYPO3 v12+ projects deployed via rsync/Deployer), each deploy overwrites the server's `settings.php` with the repo version — the auto-written identifier is gone, the next Scheduler run generates a new UUID, and MONT3 gets a fresh orphaned instance after every release.
2. **Credential leak.** The `set()` writes `api_domain`/`api_key` in plaintext into `settings.php` too, regardless of which file you declared them in.

With the identifier pinned, `set()` is never called — neither problem can occur. That is the whole point of 2.3.

### 2.4 Install the block on the server (outward-facing — confirm first)

Editing the production `additional.php` changes a live system; get the user's explicit OK, or hand them the block plus the literal path to paste. With Deployer, the shared copy is at `<deploy_path>/shared/config/system/additional.php` (`deploy_path` from `.hosts.yml`/`deploy.php`). The extension code must be deployed (Phase 3 done, pushed) before 2.5 can run.

### 2.5 Connection test on the server

```bash
cd <deploy_path>/current && vendor/bin/typo3 --version          # must say Application Context: Production
vendor/bin/typo3 mont3:send-reports -vvv
```

Success = no `Skipped:` line, no exception, and the instance shows up in the MONT3 dashboard under the pinned UUID. Failure modes:

- **`Invalid signature for mont3 agent`** — almost always an empty/wrong `api_domain` or `api_key` (the agent phar download from `https://<api_domain>/api/download/` fails and is reported as a signature problem). Re-check key names and that the block is actually loaded before suspecting network/TLS. Also check write access to `vendor/crontis/mont3/Resources/Private/Libs/`.
- **`Skipped: … (current: Development)`** on the server — the server isn't running in Production context (`TYPO3_CONTEXT` set in `.htaccess`/vhost/env for web but not CLI, or vice versa).

### 2.6 Leak check (only if the identifier was not pinned, or the backend form was used)

```bash
git diff config/system/settings.php        # TYPO3 v12+
git diff typo3conf/LocalConfiguration.php   # v11 and earlier
```

If a tracked file now contains `api_domain`/`api_key` under `'mont3'`, remove those two sub-keys surgically (keep `instance_identifier` unless you move it to `additional.php` — then remove it too). Don't revert the whole file. Run the command a second time and confirm the file stays unchanged and the identifier doesn't change.

### 2.7 Scheduler task (backend only — no CLI for this)

TYPO3 Console has no "create scheduler task" command, so this is a user step: **System → Scheduler → + (Create task)**:

- Class / task type: **Execute console commands**
- Schedulable command: **`mont3:send-reports`** (no arguments/options)
- Type: recurring, frequency e.g. `900` seconds (every 15 minutes)
- Only meaningful on Production. A task on a local/staging system just logs `Skipped`; create it there only if the database is synced to production anyway.

Also make sure the Scheduler itself is triggered by a system cron on the server (`vendor/bin/typo3 scheduler:run` every minute or every few minutes) — without it, the task never runs.

### Upgrading an existing installation from < 0.4.0

- Existing identifiers (server-issued, always UUIDs) keep working. Copy the current production value out of Extension Configuration / the server's `settings.php` into the server's `additional.php` as `instance_identifier`, otherwise the next release that rewrites `settings.php` creates a new instance.
- `instance_identifier_development` is obsolete; leftovers in `settings.php` are harmless and can be removed.
- Scheduler tasks calling `mont3:send-reports-scheduler` or passing `--force` fail on 0.4 — switch them to plain `mont3:send-reports`.
- Development/staging systems that used to report now silently skip. That is intended, not a regression; `Production/Staging` still reports and therefore needs its own identifier.

## Phase 3: CI/CD Wiring (only if the project has a deploy pipeline)

Skip if `composer install` only ever runs locally. Otherwise the CI job needs the same `auth.json`.

1. Confirm the target repo with the user (`git remote -v` — it may differ from the directory name), then store the **entire `auth.json`** as one secret (simpler to keep in sync when more private repos get added):

```bash
gh secret set COMPOSER_AUTH_JSON --repo <owner>/<repo> < auth.json
```

2. In **every** job that runs `composer install`, write it right before the install step:

```yaml
- name: auth.json aus Secret schreiben
  run: echo '${{ secrets.COMPOSER_AUTH_JSON }}' > auth.json
```

   Push the workflow change **only after** the secret exists — otherwise the next deploy fails with a Composer 401.

3. Deployer with rsync: `grep -n "'auth.json'" deploy.php` must hit the `$exclude` list. Never add it to `shared_files`.

4. Shared `additional.php` (Deployer `shared_files`): the server keeps its own copy; neither a local edit nor a repo change reaches it. Phase 2.4 is a manual step per environment — name the literal path in the Final Report.

## Phase 4: Renovate / Mend hostRules (only if the project uses Renovate)

If no Renovate config exists, skip and say so in the Final Report. If one exists, this phase is **not optional**: adding the mont3 repository breaks Renovate for the whole project, not just for `crontis/mont3`.

### Why, and why the symptom is misleading

The Mend-hosted Renovate app cannot read the local `auth.json`. With `composer.mont3.de` in `repositories`, every `composer update` Renovate runs — including unrelated ones — gets a 401 and exits 100, so `composer.lock` can't be regenerated. The Dependency Dashboard then shows only:

```
⚠️ Detected empty commit - aborting git push
```

Chain behind it (confirmed on a live TYPO3 v14 project where Core patch updates silently stopped for weeks):

```
hostRules: no authentication for composer.mont3.de
  → GET https://composer.mont3.de/packages.json = 401
  → composer update … exit 100
  → Failed to generate composer.lock
  → 1 file(s) to commit (unchanged composer.json)
  → Detected empty commit - aborting git push
```

`"rangeStrategy": "update-lockfile"` (used by TYPO3 projects for the Core group) makes `composer.lock` the only file that changes, so when it fails nothing is left to commit and Renovate's "raise PR with lock file errors" fallback never fires. It looks intermittent (only surfaces when a branch is (re)built) and is not mont3-specific — any failing `composer update` produces the same message. Non-mont3 causes (missing PHP platform version, transitive core packages, submodules) and the Mend log diagnosis are covered by `typo3-renovate-troubleshooting`.

A second chain looks almost identical but has the rule in place and the secrets correct (confirmed on two live projects, October 2026):

```
hostRules: authentication already set for composer.mont3.de
  → composer update … The 'https://composer.mont3.de/packages.json' URL required authentication (HTTP 401)
  → Failed to generate composer.lock
  → Detected empty commit - aborting git push
```

Here the rule lacks `"hostType": "packagist"` (step 1). Re-entering the Mend secrets does not change anything.

### Steps

1. Add top-level `hostRules` to `renovate.json` (append to an existing array, e.g. next to an `elts.typo3.com` entry; never a second `hostRules` key; never plaintext):

```json
"hostRules": [
  {
    "matchHost": "composer.mont3.de",
    "hostType": "packagist",
    "username": "{{ secrets.MONT3_USERNAME }}",
    "password": "{{ secrets.MONT3_PASSWORD }}"
  }
],
```

   `"hostType": "packagist"` is mandatory: Renovate passes only rules with exactly this host type to Composer (`getAuthJson()` → `findAll({ hostType: "packagist" })`). Without it the credentials work for Renovate's version lookups, but `composer update` still gets HTTP 401. If an existing entry (also for `elts.typo3.com`) lacks the line, add it.

2. Give the user this instruction (you cannot create Mend secrets):

---

**Mend Developer Portal — Secrets anlegen**

1. [developer.mend.io](https://developer.mend.io) öffnen und anmelden
2. Dieses Repository auswählen → **Credentials** → **+ ADD SECRET**
3. Secret 1: **Name** `MONT3_USERNAME`, **Value** der Username aus der lokalen `auth.json`
4. Secret 2: **Name** `MONT3_PASSWORD`, **Value** das Passwort/Token aus der lokalen `auth.json`
5. Die Checkbox **Env var** dabei **nicht** aktivieren

---

3. **Wait for confirmation** before pushing: „Hast du die Secrets `MONT3_USERNAME` und `MONT3_PASSWORD` im Mend Developer Portal eingetragen? Dann kann ich committen und pushen." Pushing `{{ secrets.… }}` references before they exist just swaps one Renovate error for another.

### Do not "fix" this with a disabled packageRule

`{ "matchPackageNames": ["crontis/mont3"], "enabled": false }` does **nothing** for this problem (confirmed live: 45 requests to `composer.mont3.de`, all 401, in a run with that rule active). It only stops update lookups for that package; Composer still queries the host on every update.

### Verifying

The Composer error is logged at DEBUG level only: the Mend job view with its default log level looks error-free. Switch **Log Level → Debug** in the job view, or download the log, then:

```bash
grep -c '"msg":"hostRules: no authentication for composer.mont3.de"' renovate.log   # must be 0
grep -c 'required authentication (HTTP 401)' renovate.log                         # must be 0
grep -c 'Failed to generate composer.lock' renovate.log                             # must be 0
```

The quickest end-to-end check: after the merge, Renovate opens the pending PRs with a real `composer.lock` change within minutes.

`hostRules: no authentication for repo.packagist.org` is normal (public host).

## Commit order

Nothing that references a secret may be pushed before the secret exists, and on `main`-is-production projects a push deploys immediately. Order:

0. Site name check resolved (Phase 0.1): value confirmed as project-specific, or the user's chosen value committed
1. `COMPOSER_AUTH_JSON` set on GitHub (Phase 3.1) and Mend secrets confirmed (Phase 4.2)
2. One commit with `composer.json`, `composer.lock`, `.gitignore`, the workflow and `renovate.json` — e.g. `[FEATURE] Add MONT3 monitoring`; never `auth.json`
3. **End the turn** with the `additional.php` block and the server path as the final message (see 2.2) — never as text between tool calls. Push → deploy → watch the run only in the **next** turn, after the user replied
4. User pastes the block on the server (2.4) → server test (2.5) → Scheduler task (2.7)

Deploying the extension before step 4 is harmless: without configuration nothing sends, and the Scheduler task doesn't exist yet.

## Guardrails

- Never print the password/API key in commit messages, PR descriptions or code comments.
- `auth.json` is never committed; check `.gitignore` **and** `git ls-files auth.json`.
- Never assume command names, flags, config keys or the reporting gate from this file for a version other than 0.4.x — re-verify against `vendor/crontis/mont3`.
- Never test by forcing `TYPO3_CONTEXT=Production` on a local clone.
- Never write the real API key into a git-tracked file — including a tracked `additional.php`.
- Always pin `instance_identifier` in a deployed project; an unpinned one is re-generated after every release that ships `settings.php`.
- Never replace the whole `EXTENSIONS['mont3']` array — set individual keys or `array_replace`.
- Production edits over SSH and `gh secret set` change shared/live state — confirm with the user first.
- The CI secret is written fresh per job; don't persist `auth.json` via cache or artifacts.
- Never push in the same turn in which the `additional.php` block was first shown, and never show it only as text between tool calls — it must be the closing message of a turn (2.2).
- Never push while `SYS/sitename` is empty or generic (template/package name such as `Acme Base` or `sitepackage`). Suggest project-related names and let the user choose; don't decide silently.
- Renovate `hostRules` are required whenever the mont3 repo is in `composer.json` and the project uses Renovate; a disabled `packageRule` is never a substitute.
- Every such `hostRules` entry needs `"hostType": "packagist"`, otherwise Composer never receives the credentials.

## Final Report to the User

Close with two sections, in the user's language, assuming the reader has never seen MONT3:

**1. "Was bereits erledigt ist"** — one factual line per completed action, always including the site name check result (old → new value, or „bereits projektbezogen: …“).

**2. "Was du noch selbst tun musst"** — every item with **where** (literal backend path or file path incl. server path), **what** (literal values, command names, dropdown choices), and **why** it can't be automated (one clause). Typical items: GitHub/Mend secrets, the server `additional.php` block, the server connection test, the Scheduler task, the system cron for `scheduler:run`. The `additional.php` block goes into this section **in full** as a ready-to-paste code block, with the literal server path, the real UUID and placeholders for `api_domain`/`api_key`, even if it was already shown before the push. Never write "Block von oben" or any other back-reference: the user looks for it here and won't find it otherwise (happened on a live project). The same applies to any other code or command the user has to paste. If Phase 3 or 4 was skipped, say it was checked and why. If nothing remains: „Nichts weiter zu tun — alles läuft automatisch."

Mention explicitly that `Skipped: … (current: Development)` locally is correct behavior, so a colleague doesn't "fix" it, and that a new MONT3 instance appearing after a deploy means the identifier is not pinned.

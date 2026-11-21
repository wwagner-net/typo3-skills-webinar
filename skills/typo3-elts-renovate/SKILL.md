---
name: typo3-elts-renovate
description: "Configure Renovate (Mend GitHub App) to detect TYPO3 ELTS updates from elts.typo3.com. Adds hostRules with Mend secret references to renovate.json and ensures the ELTS Composer repository is registered in composer.json. Use when Renovate is not creating PRs for TYPO3 Core updates after switching to paid ELTS, when Renovate reports \"Detected empty commit - aborting git push\" in a project with an ELTS repository, when setting up a new TYPO3 project with ELTS + Renovate from scratch, when Renovate finds ELTS versions but composer update still gets HTTP 401 (hostRules without \"hostType\": \"packagist\"), or when several private Composer repositories need their hostRules to coexist in one renovate.json. For empty commits caused by anything other than ELTS authentication (PHP version, transitive core packages, submodules) and for org-wide fixes use typo3-renovate-troubleshooting."
license: CC-BY-4.0
---

# TYPO3 ELTS + Renovate Setup

## Overview

TYPO3 12+ receives security updates after EOL only via the paid ELTS service at `https://elts.typo3.com`. This private Composer repository requires authentication. The Mend-hosted Renovate GitHub App runs in the cloud and cannot read a local `auth.json` — without explicit configuration it sees no new ELTS versions and creates no PRs.

Worse, the failure is not limited to ELTS packages and does not look like an authentication problem. Composer loads **every** repository listed in `composer.json` on **every** `composer update` Renovate performs, so one unauthenticated private host makes the lock file unbuildable for all updates. With `"rangeStrategy": "update-lockfile"` (standard for the TYPO3 Core group) `composer.lock` is then the only file that would have changed, so nothing is left to commit and the user sees only this in the Dependency Dashboard:

```
Repository problems
⚠️ Detected empty commit - aborting git push
```

The real cause lives in the Renovate log, in the `stderr` of the `composer update` call (`… URL required authentication (HTTP 401)`) followed by `Failed to generate composer.lock`. Both lines are logged at **DEBUG** level: the Mend portal's default log view hides them and the log looks error-free. Switch **Log Level → Debug** in the job view, or download the log. A preceding `hostRules: no authentication for <host>` means the rule is missing entirely; `hostRules: authentication already set for <host>` with Composer still getting 401 means the rule lacks `"hostType": "packagist"` (Phase 3).

This skill:
1. Verifies `composer.json` has the ELTS repository registered
2. Adds `hostRules` to `renovate.json` using Mend secret references
3. Tells you exactly which secrets to create in the Mend Developer Portal

## Workflow

### Phase 1: Read the current state

1. Read `composer.json` — check whether a repository entry for `elts.typo3.com` exists.
2. Read `renovate.json` — check whether a `hostRules` block for `elts.typo3.com` exists.
3. Check `auth.json` (if present) to find the actual username used for ELTS authentication.
4. **List every repository, not just the ELTS one, and check each against `hostRules`.** A second unauthenticated private host breaks lock file generation exactly the same way, so fixing only ELTS can leave Renovate just as broken:

```bash
jq -r '.repositories[]? | select(.type=="composer") | .url' composer.json
jq -r '.hostRules[]?.matchHost // "(keine hostRules)"' renovate.json
```

   Every `composer`-type URL in the first list needs a matching host in the second (public hosts like `repo.packagist.org` excepted). If an unmatched private host shows up, name it to the user rather than silently fixing only ELTS — and if it is `composer.mont3.de`, the `typo3-mont3-monitoring` skill covers that host's credentials and Mend secret names.

### Phase 2: Update composer.json if needed

If `composer.json` does not contain an entry for `https://elts.typo3.com`, add it to the `repositories` array:

```json
{
  "name": "elts",
  "type": "composer",
  "url": "https://elts.typo3.com"
}
```

### Phase 3: Update renovate.json

Add the following `hostRules` block to `renovate.json` (at the top level, before `enabledManagers`):

```json
"hostRules": [
  {
    "matchHost": "elts.typo3.com",
    "hostType": "packagist",
    "username": "{{ secrets.ELTS_USERNAME }}",
    "password": "{{ secrets.ELTS_PASSWORD }}"
  }
],
```

**`"hostType": "packagist"` is mandatory.** Renovate's Composer manager builds `COMPOSER_AUTH` only from rules with exactly this host type (`getAuthJson()` → `findAll({ hostType: "packagist" })`, and `findAll` compares `rule.hostType === hostType`, so a rule without a host type never matches). Without it the credentials cover Renovate's own version lookups only: the log shows ELTS-only versions being found (e.g. `12.4.51`) and `authentication already set for elts.typo3.com`, yet `composer update` gets HTTP 401 and the run ends in an empty commit. Verified on a live project (Renovate 44.x, October 2026): adding the line made Renovate open the pending Core PR with a real `composer.lock` update within a minute of the merge. Re-entering the Mend secrets does not help in this situation; they were never the problem.

If a `hostRules` array already exists, add the entry for `elts.typo3.com` to it — do not create a second `hostRules` key (a duplicate JSON key is invalid config and the last one silently wins). Multiple private hosts coexist as sibling objects in the **one** array, each with its own secret names — a project running ELTS *and* MONT3 ends up like this:

```json
"hostRules": [
  {
    "matchHost": "elts.typo3.com",
    "hostType": "packagist",
    "username": "{{ secrets.ELTS_USERNAME }}",
    "password": "{{ secrets.ELTS_PASSWORD }}"
  },
  {
    "matchHost": "composer.mont3.de",
    "hostType": "packagist",
    "username": "{{ secrets.MONT3_USERNAME }}",
    "password": "{{ secrets.MONT3_PASSWORD }}"
  }
]
```

Each host needs its own pair of secrets in the Mend portal — one pair does not cover both. See the `typo3-mont3-monitoring` skill (Phase 4) for the mont3 half; the portal steps in Phase 4 below are identical apart from the secret names.

### Phase 4: Inform the user about Mend secrets

After making the file changes, output this message to the user:

---

**Mend Developer Portal — Secrets anlegen**

Damit Renovate sich bei `elts.typo3.com` authentifizieren kann, müssen zwei Secrets im Mend Developer Portal hinterlegt werden:

1. [developer.mend.io](https://developer.mend.io) öffnen und anmelden
2. Dieses Repository auswählen → **Credentials** → **+ ADD SECRET**
3. Secret 1 anlegen:
   - **Name:** `ELTS_USERNAME`
   - **Value:** den ELTS-Benutzernamen — steht in der lokalen `auth.json`
4. Secret 2 anlegen:
   - **Name:** `ELTS_PASSWORD`
   - **Value:** das ELTS-Token / Passwort — steht in der lokalen `auth.json`
5. Die Checkbox **Env var** dabei **nicht** aktivieren

Die `{{ secrets.ELTS_USERNAME }}` / `{{ secrets.ELTS_PASSWORD }}`-Referenzen in `renovate.json` werden von Renovate automatisch mit diesen Secrets aufgelöst.

---

### Phase 5: Warten auf Bestätigung

Nachdem die Mend-Secrets-Anleitung ausgegeben wurde, **pausieren** und den User fragen:

> „Hast du die Secrets `ELTS_USERNAME` und `ELTS_PASSWORD` im Mend Developer Portal eingetragen? Dann kann ich jetzt committen und pushen."

Erst wenn der User bestätigt, mit Phase 6 fortfahren.

### Phase 6: Commit und Push

Commit message: `[TASK] Renovate ELTS authentication via Mend secrets`

Staged files: nur `composer.json` (falls geändert) und `renovate.json`.

Danach pushen.

## Other causes of the same symptom

"Detected empty commit" is only the symptom of a failed `composer update`. Three causes have nothing to do with ELTS: no PHP platform version (Renovate then runs PHP 8.5), a transitive `typo3/cms-*` package outside the Core group, and a local package kept as a Git submodule. Diagnosis via the Mend log, the error-to-cause table and the fixes live in `typo3-renovate-troubleshooting`. If the Composer `stderr` shows no HTTP 401 from `elts.typo3.com`, hand over to that skill.

## Related skills

- `typo3-renovate-troubleshooting` — Mend log diagnosis, all causes of the empty commit, org-wide scans and bulk changes.
- `typo3-mont3-monitoring` — the MONT3 host rule and its secrets.
- `typo3-renovate-optimization` — baseline `renovate.json`.

## Guardrails

- **Keine Klartext-Credentials** in `renovate.json` eintragen — immer `{{ secrets.NAME }}` verwenden.
- **Nicht** die `auth.json` committen — falls sie noch nicht in `.gitignore` steht, den User darauf hinweisen. **Nicht selbst in `.gitignore` eintragen** — das ist eine Entscheidung des Users.
- Falls `renovate.json` noch nicht existiert, erst fragen ob Renovate überhaupt installiert ist, bevor die Datei angelegt wird.
- Nicht nur `elts.typo3.com` prüfen: **jedes** private Composer-Repository in der `composer.json` braucht einen eigenen `hostRules`-Eintrag im selben Array, sonst bleiben die Lockfile-Updates projektweit kaputt (Phase 1, Schritt 4). Für `composer.mont3.de` ist der Skill `typo3-mont3-monitoring` zuständig — dessen Phase 4 nicht duplizieren, sondern darauf verweisen.
- „Detected empty commit - aborting git push" ist bei `rangeStrategy: update-lockfile` das übliche Symptom eines fehlgeschlagenen `composer update` — nicht die Ursache. Vor jeder Änderung an `renovate.json` erst den `stderr` des `composer update` im Mend-Log lesen (Log Level **Debug**, in der Standardansicht unsichtbar), sonst behebt man womöglich den falschen Host oder übersieht eine andere Ursache (siehe `typo3-renovate-troubleshooting`).
- Jeder `hostRules`-Eintrag für ein privates Composer-Repository braucht `"hostType": "packagist"`, sonst bekommt Composer die Zugangsdaten nicht.
- Die `"Env var"`-Checkbox im Mend Portal **nicht** aktivieren — sie ist für einen anderen Anwendungsfall (self-hosted Renovate mit `COMPOSER_AUTH`).

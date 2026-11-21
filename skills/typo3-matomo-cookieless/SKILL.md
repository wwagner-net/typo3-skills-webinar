---
name: typo3-matomo-cookieless
description: "Set up a self-hosted Matomo instance for a TYPO3 v12-v14 site so it tracks without cookies and without a consent banner: choose subdomain or subdirectory installation, link Matomo into the docroot via a Deployer task, keep TYPO3 rewriting away from it, configure config.ini.php and cron archiving, set the privacy options (IP anonymisation, Force tracking without cookies, referrer anonymisation, raw data deletion, opt-out), embed the tracker as a sitepackage JS file via page.headerData (v12/v13) or f:page.headerData (v14) in the Production context only, extend csp.yaml, write the privacy policy section and verify that no _pk_id/_pk_ses cookies are set. Use when the user wants Matomo, Piwik, cookieless or consent-free analytics, disableCookies, a /statistik/ path or a statistics subdomain in a TYPO3 project. Do not use for Google Analytics, Matomo Tag Manager or Matomo Cloud, for general CSP work (use typo3-csp) or for general Deployer setup (use typo3-deployer-deployment)."
license: CC-BY-4.0
compatibility: TYPO3 v12.4, v13.4 and v14 (f:page.headerData from 14.0); Matomo 4 or newer (Force tracking without cookies), written against Matomo 5; Apache with mod_rewrite; Deployer with rsync for the subdirectory variant.
---

# TYPO3 Matomo Cookieless

Owns the whole path from an empty server folder to a TYPO3 site whose
visits are counted by a self-hosted Matomo without cookies. Matomo itself is
never part of the TYPO3 repository or Composer setup; the TYPO3 side only
links to it and embeds the tracker. The installed TYPO3 version and the
project's existing TypoScript/Fluid setup decide the embedding variant; the
Matomo UI of the installed version beats the labels written here.

## Workflow

1. **Clarify the installation variant first.** Ask the user before anything
   else:
   - **Subdomain** (e.g. `statistik.example.de`), possible only when the user
     has access to the domain management of the hosting account;
   - **Subdirectory** (e.g. `example.de/statistik/`), for instances where the
     domain management is not accessible: Matomo lives in a folder outside
     the TYPO3 releases and is linked into the docroot.
   Also ask for: Matomo folder on the server, public Matomo URL, TYPO3 major
   version, whether the site belongs to a public body (school, municipality,
   authority) and whether the project deploys with Deployer.
   **Complete when:** variant, folder, URL, TYPO3 version, operator type and
   deployment method are known.

2. **Prepare hosting for the chosen variant.**
   - Subdomain: the user creates the subdomain in the domain management and
     points it to the Matomo folder, **and creates an SSL certificate for
     it** (e.g. Let's Encrypt in the hosting panel). Without the certificate
     `force_ssl = 1` breaks the instance and the tracker is blocked on the
     https site as mixed content. Nothing changes in the TYPO3 repository
     except the CSP in step 6.
   - Subdirectory: follow
     [references/subdirectory-install.md](references/subdirectory-install.md):
     Deployer symlink task, rsync exclude, `.htaccess` stop rule,
     `robots.txt` disallow. Then deploy once so the link exists.
   **Complete when:** the Matomo URL answers over https (subdomain) or the
   symlink exists in the current release (subdirectory).

3. **Install and configure Matomo.** The user uploads Matomo, creates a
   separate database (never the TYPO3 one) and runs the web installer. Then
   in `config/config.ini.php`, section `[General]`:

   ```ini
   trusted_hosts[] = "www.example.de"
   force_ssl = 1
   ```

   For the subdomain variant the trusted host is the subdomain. Set up hourly
   archiving by cron and switch off browser archiving under Administration >
   System > General Settings > "Archive reports when viewed from the
   browser" = No:

   ```bash
   5 * * * * /usr/local/bin/php /path/to/matomo/console core:archive --url=https://www.example.de/statistik/
   ```

   The PHP binary path depends on the host (e.g. `/usr/local/bin/php` on
   Mittwald; check `which php` on the server or the hoster's docs).
   **Complete when:** the Matomo dashboard loads over https and the site ID
   of the website is known.

4. **Set the privacy options.** Under Administration > Privacy > Anonymize
   data:
   - "Anonymize Visitors' IP addresses": on, 2 bytes (default) or more;
   - "Also use the Anonymized IP addresses when enriching visits": Yes;
   - "Force tracking without cookies": on. Matomo rewrites `matomo.js` for
     it; the file must be writable by the web server, otherwise cookies are
     only ignored server-side but may still be set in the browser;
   - "Anonymize Referrer": at least "Remove query parameters from referrer
     URL";
   - "Regularly delete old raw data": on, e.g. after 180 days.
   Under Administration > Privacy > Users opt-out copy the opt-out code for
   step 7. Under Administration > Websites > Manage exclude query parameters
   such as `cHash`.
   **Complete when:** all five options are saved and no warning about a
   non-writable `matomo.js` is shown.

5. **Embed the tracker in TYPO3.** Copy
   [templates/matomo.js](templates/matomo.js) into the sitepackage
   (`Resources/Public/JavaScript/matomo.js`) and include it in the
   `Production` context only, following
   [references/tracking-integration.md](references/tracking-integration.md):
   `page.headerData` for v12/v13, `f:page.headerData` for v14. The file
   calls `disableCookies` and `disableBrowserFeatureDetection` in addition
   to the global setting, so the tracker stays cookieless even if
   `matomo.js` is replaced by an update. Matomo URL and site ID are passed
   as `data-` attributes, so the file stays generic.
   **Complete when:** the rendered HTML in Production contains the script
   tag and Development/Staging do not.

6. **Allow Matomo in the Content Security Policy.** Only needed for the
   subdomain variant or if the project enforces CSP: extend
   `config/sites/<site>/csp.yaml` with the Matomo origin for `script-src`,
   `connect-src` and `img-src` (snippet in
   [references/tracking-integration.md](references/tracking-integration.md)).
   For a subdirectory installation `'self'` already covers it. Hand
   anything beyond this to `typo3-csp`.
   **Complete when:** the browser console shows no CSP violation for the
   Matomo origin.

7. **Write the privacy policy section.** Use
   [references/privacy-policy.md](references/privacy-policy.md). Choose the
   legal basis by operator type: Art. 6(1)(f) GDPR for companies,
   associations and freelancers; Art. 6(1)(e) GDPR with the state data
   protection act for public bodies, because Art. 6(1) sentence 2 excludes
   legitimate interest for authorities performing their tasks. The retention
   period must match step 4. Recommend that the data protection officer
   confirms the text; this is not legal advice.
   **Complete when:** the text with opt-out code is ready for the editor.

8. **Verify in the browser.** In a private window on the live site:
   - DevTools > Application > Cookies: no `_pk_id`, no `_pk_ses`;
   - DevTools > Network: requests to `matomo.php` are answered;
   - Matomo > Visitors > Visits Log shows the visit with masked IP;
   - after opting out on the privacy page no further `matomo.php` request;
   - Administration > Diagnostic > System Check without errors.
   **Complete when:** all five checks pass.

9. **Hand over operations.** Tell the user: Matomo is not updated by
   Composer or Renovate, so enable update e-mails (Administration > System >
   General Settings) and use the built-in updater; include the Matomo
   database in backups; after each Matomo update check that "Force tracking
   without cookies" is still active.
   **Complete when:** the user has the list.

## Safety

- Matomo installation, database creation, subdomain, SSL certificate and
  cron are done by the user in the hosting panel; never claim they exist.
- Never deploy, push or change production files without explicit approval;
  the Deployer task runs only with the next deploy the user triggers.
- Never commit `config/config.ini.php` or Matomo credentials to the TYPO3
  repository.
- Do not present the legal basis or the consent-free status as certain; the
  TDDDG § 25 question is not finally settled.
- This skill gives technical guidance, not legal advice; the operator and
  their data protection officer remain responsible for the final text.

## References

- [references/subdirectory-install.md](references/subdirectory-install.md)
  — Deployer task, rsync exclude, `.htaccess`, `robots.txt` for the
  subdirectory variant.
- [references/tracking-integration.md](references/tracking-integration.md)
  — TypoScript (v12/v13), Fluid (v14), Production-only condition, CSP.
- [references/privacy-policy.md](references/privacy-policy.md) — legal
  basis and copy-paste privacy policy text (German).
- [templates/matomo.js](templates/matomo.js) — generic cookieless tracker
  loader.
- [references/sources.md](references/sources.md) — evidence log.

## Related skills

- `typo3-csp` — enabling or hardening CSP beyond the Matomo origin.
- `typo3-deployer-deployment` — setting up Deployer itself.
- `typo3-typoscript-conditions` — more complex context conditions.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

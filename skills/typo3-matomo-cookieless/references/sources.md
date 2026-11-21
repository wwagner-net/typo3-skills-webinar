# Sources

Verified: 2026-10-21 against Matomo 5.x documentation and source (5.x-dev), TYPO3 13.4 (a DDEV project of a public-sector site on Mittwald shared hosting) and TYPO3 docs for v14
Practical test: partly passed: subdirectory Deployer task, rsync exclude, `.htaccess` rule and `robots.txt` implemented in that project (PHP lint ok; not yet deployed). Tracker embedding and CSP: documentation-based only.

| Claim / section | Source |
|---|---|
| Subdomain only when domain management is accessible, otherwise subdirectory; ask first | author's project experience (2026-10) |
| Subdomain needs its own SSL certificate | author's project experience (2026-10); `force_ssl` behaviour in https://raw.githubusercontent.com/matomo-org/matomo/5.x-dev/config/global.ini.php |
| Deployer symlink task, rsync exclude, `.htaccess` stop rule, `robots.txt` disallow | implemented in the test project (`deploy.php`, `public/.htaccess`, `config/sites/<site>/config.yaml`); Deployer docs https://deployer.org/docs/7.x/api (`task`, `invoke`, `test`, `run`) |
| Stop rule wording v12 vs. v14 | https://raw.githubusercontent.com/TYPO3/typo3/12.4/typo3/sysext/install/Resources/Private/FolderStructureTemplateFiles/root-htaccess and …/main/… (line "Stop rewrite processing") |
| `trusted_hosts`, `force_ssl` in `[General]`; force_ssl breaks Matomo without working SSL | https://raw.githubusercontent.com/matomo-org/matomo/5.x-dev/config/global.ini.php |
| Cron `core:archive --url=…` hourly, "Archive reports when viewed from the browser" = No under Administration > System > General Settings | https://matomo.org/faq/on-premise/how-to-set-up-auto-archiving-of-your-reports/ |
| "Force tracking without cookies" under Administration > Privacy > Anonymize data, Matomo 4+, rewrites matomo.js, consent methods do not re-enable cookies | https://matomo.org/faq/how-do-i-enforce-tracking-without-cookies/ |
| matomo.js must be writable, otherwise cookies only ignored server-side | plugins/PrivacyManager/lang/en.json key ForceCookielessTrackingDescriptionNotWritable (5.x-dev) |
| Labels "Anonymize Visitors' IP addresses", 2 bytes default, "Also use the Anonymized IP addresses when enriching visits", "Anonymize Referrer" options, "Regularly delete old raw data", "Users opt-out" | https://matomo.org/faq/general/configure-privacy-settings-in-matomo/ and plugins/PrivacyManager/lang/en.json (5.x-dev) |
| IP anonymisation at least 2 bytes, referrer anonymisation, disable browser feature detection, opt-out and mention in privacy policy for consent-free use | https://matomo.org/faq/new-to-piwik/how-do-i-use-matomo-analytics-without-consent-or-cookie-banner/ |
| `disableCookies()`, `disableBrowserFeatureDetection()`, `enableLinkTracking()`; call disableCookies before trackPageView | https://developer.matomo.org/api-reference/tracking-javascript and https://matomo.org/faq/general/faq_157/ |
| Standard `_paq` snippet with setTrackerUrl/setSiteId | https://developer.matomo.org/guides/tracking-javascript-guide |
| Cookie names `_pk_id`, `_pk_ses`, `mtm_consent_removed` | https://matomo.org/faq/general/faq_146/ |
| Re-check matomo.js after Matomo updates | https://forum.matomo.org/t/force-tracking-without-cookies-and-upgrading-matomo/40539 (hint only) |
| `[applicationContext == "Production"]`; `matches "/^Production/"` also matches Production/Staging | https://docs.typo3.org/m/typo3/reference-typoscript/main/en-us/Conditions/Index.html |
| `page.headerData` TEXT with `{path:EXT:…}` + `insertData = 1` | sitepackage TypoScript of the test project (TYPO3 13.4); `vendor/typo3/cms-frontend/Classes/ContentObject/ContentObjectRenderer.php` getText `path` |
| `f:page.headerData` from 14.0, outputs content as is | https://docs.typo3.org/other/typo3/view-helper-reference/main/en-us/_sources/Global/Page/HeaderData.rst.txt |
| PAGEVIEW `variables`; `{settings}` = TypoScript constants, site settings via `{site.settings}` | https://docs.typo3.org/m/typo3/reference-typoscript/main/en-us/ContentObjects/Pageview/Index.html |
| `f:uri.resource(path: 'EXT:…')` | https://docs.typo3.org/other/typo3/view-helper-reference/main/en-us/Global/Uri/Resource.html |
| csp.yaml `mutations` with `mode: extend` for script-src/connect-src/img-src | `typo3-csp` skill, references/yaml-syntax-and-sources.md (re-checked against TYPO3 13.4 core classes `Security/ContentSecurityPolicy/MutationMode.php`) |
| Art. 6(1) sentence 2 GDPR excludes (f) for public authorities; (e) with state law | GDPR text, Art. 6(1) subparagraph 2 |
| PHP binary `/usr/local/bin/php` on Mittwald (hosting example) | `bin/php` setting in the test project's `deploy.php` on Mittwald shared hosting |
| `page.headerData` remains a PAGE property in v14 | https://docs.typo3.org/m/typo3/reference-typoscript/main/en-us/TopLevelObjects/Page/Index.html |
| Opt-out code in an HTML content element (`html` CType) | TYPO3 core CType `html` (fluid_styled_content) |

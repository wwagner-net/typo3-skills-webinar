# TYPO3 Matomo Cookieless

## What this skill solves

Self-hosted Matomo for a TYPO3 site that counts visits without cookies and
without a consent banner: installation as subdomain or subdirectory,
Deployer symlink, Matomo configuration and privacy options, a generic
tracker file embedded only in Production, CSP, privacy policy text and
browser checks.

## Use when

- A TYPO3 v12-v14 site should get Matomo analytics without cookies.
- Matomo has to be reachable under a path such as `/statistik/` because
  the domain management is not accessible.
- A statistics subdomain is available and the tracker has to be allowed
  in the CSP.
- The privacy policy needs a Matomo section (company or public body).

## Expected outputs

- Decision subdomain vs. subdirectory, recorded at the start.
- For the subdirectory: `deploy.php` task, rsync exclude, `.htaccess` stop
  rule, `robots.txt` line.
- `Resources/Public/JavaScript/matomo.js` plus TypoScript or Fluid
  inclusion limited to the Production context.
- Optional `csp.yaml` mutations.
- Checklist for Matomo settings, cron, privacy policy text and browser
  verification.

## Context requirements

- TYPO3 v12.4, v13.4 or v14 project with a sitepackage.
- Matomo 4 or newer (written against Matomo 5), uploaded by the user.
- For the subdirectory variant: Deployer with rsync and Apache with
  mod_rewrite.

## Installation

Copy the whole folder into `~/.claude/skills/typo3-matomo-cookieless/`
(personal) or `.claude/skills/typo3-matomo-cookieless/` in a project.

## Example prompts

- "Ich will Matomo cookieless auf der Website einbinden."
- "Matomo soll unter example.de/statistik/ laufen, an die Domainverwaltung komme ich nicht ran."
- "Ich habe statistik.example.de angelegt, bau den Tracking-Code in TYPO3 14 ein."
- "Gib mir einen Text für die Datenschutzerklärung zu Matomo ohne Cookies."

## Disclaimer

Technical guidance only, not legal advice; have the privacy policy text
confirmed by a data protection officer or lawyer.

## Validation

- `templates/matomo.js` is plain ES5 and needs no build step.
- In the browser: no `_pk_id`/`_pk_ses` cookies, `matomo.php` requests
  answered, visit visible in Matomo's Visits Log.
- `references/sources.md` records the evidence and the practical test.

## Related skills

- `typo3-csp` — CSP beyond the Matomo origin.
- `typo3-deployer-deployment` — Deployer setup.
- `typo3-typoscript-conditions` — context conditions.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

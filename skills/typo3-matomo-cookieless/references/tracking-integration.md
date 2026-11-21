# Tracking integration in TYPO3

The tracker is a static file in the sitepackage
(`Resources/Public/JavaScript/matomo.js`, from `templates/matomo.js`),
loaded by a single `<script>` tag. An external file instead of an inline
snippet keeps the tag CSP-compatible (`'self'`) without nonces or hashes.

Replace `sitepackage` with the real extension key, `/statistik/` with the
Matomo URL (subdomain: `https://statistik.example.de/`, trailing slash
required) and `1` with the site ID.

## Production only

Track only in the exact `Production` context. Do not use
`matches "/^Production/"`: that also matches `Production/Staging` and would
count test visits.

## TYPO3 v12 and v13: TypoScript `page.headerData`

```typoscript
[applicationContext == "Production"]
page.headerData.900 = TEXT
page.headerData.900 {
  value = <script src="{path:EXT:sitepackage/Resources/Public/JavaScript/matomo.js}" data-matomo-url="/statistik/" data-matomo-site-id="1" defer></script>
  insertData = 1
}
[END]
```

- `{path:EXT:…}` with `insertData = 1` resolves the public URL of the file
  (including `/_assets/…` in Composer mode); never hard-code the hash path.
- Pick a free `headerData` key; check existing keys with
  `grep -rn "headerData" <sitepackage>/Configuration/TypoScript`.
- Place the block in a TypoScript file that is loaded by the sitepackage
  (check how the project includes TypoScript: site set, `sys_template` or
  `ext_localconf.php`).

## TYPO3 v14: Fluid `f:page.headerData`

`f:page.headerData` exists from TYPO3 14.0 and outputs its content as is
(do not put unescaped user input into it). Put it into the page layout or
template of the PAGEVIEW and gate it with a variable that is set only in
Production:

```typoscript
[applicationContext == "Production"]
page.10.variables.matomoEnabled = TEXT
page.10.variables.matomoEnabled.value = 1
[END]
```

Adjust `page.10` to the key of the project's PAGEVIEW object.

```html
<f:if condition="{matomoEnabled}">
    <f:page.headerData>
        <script src="{f:uri.resource(path: 'EXT:sitepackage/Resources/Public/JavaScript/matomo.js')}" data-matomo-url="/statistik/" data-matomo-site-id="1" defer></script>
    </f:page.headerData>
</f:if>
```

URL and site ID may instead come from site settings (`{site.settings.…}`);
in PAGEVIEW `{settings}` holds TypoScript constants, not site settings.

The TypoScript variant above also still works in v14 (`page.headerData`
is a PAGE property, not tied to the template engine); use it when the
project keeps its head tags in TypoScript.

## Verify the rendering

```bash
# Production (live site)
curl -s https://www.example.de/ | grep -o '<script[^>]*matomo[^>]*>'
# Development (DDEV) must return nothing
curl -sk https://<project>.ddev.site/ | grep -o '<script[^>]*matomo[^>]*>'
```

To test the Production branch locally, temporarily set
`TYPO3_CONTEXT=Production` in DDEV only with the user's consent and revert
it afterwards.

## Content Security Policy

Subdirectory installation: Matomo is same-origin, `'self'` covers
`matomo.js` and `matomo.php`; nothing to add.

Subdomain installation, in `config/sites/<site>/csp.yaml` (create it with
`inheritDefault: true` if missing, or extend the existing `mutations`):

```yaml
inheritDefault: true
mutations:
  - mode: "extend"
    directive: "script-src"
    sources:
      - "https://statistik.example.de"
  - mode: "extend"
    directive: "connect-src"
    sources:
      - "https://statistik.example.de"
  - mode: "extend"
    directive: "img-src"
    sources:
      - "https://statistik.example.de"
```

Enabling, report-only mode and violation analysis belong to `typo3-csp`.

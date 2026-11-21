# Evidence Sources

Training knowledge about TYPO3 and extension APIs is not evidence. Versions,
option names and defaults change between releases. Use these sources, in this
order of authority, and record each used source in `references/sources.md`
of the new skill.

## 1. Installed code (highest authority)

In a DDEV project that has the package installed:

```bash
ddev composer show <vendor/package>          # installed version
ls vendor/<vendor>/<package>/                # real structure
ls vendor/<vendor>/<package>/Configuration/  # Sets, TCA, TypoScript, Services
ddev typo3 list | grep -i <keyword>          # real CLI command names
```

Read `Configuration/Sets/*/config.yaml`, `settings.definitions.yaml`,
`ext_localconf.php`, `Configuration/TCA/`, `Resources/Private/Templates/` and
`composer.json` (`require`, `extra.typo3/cms.extension-key`) instead of
guessing names. If the user's live data or output contradicts a document,
the live data wins.

## 2. Official documentation

| What | URL pattern |
|---|---|
| Extension manual (third party) | `https://docs.typo3.org/p/<vendor>/<package>/main/en-us/` (also versioned paths instead of `main`) |
| Extension changelog | usually `…/en-us/ChangeLog/<version>/Index.html` or the repo's `CHANGELOG.md` |
| Core changelog per major | `https://docs.typo3.org/c/typo3/cms-core/main/en-us/Changelog-14.html` (13, 12 …) |
| TYPO3 Explained (Core API) | `https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/` |
| TCA / TypoScript references | `https://docs.typo3.org/m/typo3/reference-tca/main/en-us/`, `https://docs.typo3.org/m/typo3/reference-typoscript/main/en-us/` |

Fetch the page and quote the section that supports a claim. Prefer the
documentation version that matches the target TYPO3/extension version.

## 3. Package metadata

| What | Source |
|---|---|
| Latest versions and their TYPO3 constraints | `https://repo.packagist.org/p2/<vendor>/<package>.json` |
| TER entry, extension key, maintenance status | `https://extensions.typo3.org/extension/<extension_key>` |
| TYPO3 core releases and support dates | `https://get.typo3.org/api/v1/release/` |

Quick constraint check:

```bash
curl -s https://repo.packagist.org/p2/<vendor>/<package>.json \
  | python3 -c "import json,sys;v=json.load(sys.stdin)['packages']['<vendor>/<package>'][0];print(v['version'],v['require'].get('typo3/cms-core'))"
```

## 4. Source repository

The extension's GitHub/GitLab repository: `CHANGELOG.md`, `Documentation/`,
recent issues for known bugs, tags for release dates. Use it when the
rendered documentation lags behind.

## 5. The user's experience

Pitfalls, project conventions and "this only works if …" knowledge from the
user are first-class sources. Record them as such in `sources.md` with a date.
They are what makes a skill better than the documentation.

## Not sources

- Memory of how an API "usually" works.
- Blog posts and forum answers without a version reference (use them only as a
  hint where to look in 1–4).
- Other agent skills, including upstream ones: they can be wrong or outdated.
  Re-verify what you take over.

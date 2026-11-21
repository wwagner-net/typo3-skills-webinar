# Installation and configuration

## Establish compatibility

Inspect the installed package's `composer.json`, `ext_emconf.php`, and lockfile
before selecting an extension version. Use the project's Composer wrapper
(`ddev composer` when established). A new install ordinarily starts with
`composer require t3g/blog`, constrained to a compatible stable release after
checking requirements. Do not copy an upstream development branch's TYPO3/PHP
matrix into a project as a stable support promise.

Review the dependency diff and run the project's TYPO3 extension/database setup
workflow. Check the available CLI commands for that core version; do not invent
an obsolete activation command or run destructive schema updates blindly.

## Select integration mode

The inspected upstream revision ships these Site Sets:

| Set | Purpose |
| --- | --- |
| `blog/integration` | Integrates blog page-template selection with the site's existing renderer |
| `blog/standalone` | Provides a standalone page implementation |
| `blog/static` | Shared plugin rendering/settings; hidden dependency of the public sets |
| `blog/shared` | Defaults for content rendered directly from page templates; hidden dependency |

For an existing custom site, prefer `blog/integration`, provided its assumptions
fit the renderer. It depends on `blog/static` and `blog/shared`; static depends
on `typo3/form`. Verify these in the installed `Configuration/Sets/*/config.yaml`.
Add the public set to the owning site's dependencies or site-package set,
following existing conventions. Do not add all sets indiscriminately.

On older releases, inspect `Configuration/TypoScript/` and the registered static
includes. Use that release's integration includes and constants instead of
assuming Site Sets exist. Avoid loading competing standalone/integration setups.

## Page and record map

Reuse an existing page tree where possible. Otherwise create the blog root and
filter pages with the extension's Blog Page type, individual articles with Blog
Post type, and a data sysfolder configured for blog records. Read the installed
TCA/constants rather than guessing numeric doktypes.

Map these `plugin.tx_blog.settings` keys by purpose:

| Key | Target |
| --- | --- |
| `blogUid` | Blog overview/root page |
| `authorUid` | Author listing/filter page |
| `categoryUid` | Category listing/filter page |
| `tagUid` | Tag listing/filter page |
| `archiveUid` | Archive page |
| `storagePid` | Blog data folder for metadata records |

Do not swap `authorUid` and `tagUid`: the inspected manual's YAML example swaps
their placeholder labels. The semantic field definitions and actual page tree
win. Do not assume post pages or native comment records live in the data folder.
The inspected comment service stores each comment on its post page.

Read the installed `settings.definitions.yaml` and project conventions to place
site-specific IDs in site settings, or in legacy constants where appropriate.
Do not paste placeholder text as functioning YAML or commit guessed IDs. Verify
`plugin.tx_blog.persistence.storagePid` and effective settings after merging.

Add the appropriate native list plugin to each overview/filter page: posts,
author posts, categories, tags, archive. Keep posts' reusable header, footer,
comments and sidebar in page templates rather than repeating content records.

## Routing

If provided by the installed package, merge this import into the existing site
configuration without replacing other imports or route enhancers:

```yaml
imports:
  - { resource: 'EXT:blog/Configuration/Routes/Default.yaml' }
```

Inspect the imported files for enhancer names, namespaces, page restrictions,
slug mappings, and feed typeNums. Blog posts already have page slugs; do not
model them as EXT:news records with a separate detail-page query argument.
Verify tag/category/author/archive pagination links and feed links against real
pages, including another language or site where applicable.

Source evidence: upstream installation/manual setup, set definitions and route
files; exact links and inspected revision are in the source map linked by SKILL.md.

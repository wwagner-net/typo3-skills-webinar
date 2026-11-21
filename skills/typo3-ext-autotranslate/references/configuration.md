# Configuration reference

All names verified against `ext_conf_template.txt`, `Configuration/SiteConfiguration/Overrides/sites.php`
and `Documentation/` of autotranslate 3.6.0 (2.12.0 has the same extension settings).

## Installation

```bash
ddev composer require thieleundklose/autotranslate
ddev typo3 extension:setup
ddev typo3 database:updateschema '*.add,*.change'
```

| Line | TYPO3 | PHP |
|---|---|---|
| 3.x | `^12.4 \|\| ^13.4 \|\| ^14.0` | 8.1–8.5 |
| 2.x | `^11.5 \|\| ^12.4 \|\| ^13.4` | 7.4–8.4 |

A DeepL API key (any plan) is required.

## Extension settings (`EXTENSIONS.autotranslate`)

| Key | Default | Meaning |
|---|---|---|
| `apiKey` | empty | Global DeepL key. A site's `deeplAuthKey` overrides it. |
| `additionalTables` | empty | Standalone record tables, e.g. `tx_news_domain_model_news`. Get `autotranslate_exclude`, `autotranslate_languages`, `autotranslate_last`. |
| `additionalReferenceTables` | `sys_file_reference` | Inline/reference child tables (Content Blocks collections, Mask items). Translated through their parent; only `autotranslate_last`. See [relation-tables.md](relation-tables.md). |
| `fieldsToCopy` | `pi_flexform, hidden` | Copied unchanged into translations, not sent to DeepL. |
| `debug` | `0` | Writes notices/warnings to the AutoTranslate log (`tx_autotranslate_log`). Errors are always logged; flash messages are unaffected. |
| `caching` | `1` | Caches translations to save quota. |
| `enableFileMetadataTranslation` | `0` | Translate global `sys_file_metadata`. Clear system cache after changing. |
| `fileMetadataFields` | `alternative,title,description` | Metadata fields sent to DeepL (only `input`/`text`). |
| `fileMetadataLanguageMapping` | empty | Required for metadata, e.g. `0=DE,1=EN-US,2=FR` (must include 0). |
| `fileMetadataDefaultLanguages` | empty | Preselected target language UIDs for new metadata records. |

After adding tables to either list: cache flush + database compare. TYPO3 v12 and older need the
fields in the site package `ext_tables.sql` (record tables: `autotranslate_exclude`,
`autotranslate_languages`, `autotranslate_last`; relation tables: `autotranslate_last`).

DeepL requests use `$GLOBALS['TYPO3_CONF_VARS']['HTTP']['proxy']` when set.

## Site configuration (Site Management > Sites > Autotranslate)

Stored in `config/sites/<site>/config.yaml`.

| Key | Level | Meaning |
|---|---|---|
| `deeplAuthKey` | site | DeepL key for this site, overrides extension `apiKey`. |
| `deeplSourceLang` | default language | DeepL source language. Without it DeepL guesses; glossaries need it. |
| `deeplTargetLang` | each target language | DeepL target code. Missing → error `No DeepL target language is configured for site language N.` |
| `autotranslate<Table>Enabled` | site | Enables automatic translation for the table (not needed for relation tables). |
| `autotranslate<Table>Languages` | site | Default target language UIDs, e.g. `'3,4,5,6'`. |
| `autotranslate<Table>Textfields` | site | Comma list of columns sent to DeepL (`input`, `text`, `flex`). The form lists unused candidates in the field description. |
| `autotranslate<Table>FileReferences` | site | File fields whose `sys_file_reference` children are localised. |
| `autotranslateSysFileReferenceTextfields` | site | Fields of file references to translate, e.g. `'title, description, alternative'`. |
| `autotranslatePagesUpdateSlug` | site | Regenerate source and translated page slugs when titles change. |
| `autotranslateUseDeeplGlossary` | site | Use glossaries from `deepltranslate_glossary`. |

`<Table>` is the table name in UpperCamelCase: `tt_content` → `TtContent`,
`tx_acme_productlist_items` → `TxAcmeProductlistItems`
(`TranslationHelper::configurationFieldname()`).

### How default languages reach records

The extension injects page TSconfig per site root:
`TCAdefaults.<table>.autotranslate_languages = <Languages>` (`Classes/TsConfig/Loader.php`).
So the defaults only apply to **newly created** records. Records that existed before the
configuration have an empty "Translate automatically to selected languages" field, and saving them
silently does nothing (no flash message). Fix: select the languages on the record or use a batch
translation.

## Automatic translation on save

Runs in the DataHandler hook after all operations, only for default-language records of `pages`,
`tt_content` and `additionalTables` with a non-empty `autotranslate_languages`. Existing
translations are only updated for changed configured fields; new translations get all fields.
Editing a translated record never triggers a translation.

## Record exclusion

"Exclude from autotranslation" and "Translate automatically to selected languages" exist on
`pages`, `tt_content` and record tables, only on default-language records. Excluding stops further
runs; existing translations stay.

## Batch translation

- Backend module Web > Batch Translations (`web_autotranslate`): create, prioritise, run, reset
  jobs, show logs; jobs can also be created from the list module.
- CLI / Scheduler: `vendor/bin/typo3 autotranslate:batch:run 5` (argument = jobs per run).
- Log cleanup: Scheduler task "Table garbage collection" for `tx_autotranslate_log` (all-tables
  task: 180 days).

## Page slugs

```bash
vendor/bin/typo3 autotranslate:slugs:repair 123 --languages=1,2 --levels=2 --dry-run
```

Regenerates default-language slugs from titles (overwrites manual slugs) and repairs translated
paths. Always run `--dry-run` first.

## Glossary

Needs `deepltranslate_core` + `deepltranslate_glossary`, the glossary sysfolder in the same site
tree, `deeplSourceLang` and `deeplTargetLang`, `autotranslateUseDeeplGlossary` enabled, glossary
synchronised and `glossary_ready = 1` in `tx_deepltranslate_glossary`.

## AfterTranslateEvent

`ThieleUndKlose\Autotranslate\Event\AfterTranslateEvent` — post-process translated columns before
saving (`getTranslatedColumns()`, `setTranslatedColumn()`, `getSourceRecord()`, `getTable()`,
`getTargetLanguageUid()`, `getLocalizedUid()`, `getDeeplSourceLang()`, `getDeeplTargetLang()`).
Register as `event.listener` in `Configuration/Services.yaml`.

## Messages

| Message | Meaning |
|---|---|
| Notice `No configured translatable fields were changed for table X.` | Saved, but none of the `Textfields` changed. Normal for parents of relation tables; suspicious if it appears for child tables listed under `additionalTables` (see relation-tables.md). |
| Notice `No non-empty field values were translated by DeepL.` | Source fields empty. |
| Warning `No translatable fields are configured for table X.` | `Textfields` key empty for the table. |
| Error `No DeepL target language is configured for site language N.` | `deeplTargetLang` missing. |
| Error invalid key / quota | Check `deeplAuthKey` / `apiKey` and the DeepL account. |

`autotranslate_last` is only updated when DeepL translated at least one field.

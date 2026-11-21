---
name: typo3-ext-autotranslate
description: "Set up, audit and troubleshoot EXT:autotranslate (thieleundklose/autotranslate, DeepL automatic translation on save) in TYPO3 v12–v14: extension settings (apiKey, additionalTables vs. additionalReferenceTables, fieldsToCopy, debug, caching, file metadata), Site Management > Sites > Autotranslate keys (deeplAuthKey, deeplSourceLang/deeplTargetLang, autotranslate<Table>Enabled/Languages/Textfields/FileReferences), record exclusion, BatchTranslation module and autotranslate:batch:run, slug repair, glossary, AfterTranslateEvent. Use when translated IRRE / Content Blocks Collection / Mask / Powermail child records land in the default-language element, foreign_table_parent_uid points to the default parent, children are duplicated, \"Translation skipped: No configured translatable fields were changed\" appears, saving does not translate, or the per-item exclude option vanished. Do not use for making own extension tables translatable in TCA (typo3-translatable-extension-data) or for XLIFF/label translation."
license: CC-BY-4.0
compatibility: Verified with thieleundklose/autotranslate 3.6.0 on TYPO3 13.4.35 (DDEV, Content Blocks collections); configuration keys identical in 2.12.0. Relation-table handling needs autotranslate >= 2.7.0 (2.x) or >= 3.1.0 (3.x). Needs DDEV/Composer and database read access for diagnosis.
---

# TYPO3 Autotranslate (DeepL)

This skill owns the configuration and troubleshooting of EXT:autotranslate: which tables are
translated how, where each setting lives, and why translations end up in the wrong place. The
installed package in `vendor/thieleundklose/autotranslate/` (`ext_conf_template.txt`,
`Documentation/`, `Classes/Utility/Translator.php`, `CHANGELOG.md`) is the source of truth, then
this skill. TCA localisation of own tables is handed off.

The most common real-world fault: **inline child tables (Content Blocks Collections, Mask items,
Powermail pages/fields) registered under `additionalTables` instead of `additionalReferenceTables`.**
Translated children then keep pointing to the default-language parent and show up there. Check this
first in every project, see step 3.

## Workflow

1. **Inventory (read-only).**
   ```bash
   ddev composer show thieleundklose/autotranslate        # version
   grep -n -A12 "'autotranslate'" config/system/settings.php config/system/additional.php
   grep -n "autotranslate\|deepl" config/sites/*/config.yaml
   ```
   Note the version, `additionalTables`, `additionalReferenceTables`, where the DeepL key lives
   (site `deeplAuthKey` wins over extension `apiKey`) and which tables have `…Enabled: true`.
   **Complete when:** version, both table lists and the per-table site keys are written down.

2. **Check the version against the needed features.** See
   [references/version-history.md](references/version-history.md).
   - `additionalReferenceTables` exists since 2.5.0, but children are only localised recursively and
     re-linked to the translated parent since **2.7.0 / 3.1.0** (2026-07-13).
   - Below that: propose an upgrade (2.x for TYPO3 11–13, 3.x for TYPO3 12–14) before changing
     configuration. Composer changes need approval.
   **Complete when:** the installed version supports relation tables, or an upgrade is proposed.

3. **Classify every additional table.** For each table in `additionalTables` check in TCA whether
   it is the `foreign_table` of an `inline` (or Content Blocks `Collection`) field of another
   table. Content Blocks collection tables are usually named `<vendor>_<element>_<field>`
   (e.g. `tx_acme_productlist_items`, column `foreign_table_parent_uid`).
   - Inline child table → belongs in `additionalReferenceTables`, **not** in `additionalTables`,
     and **not in both**.
   - Standalone record table (news, addresses) → `additionalTables`.
   - Keep `sys_file_reference` in `additionalReferenceTables`.
   Details, the code path and the symptoms: [references/relation-tables.md](references/relation-tables.md).
   **Complete when:** every table is assigned to exactly one list.

4. **Fix the extension configuration (approval needed).** Edit
   `EXTENSIONS.autotranslate` in `config/system/settings.php` (or via Admin Tools > Settings >
   Extension Configuration), e.g.
   ```php
   'additionalReferenceTables' => 'sys_file_reference,tx_acme_productlist_items,tx_acme_timeline_items',
   'additionalTables' => 'tx_news_domain_model_news',
   ```
   then
   ```bash
   ddev typo3 cache:flush
   ddev typo3 database:updateschema '*.add,*.change'
   ```
   Tell the user the visible consequence: child records lose "Exclude from autotranslation" and
   "Translate automatically to selected languages"; they follow the parent record. Site keys
   `autotranslate<Table>Textfields` / `…FileReferences` keep working; `…Enabled` / `…Languages`
   are ignored for relation tables.
   **Complete when:** the configuration is changed, caches flushed, schema compared.

5. **Check the site configuration.** Per site (Site Management > Sites > tab Autotranslate):
   source language `deeplSourceLang` on the default language, `deeplTargetLang` on every target
   language, per table `Enabled`, `Languages` (language UIDs), `Textfields`, `FileReferences`.
   Key names and pitfalls: [references/configuration.md](references/configuration.md).
   **Complete when:** every table in use has text fields, and every target language has a DeepL
   target code.

6. **Find and repair wrongly attached translations.** Run the diagnosis query from
   [references/relation-tables.md](references/relation-tables.md#diagnosis) per child table
   (read-only). Repair either by deleting the wrong child translations in the backend and saving
   the default-language parent again, or with the UPDATE from the same file. Database writes need
   approval and a backup (`ddev export-db` locally; on production only with the user's explicit
   go).
   **Complete when:** the diagnosis query returns no rows, or the user decided to leave old rows.

7. **Test in the backend.** With a DeepL key available:
   1. Add an item to an existing, already translated element and save → one translation per target
      language, attached to the translated parent.
   2. Create a new element together with items in one save → same result, no duplicates.
   3. Re-run the diagnosis query.
   Flash messages and their meaning: [references/configuration.md](references/configuration.md#messages).
   **Complete when:** both scenarios pass and the query is empty.

## Safety

- Composer updates, changes to `config/system/settings.php`, site configuration edits, database
  updates and deletions need the user's approval. Analysis stays read-only.
- Never run repair UPDATEs or deletions on production without an explicit go and a fresh backup.
- Do not print or commit DeepL API keys that are not already in the repository; prefer the site
  setting `deeplAuthKey` or environment-specific `additional.php` when the user asks where to put it.
- Saving or batch-translating sends content to DeepL and uses quota; trigger test translations
  only locally and only when the user agrees.

## References

- [references/relation-tables.md](references/relation-tables.md) — inline/Collection children:
  symptoms, code path, diagnosis and repair SQL, GitHub issues.
- [references/configuration.md](references/configuration.md) — every extension and site setting,
  record exclusion, batch translation, slug repair, file metadata, glossary, events, messages.
- [references/version-history.md](references/version-history.md) — which version introduced what.
- [references/sources.md](references/sources.md) — evidence log.

## Related skills

- `typo3-translatable-extension-data` — make own extension tables translatable (TCA language
  fields, Extbase queries) before autotranslate can handle them.
- `typo3-content-blocks` — defining Collection fields and their tables.
- `typo3-mask-to-content-blocks` — the migration keeps the `tx_mask_*` table names, so existing
  lists stay valid; use it as the moment to audit them.
- `typo3-site-sets` — site configuration and settings structure.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

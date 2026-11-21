# typo3-ext-autotranslate

Sets up, audits and troubleshoots EXT:autotranslate (`thieleundklose/autotranslate`), the
extension that translates pages, content elements and further records with DeepL when editors save
them.

## What this skill solves

The extension is configured in two places (extension settings and site configuration) with
generated key names, and it distinguishes record tables from relation tables. The most frequent
fault is inline child tables (Content Blocks collections, Mask items, Powermail pages/fields)
registered as record tables: their translations stay attached to the default-language parent. The
skill finds that, fixes the configuration, repairs existing data and covers the remaining settings
(DeepL key and languages, text fields, exclusion, batch translation, slugs, glossary, events).

## Use when

- Translated collection/IRRE items appear in the default-language element.
- `foreign_table_parent_uid` of translated children points to the default parent, or children are
  duplicated.
- "Translation skipped: No configured translatable fields were changed" appears unexpectedly, or
  saving translates nothing.
- autotranslate is installed in a new project or an existing setup should be audited or upgraded.

## Expected outputs

- Inventory of version, table lists and site keys.
- Corrected `EXTENSIONS.autotranslate` table lists (after approval).
- Diagnosis query results per child table and, if wanted, the repair.
- Test steps for the backend.

## Context requirements

- TYPO3 v12–v14, Composer mode, DDEV with database access.
- autotranslate ≥ 2.7.0 or ≥ 3.1.0 for relation tables (otherwise an upgrade is proposed).
- Approval for Composer, configuration and database changes; a DeepL key for live tests.

## Installation

Copy the whole folder into `~/.claude/skills/typo3-ext-autotranslate/` (personal) or
`.claude/skills/typo3-ext-autotranslate/` in a project.

## Example prompts

- "Wir nutzen autotranslate. In einem Content Block mit Collection landen die Übersetzungen der Items alle im deutschen Element."
- "Prüf mal die autotranslate-Konfiguration in diesem Projekt."
- "Beim Speichern wird nichts übersetzt, und es kommt keine Meldung."
- "Set up autotranslate with DeepL for English and French."

## Validation

- `check_integration.py` from `typo3-skill-author` and the upstream `validate-skill.py --strict-portable`.
- Practical test on a customer project (TYPO3 13.4.35, autotranslate 3.6.0, Content Blocks
  collections), see `references/sources.md`.

## Related skills

- `typo3-translatable-extension-data` — TCA localisation of own tables.
- `typo3-content-blocks` — Collection fields and their tables.
- `typo3-mask-to-content-blocks` — Mask migration keeps `tx_mask_*` table names; audit the lists then.
- `typo3-site-sets` — site configuration structure.

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

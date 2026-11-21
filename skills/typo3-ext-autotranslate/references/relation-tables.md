# Inline child tables (IRRE, Content Blocks Collections, Mask, Powermail)

## Symptoms of the wrong configuration

- In the default-language element the editor sees translated items ("Mon test", "La mia
  recensione" …) next to the German ones.
- In the database the translated children have the correct `sys_language_uid` and `l10n_parent`,
  but the foreign field (Content Blocks: `foreign_table_parent_uid`) still holds the uid of the
  **default-language** parent instead of its translation.
- Flash message after saving the parent: `Translation skipped — No translation was performed: No
  configured translatable fields were changed for table tt_content.`
- Sometimes several translations per language of the same child (new parent + new items in one
  save).
- Powermail variant: pages/fields are localised but keep the untranslated text
  (GitHub issue #170).

## Cause

| Listed under | What happens |
|---|---|
| `additionalTables` | The child is queued as an independent record and translated via `DataHandler::localize()`. That copies the foreign field from the source record, so the translation stays attached to the default-language parent. Nothing corrects it afterwards. |
| `additionalReferenceTables` | The child is translated through its parent: `Translator::translateAdditionalReferences()` → `ensureLocalizedInlineReferenceRecord()` → `buildInlineReferenceLocalizationUpdateFields()` sets the foreign field to the localised parent and writes `l10n_parent` / `l10n_source`. |
| both lists | Both paths run; results depend on save order (two saves needed, duplicates; issues #136, #169). Do not do this. |

Relevant columns of the parent are found automatically
(`TranslationHelper::translationReferenceColumns()`: TCA `inline` / `select` / `group` fields whose
`foreign_table` is the child table). No extra site key is needed for the relation itself.

Official wording (`Documentation/Configuration/ExtensionConfiguration/Readme.md`):
"For nested Content Blocks collections, add the generated collection tables to 'Additional
supported relation tables'."

## Consequences of the correct configuration

- Children get only `autotranslate_last`; `autotranslate_exclude` and `autotranslate_languages`
  disappear from the child form. Target languages come from the parent record.
- To keep a child from being translated: exclude the parent, or remove the table/field from the
  configuration (`Documentation/Configuration/ExcludingRecords/Readme.md`).
- Site keys `autotranslate<Table>Textfields` and `autotranslate<Table>FileReferences` still apply;
  `…Enabled` and `…Languages` are not evaluated for relation tables.
- Nested levels (collection inside collection, files inside items) are handled recursively, as long
  as every level's table is listed.
- TYPO3 v12 and older: relation tables need `autotranslate_last int(11) DEFAULT '0' NOT NULL` in
  the site package's `ext_tables.sql`; v13+ gets it automatically.

## Find the child tables

```bash
# tables currently configured
grep -n "additionalTables\|additionalReferenceTables" config/system/settings.php
# Content Blocks collections and their tables
grep -rn "type: Collection" -A3 packages/*/ContentBlocks/ | grep -E "identifier|table"
```

Without an explicit `table:` the collection table name is derived from the field identifier
(observed: identifier `tx_acme_productlist_items` with `prefixFields: false` → table
`tx_acme_productlist_items`). Confirm the real table and its foreign field instead of guessing:
`ddev mysql -e "SHOW TABLES"` and `ddev mysql -e "DESCRIBE <table>"` (Content Blocks collections:
`foreign_table_parent_uid`). For Mask or Powermail, read `foreign_field` from the parent's TCA
column and adapt the queries below.

## Diagnosis

Read-only. Replace `<child>` and, if needed, the foreign field and parent table. For `tt_content`
the translation pointer is `l18n_parent`; for other parent tables use their
`ctrl.transOrigPointerField`.

```sql
SELECT c.uid, c.sys_language_uid AS lang, c.l10n_parent,
       c.foreign_table_parent_uid AS parent_uid, p.sys_language_uid AS parent_lang,
       t.uid AS expected_parent, c.header
FROM <child> c
JOIN tt_content p ON p.uid = c.foreign_table_parent_uid
LEFT JOIN tt_content t ON t.l18n_parent = p.uid
                      AND t.sys_language_uid = c.sys_language_uid
                      AND t.deleted = 0
WHERE c.sys_language_uid > 0
  AND c.deleted = 0
  AND p.sys_language_uid <> c.sys_language_uid;
```

Rows = translated children attached to a parent of another language. `expected_parent` NULL means
the parent has no translation in that language yet.

Run for all child tables at once:

```bash
for t in tx_acme_productlist_items tx_acme_timeline_items; do
  echo "== $t"
  ddev mysql -e "SELECT c.uid, c.sys_language_uid, c.foreign_table_parent_uid FROM $t c JOIN tt_content p ON p.uid = c.foreign_table_parent_uid WHERE c.sys_language_uid > 0 AND c.deleted = 0 AND p.sys_language_uid <> c.sys_language_uid;"
done
```

## Repair

Fix the configuration first (SKILL.md step 4), otherwise new wrong rows appear.

**Option A, via backend (preferred for few rows):** delete the wrongly attached translated items in
the default-language element, then save the default-language element again. The children are
localised again and attached correctly.

**Option B, SQL (many rows, approval + backup needed):**

```sql
UPDATE <child> c
JOIN tt_content p ON p.uid = c.foreign_table_parent_uid
JOIN tt_content t ON t.l18n_parent = p.uid
                 AND t.sys_language_uid = c.sys_language_uid
                 AND t.deleted = 0
SET c.foreign_table_parent_uid = t.uid
WHERE c.sys_language_uid > 0
  AND c.deleted = 0
  AND p.sys_language_uid <> c.sys_language_uid;
```

Afterwards check for duplicates (several live translations of the same `l10n_parent` and
language under the same parent) and delete the surplus ones in the backend:

```sql
SELECT l10n_parent, sys_language_uid, foreign_table_parent_uid, COUNT(*) AS n
FROM <child>
WHERE sys_language_uid > 0 AND deleted = 0
GROUP BY l10n_parent, sys_language_uid, foreign_table_parent_uid
HAVING n > 1;
```

Then `ddev typo3 cache:flush` (or `vendor/bin/typo3 cache:flush` on the server).

## Known issues (GitHub, thieleundklose/tk-typo3-autotranslate)

| Issue | State (2026-10-13) | Content |
|---|---|---|
| #169 | open | Collection children keep the default parent pointer and can be duplicated (TYPO3 14.3.7, 3.5.0, child table with own `autotranslate_languages`, i.e. configured as record table). Proposed patch, no maintainer reply yet. |
| #170 | open | Powermail pages/fields under `additionalTables`: localised but not translated, "No configured translatable fields were changed for table tx_powermail_domain_model_page". |
| #136 | closed | Same picture on TYPO3 14; on TYPO3 13 with the tables in both lists only a two-step save worked. |
| #103, #78 | closed | Older versions; maintainer answer: put Content Blocks collection / Mask item tables into `additionalReferenceTables`. |

Recheck open issues before telling a TYPO3 14 user the problem is solved:
`gh issue list -R thieleundklose/tk-typo3-autotranslate --state all --search "inline"`.

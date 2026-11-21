# Version history relevant for configuration

Verified with `git log -S` and tags in https://github.com/thieleundklose/tk-typo3-autotranslate
(2026-10-13).

| Version (date) | Change |
|---|---|
| 1.3.0 (2025-02) | `additionalTables` introduced (commit a1a10e1). News must be added there manually after upgrading. |
| up to 2.4.x | Only `sys_file_reference` handled as child table (hard-coded in `Translator.php`). Inline children of other tables could only be listed as standalone records → wrong parent pointer. |
| 2.5.0 (2026-02, commit 2b393fc from 2026-01-04) | `additionalReferenceTables` introduced, label "Additional supported reference Tables", example only `sys_file_reference`. CHANGELOG: "support for relation tables including ContentBlocks collections". |
| 2.7.0 / 3.1.0 (2026-07-13) | Recursive localisation of relation tables, existing child translations reused and re-linked to the translated parent, relation tables no longer need their own enable checkbox, `type=file` fields on relation tables detected. Label renamed to "Additional supported relation tables". |
| 3.0.0 (2026-06-25) | 3.x line for TYPO3 12–14; 2.x continues for TYPO3 11–13. |
| 3.6.0 / 2.12.0 (2026-10) | Current at time of writing; identical extension settings. |

Consequence: projects configured before mid-2026 often list collection tables under
`additionalTables` because there was no working alternative. When touching such a project, upgrade
to ≥ 2.7.0 / ≥ 3.1.0 and move the tables (SKILL.md steps 2–4).

Check the installed line quickly:

```bash
ddev composer show thieleundklose/autotranslate | grep -E '^versions'
grep -n "additionalReferenceTables" -A1 vendor/thieleundklose/autotranslate/ext_conf_template.txt
```

A label still reading "Additional supported reference Tables" means a version below 2.7.0.

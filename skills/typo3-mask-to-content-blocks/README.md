# typo3-mask-to-content-blocks

Migrates Mask content elements (`mask/mask`) to Content Blocks (`friendsoftypo3/content-blocks`)
with the automatic `nhovratov/mask-to-content-blocks` command, on TYPO3 v13 before the upgrade
to v14.

## What this skill solves

Mask 9 only supports TYPO3 12.4 and 13.4. The migration command recreates every Mask element as
a Content Block with the same CType and field names, so no database migration is needed. The
skill handles what the command does not: disabled elements it skips, removing Mask at the right
moment, lint and labels, template adaptations (link fields, partials, `lib.maskElement`), page
template fields, and a cleanup that does not delete `tx_mask_*` data still in use.

## Use when

- A TYPO3 v13 project with `mask/mask` is to be upgraded to v14.
- `typo3-v13-to-v14-upgrade` lists Mask as a blocker.
- Migrated blocks behave differently from the Mask elements.
- Someone wants to drop old `tx_mask_*` tables or columns after a migration.

## Expected outputs

- Generated Content Blocks under the site package's `ContentBlocks/ContentElements/`.
- `mask/mask` and the tool removed from `composer.json`.
- Clean `content-blocks:lint`, labels, adapted templates.
- A completed review checklist and a list of open points.

## Context requirements

- TYPO3 13.4, Composer mode, DDEV, Mask loaded with a configured `content` path.
- Database and file backup, a Git branch.
- Approval for Composer changes, the migration command, schema changes and deletions.

## Installation

Copy the folder into your agent's skills directory, e.g. `~/.claude/skills/typo3-mask-to-content-blocks/`.

## Example prompts

- "Wir wollen auf TYPO3 14, nutzen aber noch Mask. Migrier die Elemente nach Content Blocks."
- "I ran mask-to-content-blocks:migrate. What do I have to check before trusting the result?"
- "Nach der Mask-Migration zeigt ein Link-Feld nichts mehr an."
- "Kann ich die alten tx_mask-Tabellen nach der Migration löschen?"

## Validation

- `check_integration.py` from `typo3-skill-author` and the upstream `validate-skill.py --strict-portable`.
- Evidence in `references/sources.md`; practical test not run yet.

## Related skills

- `typo3-content-blocks` — `config.yaml`, field types, lint errors.
- `typo3-mask-element-rebuild` — manual rebuild when the old Mask site is separate.
- `typo3-v13-to-v14-upgrade` — the upgrade this migration unblocks.
- `typo3-ext-autotranslate` — autotranslate table lists after the migration.

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

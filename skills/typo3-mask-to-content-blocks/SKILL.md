---
name: typo3-mask-to-content-blocks
description: "Migrate TYPO3 Mask content elements (mask/mask) to friendsoftypo3/content-blocks with the nhovratov/mask-to-content-blocks tool (mask-to-content-blocks:migrate) on TYPO3 v13, before an upgrade to v14 where Mask no longer exists. Covers sequencing on v13, disabled Mask elements that the tool skips, removing mask/mask immediately after migrating (otherwise the Mask definition wins), content-blocks:lint, labels, link fields needing .url, nested content and repeating fields (tx_mask_* tables with parentid), page template fields, lib.maskElement overrides, the 'Element xxx is missing in Mask definition' preview message, and a safe cleanup that keeps the tx_mask_* columns still used by the new blocks. Use when a project has mask/mask, plans TYPO3 v14, or when typo3-v13-to-v14-upgrade finds Mask. Do not use for rebuilding single Mask elements by hand from a JSON export of a separate old site (typo3-mask-element-rebuild) or for general Content Block authoring (typo3-content-blocks)."
license: CC-BY-4.0
compatibility: Verified against nhovratov/mask-to-content-blocks (main, commit 30aa4e4, requires typo3/cms-core ^13.4, mask/mask ^9, content-blocks ^1.3), mask/mask 9.0.12 (TYPO3 12.4/13.4 only) and content-blocks 1.6.5 commands. Needs a running TYPO3 v13.4 Composer project with Mask loaded, DDEV, and a backup.
---

# TYPO3 Mask to Content Blocks Migration

This skill moves Mask content elements to Content Blocks with the automatic migration command
and makes sure the result is actually the one being tested. Mask 9 supports TYPO3 12.4 and 13.4
only, so every project with `mask/mask` has to do this on v13 before going to v14. The installed
tool in `vendor/nhovratov/mask-to-content-blocks/` and the official guide
(<https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Migrations/Mask/Index.html>)
are the source of truth, then this skill. `config.yaml` details, field types and templating are
handed off to `typo3-content-blocks`.

What the tool does (from its source): it reads the loaded Mask definitions for `tt_content`,
creates one Content Block per element in the extension that Mask's `content` path points to
(`name: mask/<key>`, `typeName: mask_<key>`, `prefixFields: false`, identifiers = Mask field keys),
copies the frontend template, backend preview and icon, and **skips hidden (disabled) Mask
elements**. Because names stay identical, no database migration is needed.

## Workflow

1. **Check prerequisites (read-only).**
   ```bash
   ddev composer show typo3/cms-core mask/mask
   grep -n "'mask'" -A8 config/system/settings.php       # Mask extension config: content/backend paths
   git status
   ```
   TYPO3 must be 13.4 (latest patch preferred) and Mask loaded. Mask's extension configuration
   needs a `content` path such as `EXT:site_package/Resources/Private/Mask/Frontend/Templates/`,
   otherwise the command fails with "Please provide extension where to put Content Blocks in."
   **Complete when:** v13.4, Mask version and the target extension key are known and the working
   tree is clean.

2. **Prepare (approval needed).** Create a branch, back up database and files
   (`ddev export-db --file=before-mask-migration.sql.gz`, `ddev snapshot`). Keep a copy of the
   Mask JSON (`mask.json` or the configured folder) for later comparison.
   In the Mask backend module list the **disabled** elements: the tool skips them, so their
   existing content records would end up with a CType nobody defines. Per element decide with the
   user: delete the element and its content, or enable it before migrating (and restrict it later
   via backend user permissions; Content Blocks has no disabled state).
   **Complete when:** backup exists and every disabled element has a decision.

3. **Install and migrate.**
   ```bash
   ddev composer require nhovratov/mask-to-content-blocks friendsoftypo3/content-blocks
   ddev typo3 mask-to-content-blocks:migrate
   ```
   The command has no options. New blocks appear under
   `<target-ext>/ContentBlocks/ContentElements/<key-with-dashes>/`.
   **Complete when:** one Content Block folder exists per enabled Mask element.

4. **Remove Mask immediately.** Official note: "Removing Mask is necessary, or else the Content
   Elements are defined twice: by Mask and by Content Blocks. The Mask definition will 'win'."
   Any test before this step tests Mask, not the migration.
   ```bash
   ddev composer remove mask/mask nhovratov/mask-to-content-blocks
   ddev typo3 cache:flush
   ddev typo3 extension:setup
   ```
   **Complete when:** `mask/mask` is gone from `composer.json` and caches are flushed.

5. **Lint and generate labels.**
   ```bash
   ddev typo3 content-blocks:lint
   ddev typo3 content-blocks:language:generate --extension=<target_ext>
   ```
   Fix every lint error (JSON pointers such as `/fields/3/fields/0`, see `typo3-content-blocks`).
   Mask has no translation feature, so labels must be filled from the Mask backend labels.
   **Complete when:** lint reports no errors and every block has a `language/labels.xlf`.

6. **Review the generated blocks.** Work through
   [references/mask-migration-issues.md](references/mask-migration-issues.md): link fields
   (`{data.field.url}`), nested content config, page template fields, RTE presets, file field
   settings, TypoScript using `lib.maskElement`, custom PHP using Mask classes.
   **Complete when:** every item of the checklist there is ticked or listed as open for the user.

7. **Test every element.** Frontend output compared with a screenshot taken before step 3, backend
   form, backend preview, new-content-element wizard (icon, label), translated pages.
   The preview message `Element "xxx" is missing in Mask definition.` must be gone (it disappears
   once Mask is uninstalled).
   **Complete when:** all elements render as before or the differences are reported.

8. **Clean up carefully (approval needed).** Remove Mask-only TCA overrides, TypoScript and the
   Mask JSON once no longer needed. The new blocks **still use** `tx_mask_*` columns in
   `tt_content` and `tx_mask_*` inline tables; only drop columns/tables that no `config.yaml`
   references:
   ```bash
   grep -rhoE "identifier: tx_mask_[a-z0-9_]+" <target-ext>/ContentBlocks | sort -u   # still used
   ddev mysql -e "SHOW TABLES LIKE 'tx_mask%'"
   ddev mysql -e "SHOW COLUMNS FROM tt_content LIKE 'tx_mask%'"
   ```
   Compare both lists; let the Install Tool's "Analyze Database Structure" propose removals and
   confirm each one against the used identifiers.
   **Complete when:** nothing still referenced was removed.

9. **Check dependent extensions.** If `thieleundklose/autotranslate` is installed, Mask item
   tables keep their names, so the configuration still applies; audit it with
   `typo3-ext-autotranslate` (item tables belong in `additionalReferenceTables`).
   ```bash
   grep -n "additionalTables\|additionalReferenceTables" config/system/settings.php
   ```
   **Complete when:** dependent configuration is checked or not present.

## Integration with major-version upgrades

In `typo3-v13-to-v14-upgrade` treat `mask/mask` as a hard pre-upgrade blocker: classify it as
`migrate` with this skill as the action, run it before Composer constraints move to v14, and do
not continue the v14 upgrade while `mask/mask` is in `composer.json`. The tool requires
`typo3/cms-core ^13.4` and cannot run after the core upgrade.

## Safety

- Composer changes, the migration command, database schema changes and file deletions need the
  user's approval; steps 1 and the review are read-only.
- Always back up database and files before step 3; work on a branch.
- Never drop `tx_mask_*` columns or tables just because of the prefix (step 8).
- Never decide alone to delete content of disabled Mask elements.
- Run the migration only locally/DDEV; deploy the result like any code change.

## References

- [references/mask-migration-issues.md](references/mask-migration-issues.md) — field mapping,
  structural limitations, known conversion problems, review checklist.
- [references/sources.md](references/sources.md) — evidence log.

## Related skills

- `typo3-content-blocks` — `config.yaml`, field types, lint errors, templates.
- `typo3-mask-element-rebuild` — rebuild single Mask elements by hand when the old Mask site is
  separate (e.g. TYPO3 v12) and the tool cannot run against it.
- `typo3-v13-to-v14-upgrade` — the upgrade this migration unblocks.
- `typo3-ext-autotranslate` — check autotranslate table lists after migrating.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

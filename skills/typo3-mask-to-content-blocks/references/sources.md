# Sources

Verified: 2026-10-13 against nhovratov/mask-to-content-blocks main (commit 30aa4e4, 2026-08-13),
mask/mask 9.0.12 (Packagist), content-blocks docs (main) and the content-blocks 1.6.5 CLI in a
local TYPO3 v13 DDEV project
Practical test: not run (documentation- and source-based only)

Official documentation and primary sources:

- Content Blocks Mask migration guide: <https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Migrations/Mask/Index.html>
- Content Blocks field types: <https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/YamlReference/FieldTypes/Index.html>
- Content Blocks nested content: <https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/API/NestedContentElements/Index.html>
- Migration tool source and README: <https://github.com/nhovratov/mask-to-content-blocks>
- Mask package metadata: <https://packagist.org/packages/mask/mask>

| Claim / section | Source |
|---|---|
| Mask 9 supports TYPO3 12.4/13.4 only | https://repo.packagist.org/p2/mask/mask.json (9.0.12: `^13.4 \|\| ^12.4`) |
| Tool requires `typo3/cms-core ^13.4`, `mask/mask ^9`, `content-blocks ^1.3` | composer.json of nhovratov/mask-to-content-blocks |
| Command name, no options | Classes/Command/MaskToContentBlocksCommand.php; README of the tool |
| Target extension from Mask `content` setting, error "Please provide extension where to put Content Blocks in." | MaskToContentBlocksCommand.php `extractExtensionFromMaskConfiguration()` |
| Hidden Mask elements skipped | MaskToContentBlocksCommand.php `execute()` (`if ($element->hidden) continue;`) |
| Generated name/typeName/prefixFields/basics, identifiers = Mask keys, useExistingField for core fields | MaskToContentBlocksCommand.php `execute()`, `traverseMaskColumnsRecursive()` |
| Field type mapping, fallback to Text, file/media allowed defaults, t3editor for formatted text | MaskToContentBlocksCommand.php `traverseMaskColumnsRecursive()` |
| Nested content config (tx_mask_content_parent_uid, tablenames, role, allowedRecordTypes) | MaskToContentBlocksCommand.php; official guide "Nested Content" |
| Repeating fields use `foreign_field: parentid` | Official guide "Recreation of a Mask Element" |
| Templates, preview, icon copied | MaskToContentBlocksCommand.php `copyFrontendTemplate()`, `copyPreviewTemplate()`, `copyIcon()` |
| No database migration needed | Official guide intro and "Automatic migration" |
| "The Mask definition will 'win'" — remove Mask right after migrating | Official guide note |
| Link field `.url`, partials/layouts, labels, icon, preview message, page template fields, disabled elements | Official guide sections Templates, Icon, Labels, Finish, Limitations |
| `lib.maskElement` → `lib.contentBlock` | README of nhovratov/mask-to-content-blocks "Final steps" |
| `content-blocks:lint`, `language:generate --extension`, `generate:frontend`, `generate:backend-preview`, `content-blocks:list` | `ddev typo3 list content-blocks` / `help` with content-blocks 1.6.5 |
| Doc URLs reachable (YamlReference/FieldTypes, API/NestedContentElements, Migrations/Mask) | curl HTTP 200, 2026-10-13 (old FieldTypes/Index.html → 404, replaced) |
| Cleanup must keep tx_mask_* still used | derived from identifiers = Mask keys (tool source); practical experience with autotranslate table lists after a migration (2026-10) |
| Run before the v14 upgrade | tool constraint `^13.4`; Mask has no v14 release |

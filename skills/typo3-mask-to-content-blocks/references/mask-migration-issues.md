# Mask → Content Blocks: mapping, limitations, review checklist

Sources: tool source `Classes/Command/MaskToContentBlocksCommand.php`
(<https://github.com/nhovratov/mask-to-content-blocks>) and the official guide
<https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Migrations/Mask/Index.html>.
Further reading: nested content elements
<https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/API/NestedContentElements/Index.html>,
field types <https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/YamlReference/FieldTypes/Index.html>.

## What the command generates

| Aspect | Result |
|---|---|
| Scope | Only Mask content elements (`tt_content`). Page template fields are not migrated. |
| Disabled (hidden) Mask elements | Skipped silently. |
| Location | Extension taken from Mask's `content` setting; folder `ContentBlocks/ContentElements/<key with dashes>/`. |
| `config.yaml` | `name: mask/<key-with-dashes>`, `typeName: mask_<key>` (same CType), `prefixFields: false`, basics `TYPO3/Appearance`, `TYPO3/Links`. |
| Fields | `identifier` = Mask field key (`tx_mask_…`), core fields with `useExistingField: true`, Mask TCA config merged in, booleans/integers normalised. |
| Repeating fields | `Collection` on the existing `tx_mask_<key>` table; `foreign_field` taken from Mask TCA (`parentid`). |
| Nested content | `Collection` on `tt_content` with `foreign_field: tx_mask_content_parent_uid`, `foreign_table_field: tx_mask_content_tablenames`, `foreign_match_fields: {tx_mask_content_role: <field>}`, `allowedRecordTypes` from Mask's allowed CTypes. |
| Templates | Frontend template and backend preview copied as they are; icon copied/converted to `assets/`. |
| Database | Names unchanged, so no data migration ("no database migrations are necessary"). |

## Field type mapping (from the tool)

| Mask type | Content Blocks type | Check |
|---|---|---|
| string | `Text` | Unknown Mask types also fall back to `Text`: treat unexpected `Text` fields as a failure. |
| integer, float | `Number` | |
| link | `Link` | Template must test `.url`, see below. |
| date, datetime, timestamp | `DateTime` | |
| text, richtext | `Textarea` | Rich text keeps `enableRichtext` from Mask TCA; check the RTE preset. Text with a code format gets `renderType: t3editor`. |
| check | `Checkbox` | |
| radio | `Radio` | |
| select | `Select` | Empty `items` are removed; check `itemsProcFunc` / foreign tables. |
| email | `Email` | |
| category | `Category` | |
| file, media | `File` | Default `allowed`: `common-image-types` (file) / `common-media-types` (media) when Mask had none; check crop variants and `maxitems`. |
| colorpicker | `Color` | |
| folder | `Folder` | |
| slug | `Slug` | |
| group | `Relation` | |
| inline (repeating) | `Collection` | See above. |
| content (nested) | `Collection` | See above. |
| tab, linebreak, palette | `Tab`, `Linebreak`, `Palette` | Compare the backend form layout. |

## Structural limitations

1. **Page template fields.** No equivalent in Content Blocks. Use custom page types (doktypes) and
   move pages with special backend layouts to them. Manual work, plan it separately.
2. **Disabled elements.** Content Blocks has no disabled state. The tool skips hidden Mask
   elements, so content using them loses its definition. Delete them first, or enable them before
   migrating and restrict them later via backend user permissions.
3. **Nested content.** Mask hides children with `colPos = 999`; Content Blocks uses the parent
   reference field. The tool writes the needed Collection config; verify that children appear in
   the parent's form, not in the page module, and that `allowedRecordTypes` is right.

## Known conversion problems

1. **Testing before Mask is removed.** The Mask definition wins as long as `mask/mask` is
   installed; remove it right after `migrate`.
2. **Link fields.** Since Content Blocks 1.0 a Link field is an object:
   ```html
   <!-- Before (Mask) -->
   <f:if condition="{data.tx_mask_link_field}">
   <!-- After (Content Blocks) -->
   <f:if condition="{data.tx_mask_link_field.url}">
   ```
3. **TypoScript.** Overrides of `lib.maskElement` must move to `lib.contentBlock`; the tool does
   not touch TypoScript.
4. **Templates with partials/layouts.** Only the template file is copied. Move partials and
   layouts to the block's `templates/partials` and `templates/layouts`, or keep shared ones in the
   site package and adjust paths.
5. **Labels.** Mask has no translation feature; `content-blocks:language:generate` only prefills
   keys. Copy the labels from the Mask module or the saved JSON.
6. **Custom PHP using Mask classes** (ViewHelpers, DataProcessors, hooks) breaks once Mask is
   removed. Search: `grep -rn 'MASK\\Mask' packages/ --include=*.php`.
7. **Backend preview message** `Element "xxx" is missing in Mask definition.` while Mask is still
   installed; it disappears after removal.
8. **Lint errors.** The command gives no guarantee; fix every `content-blocks:lint` error.
9. **Dependent configuration.** Extensions that reference `tx_mask_*` tables (e.g. autotranslate
   table lists) keep working because names stay; audit them anyway (SKILL.md step 9).

## Review checklist

- [ ] Disabled Mask elements were handled before `migrate`.
- [ ] `mask/mask` and the tool were removed right after `migrate`, before any test.
- [ ] `content-blocks:lint` passes.
- [ ] Every CType used in `tt_content` is defined:
      `ddev mysql -e "SELECT CType, COUNT(*) FROM tt_content WHERE CType LIKE 'mask_%' AND deleted=0 GROUP BY CType"`
      compared with `ddev typo3 content-blocks:list`.
- [ ] No field fell back to `Text` unexpectedly.
- [ ] Link fields test `.url`.
- [ ] Repeating and nested content show their children in the backend form and render in the frontend.
- [ ] File fields keep allowed types, `maxitems` and crop variants.
- [ ] Rich text fields use the intended RTE preset.
- [ ] `labels.xlf` has real labels; the icon shows in the wizard.
- [ ] Partials/layouts resolve; frontend output matches the screenshots taken before.
- [ ] `lib.maskElement` references and Mask PHP classes are gone.
- [ ] Page template fields have a plan (doktypes) if they were used.
- [ ] Cleanup removed only `tx_mask_*` columns/tables that no block references.

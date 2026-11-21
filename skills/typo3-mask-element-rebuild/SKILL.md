---
name: typo3-mask-element-rebuild
description: "Rebuilds a single TYPO3 Mask content element as a Content Block (friendsoftypo3/content-blocks) by hand from a Mask JSON export (tables.tt_content.elements, tx_mask_* columns, --inlinetable-- repeaters) and its Fluid template, when the old Mask site (often TYPO3 v12) is separate and the target is TYPO3 v14. Covers config.yaml with collections, labels.xlf with collection-prefixed keys, template conversion, extracting and encapsulating the original CSS from the old page, an SVG icon, a light/dark backend preview with link targets as page title and tree path, and viewport tests against the original with Playwright. Use when the user hands over a Mask JSON and template and asks e.g. 'als Content Block nachbauen', 'CSS von der alten Seite übernehmen', 'Backend-Preview für das Element'. Do not use for bulk migration inside a running v13 instance (use typo3-mask-to-content-blocks) or new Content Blocks without a Mask original (use typo3-content-blocks)."
license: CC-BY-4.0
compatibility: Verified on TYPO3 14.3.7 with friendsoftypo3/content-blocks 2.4.10 in DDEV, source export from Mask 8.1.0 on TYPO3 v12. Needs ddev, curl, Node.js with the playwright package and an installed Google Chrome for the tests.
---

# TYPO3 Mask Element Rebuild

This skill rebuilds one Mask element as a Content Block so that the backend
form and the frontend output match the original, then improves it: encapsulated
CSS, an icon, a helpful backend preview and robust responsive behaviour. The
sources of truth are the Mask JSON export, the original Fluid template and the
rendered original page; for Content Blocks behaviour the installed package in
`vendor/friendsoftypo3/content-blocks` beats documentation and memory. Field
syntax and general Content Blocks work are handed to `typo3-content-blocks`.

Worked example used throughout: a Mask element `headertwo` (two tiles, each with
image or video, logo, link text and link) rebuilt as `acme/headertwo`.

## Workflow

1. **Collect the inputs.** Ask for anything missing:
   - Mask JSON export of the element and its Fluid template (often dropped into
     a temporary folder such as `packages/<sitepackage>/mask_temp/`);
   - URL of the original element on the old site (DDEV or live), ideally with
     the `#c<uid>` anchor;
   - a screenshot of the original backend form if labels matter;
   - the target site package (from `content-blocks.yaml` / project CLAUDE.md).
   Read the JSON fully: `tables.tt_content.elements.<key>` (label, `columns`,
   `labels`), `tables.tt_content.tca` (fields with `type`, `config`, `order`),
   and for repeaters the child table `tables.<tx_mask_…>` whose fields carry
   `inlineParent` and `order`. See
   [references/mask-export-and-template.md](references/mask-export-and-template.md).
   **Complete when:** every Mask field is listed with type, label, description,
   order, min/max items and allowed file extensions.

2. **Study the target project's conventions.** Read `content-blocks.yaml`
   (vendor, extension, default `basics`, `prefixFields`), the skeleton under
   `ContentBlocks/content-blocks-skeleton/`, and one or two existing blocks of
   the base extension (e.g. `vendor/acme/base-theme/ContentBlocks/ContentElements/*`)
   for naming, icon style and preview style. Check the installed Content Blocks
   version in `composer.lock`.
   **Complete when:** vendor/name/typeName, group and basics are decided.

3. **Generate and configure the Content Block.**

   ```bash
   ddev typo3 make:content-block --content-type=content-element --vendor=<vendor> \
     --name=<name> --title="<Mask label>" --extension=<sitepackage>
   ```

   Then rewrite `config.yaml` from the field list (field type mapping: the
   table "Typical Field-Type Mapping" in the `typo3-mask-to-content-blocks`
   skill, file `references/mask-migration-issues.md`).
   Key rules:
   - Mask `inline` with `--inlinetable--` → `type: Collection` with the same
     `minitems`/`maxitems` and `appearance` (`levelLinksPosition`, `useSortable`, …).
   - Mask `file` → `type: File` with `allowed` from `allowedFileExtensions`.
   - Use only the `basics` the Mask element actually had (Mask shows
     Appearance, Links, Categories). Drop project-default basics whose fields
     the template would ignore, and say so.
   - The collection's record title (`ctrl.label`) defaults to its first text
     field, Mask used its first field. Keep or set `labelField` and tell the user.
   Then delete unused generated assets and run:

   ```bash
   ddev typo3 cache:flush -g system
   ddev typo3 extension:setup --extension=<sitepackage>
   ddev typo3 content-blocks:lint 2>&1 | grep -i -A4 <name>   # other blocks may already fail
   ```

   **Complete when:** lint shows no error for the new block and the tables/columns exist.

4. **Write the labels.** In `language/labels.xlf`, fields inside a Collection
   need the collection identifier as prefix and select/checkbox items count from 0:
   `<collection>.<field>.label`, `<collection>.<field>.description`,
   `<collection>.<field>.items.0.label`. Verify with the generator:

   ```bash
   ddev typo3 content-blocks:language:generate <vendor>/<name> --print
   ```

   Its key list must equal the keys in the file (no extra identifier-only labels).
   **Complete when:** the backend form shows the same labels and descriptions as
   the Mask original.

5. **Convert the frontend template.** Follow
   [references/mask-export-and-template.md](references/mask-export-and-template.md):
   Mask templates have no `f:layout`, so do not add the project's Default layout
   if the output must stay identical; map `data.tx_mask_<field>` to
   `data.<field>`; use `{file.publicUrl}` instead of hard-coded
   `/fileadmin{file.identifier}`; check Link fields with `{item.<link>.url}`
   (the value is a `TypolinkParameter` object and always truthy).
   **Complete when:** the rendered HTML matches the original element's markup
   (compare with `curl` of both pages).

6. **Extract and encapsulate the original CSS.** Follow
   [references/css-extraction.md](references/css-extraction.md): download the
   old page's own stylesheets, collect every rule that reaches the element
   (own classes, generic classes, element selectors, media queries), check the
   target project for collisions, then rename to unique BEM classes
   (`ce-<name>`, `ce-<name>__item`, …), scope all rules and expose tweakable
   values as custom properties named by function. Include it with
   `<f:asset.css identifier="<name>" href="{cb:assetPath()}/frontend.css" useNonce="1"/>`.
   **Complete when:** `assets/frontend.css` contains only scoped rules and the
   element renders like the original.

7. **Test against the original over many viewports and modernise.** Run
   [scripts/media-coverage.mjs](scripts/media-coverage.mjs) on old and new
   (24 widths from 320 to 3000 px plus a 400 px high viewport) and compare
   screenshots. Fix what the original only got right by accident (typically
   width/height breakpoint juggling that works only for one image ratio) with
   modern CSS such as `object-fit: cover`. Details and the temporary test
   record SQL: [references/testing.md](references/testing.md).
   **Complete when:** no `GAP` lines remain, and every visible deviation from the
   original is deliberate and listed for the user.

8. **Create the icon.** Replace `assets/icon.svg` with a 24×24 SVG in the style
   of the base extension's icons that depicts the element's layout (e.g. two
   tiles, play symbol, button outlines) with colours readable on light and dark
   backgrounds.
   **Complete when:** the icon shows in the new-content wizard and page module.

9. **Build the backend preview.** Follow
   [references/backend-preview.md](references/backend-preview.md): mini-stage
   per item (image or first video frame, same overlay, logo, button text),
   meta line (type badge, file name, link target as page title and tree path),
   hidden-state and editor warnings, styles in `assets/backend-preview.css`
   based on `--typo3-*` tokens (start from
   [templates/backend-preview.css](templates/backend-preview.css)). For link
   targets add [templates/LinkTargetViewHelper.php](templates/LinkTargetViewHelper.php)
   and [templates/Services.yaml](templates/Services.yaml) to the site package.
   Screenshot light and dark with
   [scripts/backend-preview-shot.mjs](scripts/backend-preview-shot.mjs).
   **Complete when:** both screenshots render without Fluid errors and all
   warnings appear for deliberately broken test items.

10. **Clean up and hand over.** Delete temporary content records, file
    references, the temporary backend user and its sessions; flush caches;
    leave records the user created untouched. Summarise for the user: what
    matches the original, every deliberate deviation, open points (e.g. a
    missing web font) and that nothing is committed. Offer, do not perform, a
    data migration of existing Mask records.
    **Complete when:** `git status` shows only the intended files and the
    temporary records are gone.

## Safety

- Database writes are limited to temporary test records and a temporary admin
  in the local DDEV database; announce them, use distinctive values, and
  delete them (by uid) afterwards. Never touch records you did not create.
- Never run tests or writes against production or the old live site; the old
  site is only read (`curl`, Playwright screenshots).
- Composer changes, data migrations of existing Mask content, deleting the
  Mask source files and commits need explicit approval.
- Do not edit the base extension (`vendor/…`); override or encapsulate instead.

## References

- [references/mask-export-and-template.md](references/mask-export-and-template.md) — reading the Mask export, config.yaml mapping, labels, template conversion.
- [references/css-extraction.md](references/css-extraction.md) — finding, collecting and encapsulating the original CSS.
- [references/backend-preview.md](references/backend-preview.md) — preview template, dark/light tokens, link target ViewHelper.
- [references/testing.md](references/testing.md) — temporary records, viewport coverage, backend screenshots, clean-up.
- [references/sources.md](references/sources.md) — evidence log.
- [scripts/media-coverage.mjs](scripts/media-coverage.mjs), [scripts/backend-preview-shot.mjs](scripts/backend-preview-shot.mjs) — Playwright helpers.
- [templates/backend-preview.css](templates/backend-preview.css), [templates/LinkTargetViewHelper.php](templates/LinkTargetViewHelper.php), [templates/Services.yaml](templates/Services.yaml) — files to copy into the project.

## Related skills

- `typo3-content-blocks` — field syntax, generator, lint, Content Blocks troubleshooting.
- `typo3-mask-to-content-blocks` — tool-based bulk migration inside a running v13 instance; its field mapping table is reused here.
- `typo3-playwright-workflow` — broader frontend verification and VRT in DDEV.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

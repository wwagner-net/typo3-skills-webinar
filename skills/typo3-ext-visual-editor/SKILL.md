---
name: typo3-ext-visual-editor
description: "Integrate EXT:visual_editor (friendsoftypo3/visual-editor, ext key visual_editor) into a TYPO3 v14 site package so editors can edit content in place in the backend module Content > Edit (web_edit): readiness check for PAGEVIEW and backend layout column identifiers, f:render.contentArea, f:render.text in Content Block and custom Fluid templates including Collection items, f:mark.contentArea for b13/container columns, consent banner and tracking in edit mode, orphaned CTypes, and visitor-identical verification. Use when the user wants the visual editor, frontend editing, in-place or WYSIWYG editing for editors, asks about f:render.text, f:mark.contentArea, ve-content-area, ?editMode=1, 'Backend login required' (401), or sees 'No TCA schema exists for the name \"tt_content.<ctype>\"' in the editor. Do not use for a full site package modernisation (Site Sets, menus) — use typo3-site-sets or typo3-sitepackage — nor for TYPO3 v13 projects or for RTE configuration (typo3-rte-ckeditor)."
license: CC-BY-4.0
compatibility: Verified with friendsoftypo3/visual-editor 1.10.3 on TYPO3 14.3.7, friendsoftypo3/content-blocks 2.4, b13/container 4, PHP 8.5, DDEV. Verification uses Node.js with Playwright.
---

# TYPO3 Visual Editor Integration

This skill makes an existing TYPO3 v14 site editable with EXT:visual_editor without changing what
visitors see. It owns the readiness check, the template changes (`f:render.text`,
`f:mark.contentArea`), the edit-mode specific fixes and the verification inside the editor. The
installed package in `vendor/friendsoftypo3/visual-editor/` (README, `Classes/ViewHelpers/`) is the
source of truth, then this skill. Migrating a site package to PAGEVIEW, Site Sets or Fluid menus is
handed off.

## Workflow

1. **Check readiness (read-only).** The editor only offers content areas that PAGEVIEW exposes as
   `{content.<identifier>}`:
   - `ddev composer show typo3/cms-core` is ≥ 14.3 (the package requires `^14.3.0` on v14).
   - `page.10 = PAGEVIEW` (not `FLUIDTEMPLATE`), templates in `Pages/<LayoutName>.html`.
   - Every backend layout column has an `identifier` (columns without one only trigger a
     deprecation now and become mandatory in v15). Database backend layouts are better moved to
     page TSconfig; layout key `default` maps to `Pages/Default.html`.
   - Content areas render with `<f:render.contentArea contentArea="{content.main}"/>`, not
     `styles.content.get` / `lib.dynamicContent`. Former `slide = -1` becomes `slideMode = slide`
     on the column.
   - Partials that render areas receive `content` explicitly (`arguments="{content: content}"`).
   - Every content area is the only child of its own parent element: in the browser the editor
     replaces the parent with the area and pulls in all siblings. Areas that share a parent (e.g.
     emotion and main directly in `div#page`) get an edit-mode-only wrapper (`<f:editMode>`).
   Snippets: [references/template-integration.md](references/template-integration.md#readiness).
   If PAGEVIEW or identifiers are missing, propose that migration first (hand off for Site Sets and
   menus) and stop here until it is done.
   **Complete when:** every page layout column has an identifier and is rendered via
   `f:render.contentArea`, or the missing pieces are listed for the user.

2. **Capture a visitor baseline.** Before touching templates, take screenshots and normalised HTML
   of reference pages covering every custom content element, container and language, and verify
   that a second run shows no difference. Flush caches first and block third-party embeds.
   See [references/verification.md](references/verification.md).
   **Complete when:** two baseline runs are identical.

3. **Install the extension (approval required).**

   ```bash
   ddev composer require "friendsoftypo3/visual-editor:^1.10"
   ddev typo3 extension:setup
   ddev typo3 cache:flush
   ```

   Only `friendsoftypo3/visual-editor` may change in `composer.lock`; avoid `-W`. No Site Set is
   needed: the extension loads its TypoScript globally via `addTypoScriptSetup`.
   **Complete when:** the lockfile diff shows only the new package and the visitor comparison
   still has no difference.

4. **Make text fields editable.** Replace every editor-visible text output in own templates with
   `{record -> f:render.text(field: '<field>')}`; for Content Blocks the record is `{data}`, for
   Collection items the loop variable. Keep conditions on the raw value. Rich text and
   `f:format.nl2br` wrappers are replaced by the same call, because `f:render.text` already applies
   `lib.parseFunc_RTE` to RTE fields and `nl2br` to plain textareas. Leave technical fields
   (anchor ids, embed code, CSS classes, values used in attributes) unchanged. Elements using the
   core `Default` layout get an editable header only if they have a `record` variable
   (`record-transformation` data processor). Patterns and the field inventory script:
   [references/template-integration.md](references/template-integration.md#text-fields).
   **Complete when:** every visitor-visible text field of own content elements uses
   `f:render.text` and the visitor comparison shows no difference.

5. **Mark container columns.** For each column loop of own b13/container templates:

   ```html
   <f:mark.contentArea colPos="10" txContainerParent="{data.uid}">
       <f:for each="{children_10}" as="child">
           <f:format.raw>{child.renderedContent}</f:format.raw>
       </f:for>
   </f:mark.contentArea>
   ```

   `f:mark.contentArea` comes from the extension (registered in the `f:` namespace), returns its
   content unchanged outside edit mode and needs the container record uid as `txContainerParent`.
   **Complete when:** every own container template marks its columns and visitors see no
   difference.

6. **Fix edit-mode blockers.** Check every page in the editor; a single element with a CType that
   has no TCA anymore makes the whole page fail. Leave the consent banner and tracking out of the
   edit view. If nothing is editable although the `ve-*` markup is present, check whether
   `customElements.get('ve-editable-text')` is defined in the frame and look for
   `reading 'languageId'` (inline `veInfo` loaded after the async module; move it to the head).
   Drop links around `f:image` in edit mode, otherwise a click on the image navigates instead of
   opening the image editor. Details, queries and a repeatable cleanup wizard pattern:
   [references/pitfalls.md](references/pitfalls.md).
   **Complete when:** all reference pages open in the editor without HTTP 500 and the consent
   banner does not cover the page.

7. **Verify inside the editor.** Log in with a temporary local admin, open
   `/typo3/module/web/edit?id=<uid>` per reference page and run
   [scripts/editor-probe.mjs](scripts/editor-probe.mjs) to count `ve-content-area`,
   `ve-content-element`, `ve-editable-text` and `ve-editable-rich-text` per field. Edit one plain
   text and one rich text, save, check the database, then restore from a row backup. Remove the
   temporary admin afterwards. See [references/verification.md](references/verification.md#editor).
   **Complete when:** every intended field and area appears in the probe, a save reaches the
   database, the browser console has no errors and the test data is restored.

8. **Document.** Record the template convention (`f:render.text`, `f:mark.contentArea`) and the
   edit-mode rules in the project documentation (CLAUDE.md or README), including that editor groups
   need access to the module `web_edit`.
   **Complete when:** the project documentation names the conventions and the module.

## Safety

- Composer changes, upgrade wizards, deleting content records, creating backend users and edits
  inside the editor need the user's explicit approval; do them in the local DDEV project only.
- Back up any record before an edit test (`mysqldump ... --where='uid=…'`) and restore it after.
- Never disable the consent manager for visitors: the edit-mode condition must require a logged-in
  backend user.
- Do not run comparisons right after opening the page module or the editor without flushing caches
  (see pitfalls: Yoast preview in the page cache).
- No production deployment, no push, no pull request without the user asking for it.

## References

- [references/template-integration.md](references/template-integration.md) — readiness snippets,
  `f:render.text` patterns, Collections, merged variants, containers, images, `f:editMode`.
- [references/pitfalls.md](references/pitfalls.md) — orphaned CTypes, consent and tracking, Yoast
  cache, 401 for anonymous requests, partial arguments, nested areas with inherited content.
- [references/verification.md](references/verification.md) — visitor baseline and comparison,
  editor probe, edit-and-restore test, Playwright notes for the backend.
- [scripts/editor-probe.mjs](scripts/editor-probe.mjs) — counts editing markup per page in the
  editor iframe.
- [references/sources.md](references/sources.md) — evidence log.

## Related skills

- `typo3-site-sets` — move TypoScript to Site Sets before or alongside the PAGEVIEW migration.
- `typo3-sitepackage` — general site package structure.
- `typo3-menu-dataprocessor` — replace HMENU/TMENU when moving to PAGEVIEW.
- `typo3-content-blocks` — Content Block definitions and templates.
- `typo3-ext-container` — container registration and templates.
- `typo3-typoscript-conditions` — condition syntax for the edit-mode rules.
- `typo3-playwright-ddev` / `typo3-playwright-workflow` — Playwright setup and visual checks.
- `typo3-rte-ckeditor` — RTE presets and styles (the editor uses frontend CSS, not `contentsCss`).

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

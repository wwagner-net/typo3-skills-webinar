# Sources

Verified: 2026-10-09 against friendsoftypo3/visual-editor 1.10.3 on TYPO3 14.3.7, content-blocks 2.4,
b13/container 4 (DDEV copy of a customer site, modernisation branch)
Practical test: passed on 2026-10-09 (customer site: integration, editor probe on 7 pages, edit and
save of a text and a rich-text field, visitor comparison on 23 pages)

| Claim / section | Source |
|---|---|
| Package requires TYPO3 `^13.4.22 \|\| ^14.3.0`, PHP 8.2–8.5, cms-rte-ckeditor | vendor/friendsoftypo3/visual-editor/composer.json; `composer show -a` (1.10.3 latest) |
| ViewHelpers registered in `f:` namespace; TypoScript via `addTypoScriptSetup`; `editMode` excluded from cHash | vendor/friendsoftypo3/visual-editor/ext_localconf.php |
| TypoScript: `wrapContentElementsWithVeWrapper`, `config.linkVars = editMode(1)` | vendor/friendsoftypo3/visual-editor/Configuration/TypoScript/setup.typoscript |
| Module `web_edit`, path `/module/web/edit`, `access: user` | vendor/friendsoftypo3/visual-editor/Configuration/Backend/Modules.php |
| Edit mode = query param `editMode` + backend user | Classes/Service/EditModeService.php `isEditMode()` |
| Anonymous edit-mode request → HTTP 401 "Backend login required" | Classes/Middleware/EditModeMiddleware.php line 72; observed with curl |
| `f:mark.contentArea` arguments `colPos`, `txContainerParent`; returns children unchanged outside edit mode | Classes/ViewHelpers/Mark/ContentAreaViewHelper.php |
| `f:image` override adds `data-veedit` in edit mode | Classes/ViewHelpers/ImageViewHelper.php |
| `f:editMode` condition ViewHelper | Classes/ViewHelpers/EditModeViewHelper.php |
| Autosave only with EXT:workspaces | Classes/Backend/Controller/PageEditController.php `makeAutoSaveButton()`; README "For editors" |
| Template integration (`f:render.text`, `record-transformation`, Fluid components, `f:render.contentArea` needs PAGEVIEW + identifier `main`) | vendor/friendsoftypo3/visual-editor/README.md "Template Integration" |
| Known limitations (recordAs, headless, cross-domain), multi-domain login, rich text styling from frontend CSS, links: Ctrl/Cmd+click | README.md "Known limitations", "Multi Site/Domain Setup", "Rich Text Styling", "For editors" |
| Core `f:render.text`: input → htmlspecialchars, textarea → nl2br(htmlspecialchars), RTE → f:format.html | vendor/typo3/cms-fluid/Classes/ViewHelpers/Render/TextViewHelper.php |
| `f:render.contentArea`, `recordAs` | vendor/typo3/cms-fluid/Classes/ViewHelpers/Render/ContentAreaViewHelper.php |
| Column identifier optional now, mandatory in v15 (deprecation) | vendor/typo3/cms-frontend/Classes/Content/ContentAreaResolver.php line 69 |
| `slideMode` values slide/collect/collectReverse | vendor/typo3/cms-core/Classes/Page/ContentSlideMode.php |
| PAGEVIEW paths `Pages/`, `Layouts/`, `Partials/`; variables site/language/page/settings/content | vendor/typo3/cms-frontend/Classes/ContentObject/PageViewContentObject.php |
| `ContentBlockData` implements `RecordInterface` | vendor/friendsoftypo3/content-blocks/Classes/DataProcessing/ContentBlockData.php |
| FSC header partial uses `{record -> f:render.text(field: 'header', optional: true)}` | vendor/typo3/cms-fluid-styled-content/Resources/Private/Partials/Header/All.fluid.html |
| Orphaned `powermail_pi1` elements crash the editor (500, missing TCA schema); visible ones show the core error box to visitors | practical test on the customer site, 2026-10-09 |
| Consent banner covers the editor; condition with `backend.user.isLoggedIn` + `editMode` | practical test on the customer site, 2026-10-09 |
| Yoast preview render pollutes the page cache after opening the page module | practical test on the customer site, 2026-10-08 |
| Partials without arguments render nothing from page variables | practical test on the customer site, 2026-10-08 |
| Nested areas in editor DOM for inherited emotion content; editing still works | practical test on the customer site, 2026-10-09 (unverified cause) |
| Playwright: iframes, `domcontentloaded`, toolbar web components, "Save N changes" label | practical test on the customer site, 2026-10-09 |
| `veInfo` inline script at body end vs. async module in head → race, fixed with BeforeJavaScriptsRenderingEvent | Classes/Service/EditModeService.php `init()`; Resources/Public/JavaScript/Shared/iframe-messaging.js; practical test 2026-10-09 |
| Area replaces its parent and absorbs siblings; element absorbs its single child | Resources/Public/JavaScript/Frontend/components/ve-content-area.js, ve-content-element.js; practical test 2026-10-09 |
| Image click handler (preventDefault, contextual record edit trigger); link around image left the editor | Resources/Public/JavaScript/Frontend/initialize-image-handling.js; user report and practical test 2026-10-09 |
| Empty typolink parameter renders content without link | vendor/typo3/cms-fluid/Classes/ViewHelpers/Link/TypolinkViewHelper.php |
| CSS order when moving inline styles; Fluid expression left unrendered in inline script after re-indenting | practical test on the customer site, 2026-10-09 (markup cleanup) |
| VRT stabilisation (blocking embeds, lazy loading, EXT:form honeypot) | practical test on the customer site, 2026-10-08/09 |

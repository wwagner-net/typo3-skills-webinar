# Sources

Verified: 2026-10-01 against friendsoftypo3/content-blocks 2.4.10 on TYPO3 14.3.7 in a local DDEV project; source element from a Mask 8.1.0 export of a separate TYPO3 v12 site
Practical test: passed on 2026-10-01 (full rebuild of a two-tile Mask header element, shown here as `headertwo` → `acme/headertwo`: frontend, CSS, icon, backend preview light/dark, viewport tests). Project, vendor and package names in this skill are neutral placeholders.

Official documentation:

- Content Blocks: <https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/>
  (YAML reference, field types `Collection`, `File`, `Link`; templating; backend preview)
- Content Blocks Mask migration guide: <https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Migrations/Mask/Index.html>
- TYPO3 Core API, link handling (`LinkService`, `TypolinkParameter`): <https://docs.typo3.org/m/typo3/reference-coreapi/main/en-us/>
- Playwright `chromium.launch({ channel: 'chrome' })`: <https://playwright.dev/docs/browsers>

| Claim / section | Source |
|---|---|
| Mask export structure (`tables.tt_content.elements`, `tca`, `--inlinetable--`, `inlineParent`, `order`, `allowedFileExtensions`) | a Mask 8.1.0 element export (JSON) from a TYPO3 v12 project |
| Mask templates render without a layout wrapper | rendered HTML of the old site (`curl`) compared with the template, which has no `f:layout` |
| `make:content-block` options and follow-up commands | output of `ddev typo3 make:content-block` in the test project |
| Collection with `prefixFields: false` creates table `<identifier>` with `foreign_table_parent_uid` | `show columns from headertwo_items` after `extension:setup` |
| Collection `ctrl.label` defaults to the first text field | TCA dump via bootstrap script (`label: headertwo_linktext`) |
| Collection child label keys `<collection>.<field>.label`, items from index 0 | `ddev typo3 content-blocks:language:generate acme/headertwo --print`; backend form check |
| `content-blocks:generate:backend-preview`, `content-blocks:language:generate` exist | `ddev typo3 list content-blocks` (2.4.10) |
| Link field value is `TypolinkParameter` with public `url`; printing it throws | vendor/typo3/cms-core/Classes/LinkHandling/TypolinkParameter.php; exception "Object of class …TypolinkParameter could not be converted to string" in the page module |
| `f:link.typolink` accepts the object; empty content renders page title | frontend output `<a href="/kontakt" class="ce-headertwo__link">Kontakt</a>` |
| Content Blocks does not load preview CSS automatically; `f:asset.css` in preview works | vendor/friendsoftypo3/content-blocks/Classes/Backend/Preview/PageLayout.php (only checks template); existing project previews using `f:asset.css`; screenshots |
| Backend colour scheme via `[data-color-scheme=dark/light]` and `--typo3-*` tokens | vendor/typo3/cms-backend/Resources/Public/Css/backend.css |
| Backend img rules need two-class specificity in previews | screenshot before/after in the test project |
| `SystemProperties::isDisabled()` for hidden items | vendor/typo3/cms-core/Classes/Domain/Record/SystemProperties.php |
| `LinkService` types and page keys (`pageuid`, `fragment`) | vendor/typo3/cms-core/Classes/LinkHandling/LinkService.php, PageLinkHandler.php |
| `BackendUtility::getRecordPath()` signature and output | vendor/typo3/cms-backend/Classes/Utility/BackendUtility.php; preview output `/Home/Onlineshop/` |
| Plain `43` link values resolve as page links | migrated test record with a numeric link value |
| Page module renders inside an iframe | Playwright test (locator only found in a child frame) |
| Bundled Playwright browser missing, `channel: 'chrome'` works; `networkidle` times out on the frontend | test runs in the session |
| Generic class names collide with a base theme (`.header-image`, `.video-bg`, `ul li`) | grep over the target project's base theme stylesheet |
| Breakpoint width/height sizing leaves gaps with landscape media; `object-fit: cover` fixes all 24 tested widths | media-coverage measurements old vs new; screenshots |
| Original `li img` rule also hit the logo; `max-height: 440px` stacking cut off the second tile | analysis of the old site's own stylesheets |
| Workflow: rebuild, extract CSS, test, modernise, preview, icon | practical rebuild project (2026-10) |

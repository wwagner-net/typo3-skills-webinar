# Backend Preview

## What helps editors

Per item a card with:

- a mini stage: image (`f:image` with `maxWidth`) or the first video frame
  (`<video src="{file.publicUrl}#t=1" preload="metadata" muted playsinline>`),
  the same darkening overlay as in the frontend (so logo contrast can be
  judged), the logo and the button text;
- a meta block: badge "1. Video" / "2. Bild", file name, link target as page
  title plus tree path (see below), badge "Versteckt" for hidden items;
- warnings for typical mistakes:
  - fewer items than required (`{data.<collection> -> f:count()}`);
  - "use video" checked but the file is not `mp4`, and the reverse;
  - link set but link text empty: in the frontend the page title or URL appears instead;
  - link target missing (deleted page).

Hidden items: `{item.systemProperties.disabled}` (`SystemProperties::isDisabled()`).

## Template skeleton

```html
<html xmlns:f="http://typo3.org/ns/TYPO3/CMS/Fluid/ViewHelpers"
      xmlns:cb="http://typo3.org/ns/TYPO3/CMS/ContentBlocks/ViewHelpers"
      xmlns:sp="http://typo3.org/ns/Vendor/SitePackage/ViewHelpers"
      data-namespace-typo3-fluid="true">
<f:layout name="Preview"/>
<f:section name="Content">
    <f:asset.css identifier="content-block-vendor-name-be" href="{cb:assetPath()}/backend-preview.css"/>
    <div class="cb-name-preview">
        <div class="cb-name-preview__grid">
            <f:for each="{data.items}" as="item" iteration="i">
                <f:variable name="linkTarget" value="{sp:backend.linkTarget(parameter: item.link)}"/>
                <div class="cb-name-preview__item{f:if(condition: item.systemProperties.disabled, then: ' cb-name-preview__item--hidden')}">
                    …
                    <f:if condition="{linkTarget}">
                        <f:then>
                            Link: {linkTarget.label}{f:if(condition: linkTarget.anchor, then: ' #{linkTarget.anchor}')}
                            <f:if condition="{linkTarget.path}"><span>{linkTarget.path}</span></f:if>
                            <f:if condition="{linkTarget.missing}"><div class="cb-name-preview__warning">Das Link-Ziel existiert nicht (mehr).</div></f:if>
                        </f:then>
                        <f:else><div class="cb-name-preview__hint">Kein Link gesetzt</div></f:else>
                    </f:if>
                </div>
            </f:for>
        </div>
    </div>
</f:section>
</html>
```

- Content Blocks does not load preview CSS automatically; include it with
  `f:asset.css` as shown (works in the page module).
- `content-blocks:generate:backend-preview` exists in Content Blocks 2.4 to
  regenerate a starting point.

## Dark and light mode

The TYPO3 v14 backend switches `color-scheme` via `[data-color-scheme=dark|light]`
and exposes design tokens that change with it. Build all colours from them,
with `light-dark()` only as fallback; start from
[../templates/backend-preview.css](../templates/backend-preview.css):

| Purpose | Token |
|---|---|
| text | `--typo3-text-color-base` |
| secondary text | `--typo3-text-color-variant` |
| borders | `--typo3-component-border-color` |
| card background | `--typo3-surface-container-low` |
| radius | `--typo3-component-border-radius` |
| warnings | `--typo3-state-warning-color`, `--typo3-state-warning-bg` |

Badges: plain `class="badge"` / `badge badge-warning` use the backend styles.
Backend image rules beat a single class; use two classes
(`.cb-name-preview .cb-name-preview__media`) for `height: 100%` / `object-fit`.

## Link target: page title and tree path

Raw values look like `t3://page?uid=43` or, for migrated data, just `43`.
Resolve them with a small ViewHelper in the site package:

1. Copy [../templates/LinkTargetViewHelper.php](../templates/LinkTargetViewHelper.php)
   to `Classes/ViewHelpers/Backend/LinkTargetViewHelper.php` and replace the
   namespace `Vendor\SitePackage` with the package's PSR-4 namespace.
2. If the package has no `Configuration/Services.yaml`, add
   [../templates/Services.yaml](../templates/Services.yaml) (same namespace
   replacement). The ViewHelper uses constructor injection of `LinkService`.
3. If `Classes/` is new, check the PSR-4 entry in the package's `composer.json`
   and run `ddev composer dump-autoload`.
4. Use it: `{sp:backend.linkTarget(parameter: item.link)}` returns
   `type`, `label`, `path`, `anchor`, `missing`, or `null` for an empty link.

It uses `LinkService::resolve()` and, for pages,
`BackendUtility::getRecordPath($uid, $GLOBALS['BE_USER']->getPagePermsClause(1), 0)`,
so the path respects the editor's page permissions. URLs, e-mail, telephone,
file, folder and record links get a readable label too.

# Pitfalls

## Nothing is editable although the editing markup is present

Symptom: `ve-editable-text` etc. are in the HTML, but clicking does nothing; in the editor frame
`customElements.get('ve-editable-text')` is `undefined`, and the console shows
`TypeError: Cannot read properties of undefined (reading 'languageId')` from
`Shared/iframe-messaging.js` / `local-stores.js`.

Cause (visual-editor 1.10.3): the configuration `window.veInfo` is added with
`AssetCollector::addInlineJavaScript('veLangInfo', …)` without priority, so it is rendered at the
end of the body, while `@typo3/visual-editor/Frontend/index` is rendered in the head as
`<script type="module" async>`. When the module is cached it can run before `veInfo` exists. It
depends on timing, so it may work for a while and then stop.

Fix in the site package: move the inline script to the priority (head) assets.

```php
#[AsEventListener(identifier: 'my-sitepackage/visual-editor-info-in-head')]
final class VisualEditorInfoInHead
{
    public function __invoke(BeforeJavaScriptsRenderingEvent $event): void
    {
        if (!$event->isInline() || !$event->isPriority()) {
            return;
        }
        $assetCollector = $event->getAssetCollector();
        $script = $assetCollector->getInlineJavaScripts(false)['veLangInfo'] ?? null;
        if ($script === null) {
            return;
        }
        $assetCollector->addInlineJavaScript('veLangInfo', $script['source'], $script['attributes'] ?? [], ['priority' => true]);
    }
}
```

The inline script only exists in edit mode, so visitors are unaffected. Worth reporting upstream.
(`console.warn is not a function` errors in the same console come from embedded Google Maps and are
unrelated.)

## Content areas swallow the page in the editor

`ve-content-area` replaces its parent element (copies its attributes, moves all siblings into
itself) — see `Frontend/components/ve-content-area.js`. If several areas or other markup share
the parent, the first area absorbs everything: following areas end up nested, one may disappear,
and the console warns `Parent element cannot be <ve-content-area>`. Give each area its own parent,
in edit mode only if visitor markup must not change:

```html
<f:section name="Area"><f:editMode><f:then><div><f:render.contentArea contentArea="{area}" /></div></f:then><f:else><f:render.contentArea contentArea="{area}" /></f:else></f:editMode></f:section>
```

`ve-content-element` does the same with its single child element; elements whose output has no
element, several top-level elements or a top-level `<style>`/`<script>` cannot be framed (warning
`Expected exactly one child element`). Wrap their output in one root element.

When fixing such elements:
- Moving an inline `<style>` block into a stylesheet changes the cascade: the block used to come
  after all head stylesheets (and after external CSS loaded next to it). Keep the order, e.g. load
  external CSS and the moved rules with `f:asset.css` in the original sequence (AssetCollector
  stylesheets render after `page.includeCSS`), then compare screenshots.
- Do not leave Fluid expressions inside inline `<script>`; after re-indenting a template, Fluid
  left `{data.field}` unrendered in a script. Pass values via `data-*` attributes and read them in
  JavaScript.
- Elements that loop over a file field and render one block per file get several roots when the
  field holds more than one reference. Hidden file references count in the editor (hidden records
  are shown by default), so an element can look fine to visitors and still appear repeated in the
  editor.

## A click on an image leaves the editor

Editable images (`f:image` with `data-veedit`) inside `<a href>` navigate when clicked, and a plain
`href="/"` loses `?editMode=1`, so the editor shows a non-editable page. Remove the link in edit
mode only:

```html
<a title="Home"{f:editMode(else: ' href="/"') -> f:format.raw()}>…<f:image …/>…</a>
<f:link.typolink parameter="{f:editMode(else: file.link)}">…</f:link.typolink>
```

An empty typolink parameter renders the content without `<a>`.

## A page fails in the editor with HTTP 500: "No TCA schema exists for the name tt_content.<ctype>"

Cause: a content element whose CType has no TCA anymore, usually a leftover of a removed extension
(e.g. `powermail_pi1`). The editor also loads hidden elements, so hidden leftovers break it too.
Visitors do not get a 500: hidden ones render nothing, visible ones render the core's yellow
"Content Element with uid … has no rendering definition!" box.

Find them (compare with the CTypes registered in TCA):

```bash
ddev mysql -N -e "select CType, count(*) from tt_content where deleted=0 group by CType"
ddev mysql -N -e "select uid, pid, hidden from tt_content where deleted=0 and CType='powermail_pi1'"
```

Fix with the user's approval: a repeatable upgrade wizard that soft-deletes such records only
while the old extension is not loaded, so it runs unattended on every deployment and can be undone
with `deleted=0`:

```php
#[UpgradeWizard('mySitepackageRemoveOrphanedPowermailElements')]
final class RemoveOrphanedPowermailElementsUpdate implements UpgradeWizardInterface, ChattyInterface, RepeatableInterface
{
    public function updateNecessary(): bool
    {
        return !ExtensionManagementUtility::isLoaded('powermail') && $this->findUids() !== [];
    }
    // executeUpdate(): UPDATE tt_content SET deleted = 1 WHERE uid IN (...)
    // findUids(): SELECT uid FROM tt_content WHERE CType = 'powermail_pi1' AND deleted = 0 (restrictions removed)
}
```

The site package needs `Configuration/Services.yaml` with autowiring for its `Classes/` so the
attribute is picked up. Removing visible leftovers changes visitor output (the error box
disappears); state that as an accepted difference.

## The consent banner covers the page in the editor

The editor shows the frontend, including the consent manager. Leave it and the tracking scripts
out in edit mode, but only for logged-in backend users:

```typoscript
[backend.user.isLoggedIn && request && traverse(request.getQueryParams(), 'editMode') == 1]
    page.headTag = <head>
    page.headerData.20 >
    page.headerData.25 >
[end]
```

Adapt the keys to where the project injects the consent script and the tracking snippets. Dropping
the tracking is required: without the consent manager it would track editors without consent.

## Anonymous request with ?editMode=1 returns 401 "Backend login required"

Expected. The extension's frontend middleware answers anonymous edit-mode requests with an HTTP
401 page, so a visitor cannot use `editMode` to get a page without consent manager. Tests that
count scripts on `?editMode=1` without a backend session therefore see none at all.

## Visual comparison suddenly shows hidden pages or a Yoast meta tag

Opening the page module (Yoast SEO preview) renders the frontend for a backend user; that render can
land in the page cache and is then served to visitors, including hidden pages in menus and
`<meta name="x-yoast-title-config">`. Flush caches before every comparison run, especially after
working in the backend.

## Partials suddenly render more

Partials only receive what is passed. Do not switch calls to `arguments="{_all}"` during the
PAGEVIEW migration; pass `content` (or menus) explicitly.

## Editable text inside links and buttons

Left click starts editing; Ctrl/Cmd + click or middle click opens the link (extension README).
Mention this to editors when buttons or teaser links contain editable labels.

## Autosave is missing

Autosave needs EXT:workspaces (the module only offers it when the package is active); otherwise
editors save with the save button ("Save N changes").

## Several domains

Editors must be logged in on every domain separately, or use EXT:multisite_belogin (README).

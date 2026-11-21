# Custom design and template overrides

## Identify the four rendering surfaces

| Surface | Inspected upstream files | Owning configuration |
| --- | --- | --- |
| Site page composition | `Templates/Page/BlogList.html`, `Templates/Page/BlogPost.html` | The site's page renderer and template selection |
| Blog plugin output | `Templates/Post/*`, `Templates/Comment/*`, `Partials/*` | `plugin.tx_blog.view.*RootPaths` |
| Widget wrapper/items | `Layouts/Widget.html`, `Templates/Widget/*` | The blog view roots used by native widget plugins |
| Generated comment fields | `Partials/Comments/Form/Local.html` calls Form Framework | Form prototype rendering options plus `CommentFormFactory` |

All paths above are relative to `EXT:blog/Resources/Private/`. Inspect installed
files first: changing blog view roots alone does not select a new site page
layout, and changing the comment wrapper does not restyle generated field markup.

## Translate the design into project components

Identify the existing page container, heading scale, post cards, metadata,
badges, avatars, image treatment, widget panels, buttons, inputs, and focus/error
states. Reuse their tokens/classes and responsive rules. Decide which optional
components are requested and their order before changing templates. Inherit the
site's typography and spacing rather than adding a parallel Bootstrap theme.

Use the project's SCSS/CSS/Tailwind pipeline. If utility classes live in copied
Fluid files, ensure the compiler scans those directories and does not discard
needed classes. Avoid dynamic class generation the compiler cannot detect.

## Override only the needed files

An illustrative site-package layout is:

```text
Resources/Private/
  Templates/Page/BlogList.html
  Templates/Page/BlogPost.html
  Blog/Templates/Post/Sidebar.html
  Blog/Templates/Widget/Tags.html
  Blog/Layouts/Widget.html
  Blog/Partials/Comments/Comment.html
```

`Blog/` is a local convention, not an extension requirement. Preserve paths
relative to the corresponding upstream root. Add a free higher-priority key to
the effective roots; `100` below is illustrative, so inspect existing keys:

```typoscript
plugin.tx_blog.view {
    templateRootPaths.100 = EXT:site_package/Resources/Private/Blog/Templates/
    partialRootPaths.100 = EXT:site_package/Resources/Private/Blog/Partials/
    layoutRootPaths.100 = EXT:site_package/Resources/Private/Blog/Layouts/
}
```

Replace `site_package` with the real extension key. Retain the shipped fallback
roots and load overrides after the blog setup. The singular keys such as
`plugin.tx_blog.view.templateRootPath` are shipped site settings/constants that
populate root arrays; do not confuse those with the plural TypoScript arrays.

The inspected integration setup changes `page.10.templateName` to `BlogList` or
`BlogPost` using `isBlogPage()`/`isBlogPost()` and adds page fallback roots. Verify
this in the installed release: older releases use different expression syntax.
If the project actually uses `page.10`, add the corresponding page template root
there, for example `page.10.templateRootPaths.100 = .../Templates/Page/`.
Resolve its Layout/section names against the site's existing layout.

If the project uses another object, PAGEVIEW, or an existing layout selector,
adapt selection at that real renderer using its version-supported API. Do not
create a second `page.10` or replace the whole PAGE just to fit the example.
The installed integration's assumptions must be reconciled explicitly.

## Keep functional markup intact

- Plugin templates typically use `Content`; the shipped page examples use
  `Main` with layout `Default`. Match the actual caller's section contract.
- Preserve blog link/URI ViewHelpers, locale keys, metadata, image/FAL handling,
  pagination, RSS links and active states while replacing visual wrappers.
- Keep `id="comments"`, per-comment `comment-{uid}` anchors, form IDs, and any
  JS/data hooks used by the installed extension or the site.
- Preserve explicit partial arguments and controller-assigned variables. Do not
  assume blog `{post}` variables are available in the outer site page template.
- Escape user text. Never apply raw HTML formatting to names or comments just
  to reproduce a mockup.
- Check `page.includeCSSLibs.blogFrontend` and bundled JS. If replacing bundled
  styling, remove only the verified asset entry after providing needed styles;
  do not clear global CSS/JS objects or assume every bundled script is cosmetic.

Compare real desktop and mobile renders with the reference. Check text wrapping,
images, empty states, widget order, focus visibility, form errors, contrast, and
horizontal overflow. A successful asset build cannot establish design fidelity.

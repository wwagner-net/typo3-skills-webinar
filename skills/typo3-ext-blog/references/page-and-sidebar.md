# Page composition and sidebar widgets

## Choose region ownership

Default to a dedicated blog list template and a dedicated blog post template.
Reuse the site's global header/footer. Put reusable post header, body, metadata,
authors, discussion, form, and related posts in the post template. Put navigation
widgets in an `aside`, collapsing beneath the article on narrow screens. If the
user wants the current post's discussion in the sidebar, render it there once,
retaining post context and accessible reading order.

If editors need individual sidebar content, expose a real backend-layout column
and render that column with the site's existing content renderer. Decide whether
it replaces or supplements the automatic sidebar, and handle inheritance
explicitly. Avoid both automatic and editorial insertion of the same component.

## Render native plugins from a page template

The inspected extension provides this bridge for synthetic `tt_content` data.
This is a minimal example for a page template section, not a complete site shell:

```html
{namespace blogvh=T3G\AgencyPack\Blog\ViewHelpers}
<f:section name="BlogPlugin">
    {blogvh:data.contentListOptions(listType: pluginType)}
    <f:cObject typoscriptObjectPath="tt_content"
        data="{contentObjectData}" table="tt_content" />
</f:section>
```

Call the section, for example, inside the site's existing sidebar region:

```html
<f:render section="BlogPlugin" arguments="{pluginType: 'blog_sidebar'}" />
```

Check `ContentListOptionsViewHelper`, plugin registration, and the shipped page
templates in the installed version before using the bridge. Although its argument
is named `listType`, the inspected revision builds records with `CType` and system
field defaults, not the older `CType=list`/`list_type` representation. Do not
handcraft an incomplete fake row or mechanically rename the helper argument.
Use the shipped helper so UID, current page, language, and required fields follow
the extension's implementation. Legacy releases may need their own shipped
rendering path. Do not replace this with guessed Extbase USER objects.

The post page should render these native components as requested:

| Plugin identifier | Role |
| --- | --- |
| `blog_header` | Current post's header |
| `blog_footer` | Post metadata/footer |
| `blog_authors` | Current post's authors |
| `blog_comments` | Current post's approved discussion |
| `blog_commentform` | Current post's native submission/closed state |
| `blog_relatedposts` | Related posts on a post page |
| `blog_sidebar` | Configurable shared sidebar |

Render the body using the site's established content-column renderer exactly
once between header and footer. `lib.dynamicContent` in documentation is an
example dependency, not a universal core object: inspect its existence, column
argument and content source before using it. Keep related/post-specific plugins
off overview pages. Add no nested `main` if the global shell already owns it.

## Configure the native sidebar

`Templates/Post/Sidebar.html` iterates `settings.sidebarWidgets`, whose values
are TypoScript object paths, rendering each via `f:cObject`. Prefer changing
this list over querying records in Fluid or writing another PHP controller.

The following **TypoScript setup** selects tags, three recent posts, and recent
comments using names verified in the inspected revision:

```typoscript
plugin.tx_blog.settings {
    sidebarWidgets >
    sidebarWidgets {
        10 = tt_content.blog_tagwidget.20
        20 = tt_content.blog_recentpostswidget.20
        30 = tt_content.blog_commentswidget.20
    }
    widgets.tags {
        limit = 20
        minSize = 100
        maxSize = 160
    }
    widgets.recentposts.limit = 3
    widgets.comments.limit = 5
}
```

Verify these object paths in effective TypoScript. The `>` reset intentionally
removes the shipped selection, so preserve other configured widgets if the task
only asks to append or reorder one. Additional shipped paths are
`tt_content.blog_categorywidget.20`, `tt_content.blog_archivewidget.20`, and
`tt_content.blog_feedwidget.20`. Do not use a standalone Latest Posts plugin's
`settings.latestPosts.limit` to configure the RecentPosts widget; they are separate.

These are runtime setup overrides. To expose scalar values through site settings
instead, use the keys declared by the installed set and confirm their mapping;
`sidebarWidgets` is not automatically an arbitrary declared YAML site setting.
For fixed regions, render a verified widget object path directly rather than
rendering the entire sidebar several times.

## Preserve each widget's data contract

- `Widget/Tags.html`: `{tags}` items include `uid`, `tagObject`, `cnt`, and
  percentage `size`; `{currentTag}` marks the filter. Preserve the tag ViewHelper
  and pass its expected tag object. Equal min/max sizes yield uniform badges;
  use a bounded range for a cloud. Inline font sizes may require adaptation to
  the site's CSP; do not weaken CSP solely to style the cloud.
- `Widget/RecentPosts.html`: `{posts}` with the blog post link ViewHelper.
- `Widget/Comments.html`: `{comments}`, linking to the comment's post and
  `comment-{uid}` anchor. These are recent-comment excerpts across the scoped
  blog, not the current post's full discussion or a submission form.
- `Widget/Categories.html`, `Widget/Archive.html`, `Widget/Feed.html`: preserve
  their installed link helpers, active/filter states, and feed behavior.

Check data scope in multiple blogs/sites. For recent comments the inspected
`widgets.comments.blogSetup` is derived from the blog storage setting; inspect
its repository filtering before changing it. In the inspected repository,
`getPostPidsByRootPid()` selects Blog Post pages that are **direct children** of
that configured page; `findActiveComments()` only adds the PID constraint when
that selection is non-empty. A wrong parent can therefore leave the query
unscoped instead of returning zero results. Do not assume the metadata folder
is the correct post parent or that nested posts are covered. Verify or override
`widgets.comments.blogSetup` for the real post tree and test an empty blog too.
If configuration cannot represent the tree safely, document the limitation and
use an installed-version-supported customization; do not silently query across
sites or patch vendor code. Missing or unexpected rows need scope/moderation
diagnosis before presentation changes.

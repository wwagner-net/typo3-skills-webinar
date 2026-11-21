# Verification and troubleshooting

## Finish with evidence

Use the target project's existing checks and commands. Typical operations are
its asset build, TYPO3 configuration/lint checks, cache flush and browser tests.
Use `ddev` wrappers only when that project does. Do not assume a particular
Fluid lint command exists: inspect available tooling. Avoid adding brittle tests
that merely assert the presence of the copied markup.

Record the URL, language, viewport, expected components, and observation for
changed page types. Use an approved local/staging environment for data mutations.

| Check | Acceptance criterion |
| --- | --- |
| Overview and filters | Expected posts and pagination; category/tag/author/archive links reach the intended pages |
| Post shell | Content elements appear once; correct heading, metadata, authors and requested related posts |
| Sidebar | Correct order, limits, counts, active states, links and empty states |
| Comments | Recent comments and current-post discussion have the intended scope; anchors resolve |
| Form | Native fields, labels, errors, moderation feedback and redirect survive styling |
| Visibility | Hidden/deleted/future posts and unapproved comments do not leak through customization |
| Languages/sites | Current-post context and widget/filter links stay within the intended blog and language |
| Design | Desktop/mobile comparison shows correct spacing, typography, imagery and stacking; no overflow |
| Accessibility | One main landmark, labelled aside, sensible headings, keyboard focus, usable controls |
| Regression | Existing global shell, unrelated pages/forms, metadata, feeds and asset behavior remain functional |

Use short representative datasets: zero/many tags, long title/comment text,
missing images/avatar, no comments, a closed post, pending/approved comments,
and multiple language/site contexts where present. Capture screenshots when
visual changes are requested and the project's browser workflow supports them.

## Diagnose by layer

| Symptom | Inspect first |
| --- | --- |
| Post shows content but no sidebar | Actual page-template selection, integration include order, BlogPost override and region rendering |
| Override has no effect | Effective roots, file's relative controller/action path, higher priority entries, relevant cache |
| Page layout changes but widget styles do not | Blog view roots versus page roots, `Layouts/Widget.html`, asset build/content scanning |
| Sidebar repeats all widgets | Entire `blog_sidebar` rendered per region rather than individual widget paths |
| Tag cloud has uniform sizes | `widgets.tags.minSize`/`maxSize`, usage distribution, template consuming `tag.size` |
| Tags/author links reach wrong page | Semantic `tagUid`/`authorUid` mapping, routes, site scope |
| Recent-post limit ignored | `widgets.recentposts.limit` versus separate `latestPosts.limit`; effective setup overrides |
| Form absent but discussion visible | Global `comments.active`, post `commentsActive`, current post context, chosen form partial |
| Recent comments empty or wrong blog | Approval status, `widgets.comments.blogSetup`, storage mapping and installed repository filter |
| Form wrapper styled but fields unchanged | Form factory/prototype rendering options rather than blog view roots |
| Fake-record render errors after upgrade | Installed helper and CType migration/system field defaults; remove hand-built rows |
| Content renderer missing | Documentation's `lib.dynamicContent` dependency versus actual site column renderer |

Keep the final handoff concrete: changed files, effective configuration, editor
steps, rendered checks, and any untested runtime behavior. Do not call installation,
submission, or visual fidelity verified solely because skill validators pass.

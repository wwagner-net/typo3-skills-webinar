# Comments and native form customization

## Separate the three requirements

| Requirement | Native component | What it does |
| --- | --- | --- |
| Recent activity in sidebar | CommentsWidget, `Templates/Widget/Comments.html` | Short approved-comment excerpts linked to their post anchors |
| Discussion for this article | `blog_comments`, `Templates/Comment/Comments.html` | Current post's comment list |
| Submit to this article | `blog_commentform`, `Templates/Comment/Form.html` | Native form, closed state, or configured third-party form |

Implement each requested component explicitly. Adding a recent-comments widget
does not add discussion or a submission form. Moving discussion into an aside
requires the same current-post request context as below-article rendering.

## Check configuration and state first

Inspect effective `plugin.tx_blog.settings.comments` and the current post:

- `active`: global switch. The post's `commentsActive` controls whether a new
  comment form or closed message appears; existing discussion can remain.
- `moderation`: in the inspected revision, `0` approves immediately, `1` queues
  all submissions, `2` moderates until an approved comment exists for the same
  email. Preserve the project's policy; an email match is not authentication.
- `respectPostLanguageId`: controls language filtering of post comments; verify
  the installed repository's handling of translated and all-language comments.
- `disqus.enable` and `.shortname`: selects the existing third-party alternative.
  Do not enable it to solve a native-template problem.
- `google_recaptcha.*`: optional CAPTCHA configuration. Confirm both keys and
  enabled state if the project uses it; store secrets in the project's supported
  secret mechanism and never include them in examples, public markup, or logs.
- Notification settings: check author/admin processors and configured mail
  transport before submitting a test. A submission may send email.

Use the installed comment controller, service and repository as the authority
for approval, visibility, storage and filtering. Do not bypass approval with
custom queries or render pending comments in a recent-activity widget. Native
comments are stored on post pages in the inspected source, so a blanket
`storagePid` query against the metadata folder is incorrect.

## Preserve the generated Form Framework workflow

The inspected `Partials/Comments/Form/Local.html` renders flash messages and
calls `formvh:render` with factory class
`T3G\AgencyPack\Blog\Domain\Factory\CommentFormFactory`. Inspect this chain
before changing form markup. It is not an arbitrary Extbase form whose fields
can be replaced with plain HTML or a guessed `Comment::create` controller action.

The inspected factory builds the form programmatically, selects the `standard`
prototype, declares name/email/comment validators (and optional URL/CAPTCHA),
adds `CommentFormFinisher`, and then adds a redirect back to the current page.
It also adds a blog Form partial fallback under
`EXT:blog/Resources/Private/Partials/Form/`.

For visual changes:

1. Style the wrapper, heading and messages in blog view overrides.
2. Inspect generated field markup and existing project Form styling. Prefer
   scoped CSS for `.postcommentsform` when it satisfies the design.
3. If field markup must change, use the installed Form Framework's supported
   prototype rendering options and site-package form template/partial paths.
   Verify precedence against the factory-added fallback. Global changes to the
   `standard` prototype can affect other forms; isolate them or verify those
   forms as well. Do not assume a YAML form definition or alternate prototype
   exists when this factory hardcodes `standard`.
4. Preserve render-generated names, hidden state, request/validation handling,
   required fields, error output, finishers, redirect and flash-message queue.
   Functional changes require an installed-version-supported extension point;
   do not patch the factory in `vendor/` for CSS work.

Retain `id="comments"` and per-comment `comment-{uid}` anchors so widget and
metadata links still land correctly. Keep form label associations, visible
errors, keyboard access, translated strings, and closed/no-comments messages.
Do not output email addresses or raw user HTML in public comment templates.

## Verify submission in an approved environment

Check required/invalid values, successful submission, queued/pending feedback,
approval and publication, return URL, and refresh behavior. Verify the result
belongs to the current post/language and that pending data stays absent from
public lists/widgets. Recheck with comments closed on one post and globally
disabled. Confirm cache invalidation updates both the post and recent-comments
widget. If publication or mail effects are outside the task's authorization,
finish static/template work and report that submission testing remains pending.

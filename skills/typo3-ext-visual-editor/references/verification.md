# Verification

## Visitor baseline and comparison

Goal: prove that visitors see the same page before and after each step.

- Reference pages: every custom content element, every container type, both languages, a page
  inheriting emotion/footer content, a form page, the 404 page, `/sitemap.xml`.
- Capture per page: raw HTML, normalised HTML, full-page screenshot (Playwright, 1280 px wide,
  `reducedMotion: 'reduce'`, animations disabled via injected CSS).
- Block third-party requests (consent manager, Google Tag Manager/Analytics, YouTube, Vimeo, maps,
  external widgets): they load with varying timing and produce false pixel differences.
- Lazy-loaded images: scroll through the page in steps and wait until `document.images` are
  `complete` before the screenshot; otherwise long pages differ between runs.
- Normalise before diffing: collapse whitespace between tags, mask asset cache busters
  (`?<10 digits>`), mask EXT:form `__trustedProperties`/`__state` values and remove the EXT:form
  honeypot field (random name and position per cache build).
- Flush caches before each run (`ddev typo3 cache:flush`).
- A baseline is valid only if two consecutive runs report no difference. Keep it outside the
  repository or in a git-ignored folder (e.g. `var/vrt/`).

Variant-heavy templates: switch one test record through every variant value, flushing the page
cache in between, and diff the normalised output of old and new template per variant:

```bash
for v in 1 2 3 4 5 6; do
  ddev mysql -e "update tt_content set my_variant='$v' where uid=<test uid>"
  ddev typo3 cache:flush -g pages
  curl -sk https://<project>.ddev.site/<page> > out/var$v.html
done
ddev mysql -e "update tt_content set my_variant='<original>' where uid=<test uid>"
```

## Editor

Temporary local admin (approval required, delete afterwards):

```bash
ddev exec vendor/bin/typo3 backend:user:create -u vrt_tmp_admin -p "<random>" -a -n
# afterwards
ddev mysql -e "delete from be_sessions where ses_userid=(select uid from be_users where username='vrt_tmp_admin'); delete from be_users where username='vrt_tmp_admin';"
```

Probe: `node scripts/editor-probe.mjs <outDir> <pageUid,...>` with `TYPO3_BASE`, `TYPO3_BE_USER`,
`TYPO3_BE_PASSWORD` set. It opens `/typo3/module/web/edit?id=<uid>`, finds the iframe whose URL
contains `editMode`, and prints counts of `ve-*` elements and editable fields plus console errors.
Expected: one `ve-content-area` per page layout column plus one per marked container column; every
intended field name appears in `fieldCounts`; no console errors.

Edit-and-restore test:

1. Back up the record: `ddev exec "mysqldump -udb -pdb db tt_content --where='uid=<uid>' --no-create-info --skip-extended-insert" > backup.sql`.
2. In the editor click a `ve-editable-text` / `ve-editable-rich-text`, type, save. The save button
   reads "Save N changes" once something changed.
3. Check the database value.
4. Restore: `sed 's/^INSERT INTO/REPLACE INTO/' backup.sql | ddev mysql`, then flush caches.

## Playwright notes for the backend

- Wait for `domcontentloaded` (not `networkidle` or always `load`): the backend keeps connections
  open.
- The module content and the page preview live in iframes; select frames by URL
  (`/module/web/…` for module content, `editMode` for the page).
- The editor's toolbar buttons are web components; locating them by role or `button:has-text()`
  may fail. Clicking by position after a screenshot works as a fallback.
- `End` inside an editable text does not reliably move the caret to the end of the text; check the
  saved value rather than assuming where the typed text landed.
- Opening the page module triggers a Yoast preview render that can pollute the page cache; flush
  caches before visitor comparisons.

# Testing

All tests run against the local DDEV project. The old site is only read.
Temporary data gets distinctive values and is deleted by uid afterwards.

## Temporary test element

Pick a test page (e.g. a "Elemente" page) and existing files from `sys_file`:

```bash
ddev mysql -N -e "select uid,title from pages where deleted=0 and hidden=0 limit 10;
  select uid,identifier from sys_file where extension in ('jpg','png','mp4','svg') and missing=0 limit 10;"
```

Insert element, collection rows and file references (collection table and
`foreign_table_parent_uid` as created with `prefixFields: false`):

```bash
ddev mysql -N -e "
insert into tt_content (pid,CType,colPos,sorting,headertwo_items,frame_class,layout) values (8,'acme_headertwo',0,1,2,'default',0);
set @c=last_insert_id();
insert into headertwo_items (pid,foreign_table_parent_uid,sorting,auswahlimgvideo,headertwo_img,headertwo_logoone,headertwo_linktext,headertwo_link)
  values (8,@c,1,1,1,1,'Zum Restaurant','t3://page?uid=10'),(8,@c,2,0,1,1,'','t3://page?uid=99999');
set @i1=(select min(uid) from headertwo_items where foreign_table_parent_uid=@c); set @i2=@i1+1;
insert into sys_file_reference (pid,uid_local,uid_foreign,tablenames,fieldname,sorting_foreign)
  values (8,55,@i1,'headertwo_items','headertwo_img',1),(8,11,@i1,'headertwo_items','headertwo_logoone',1),
         (8,26,@i2,'headertwo_items','headertwo_img',1);
select @c;"
ddev typo3 cache:flush
```

Make test items cover the edge cases: video and image, landscape media, an
empty link text, a missing page, a URL link, a page link with `#c<uid>` anchor.

Clean-up (replace 634 with the printed uid):

```bash
ddev mysql -N -e "
delete r from sys_file_reference r join headertwo_items i on r.uid_foreign=i.uid and r.tablenames='headertwo_items' where i.foreign_table_parent_uid=634;
delete from headertwo_items where foreign_table_parent_uid=634; delete from tt_content where uid=634;"
```

Before deleting, list all rows of the collection table: rows belonging to
elements the user created (other parent uids) must stay.

## Frontend markup check

```bash
curl -sk https://<new-site>/<test-page> | grep -oE '<a [^>]*ce-<name>__link[^>]*>[^<]*</a>'
```

## Viewport coverage, old vs new

`<skill-dir>` is the folder of this skill (e.g. `~/.claude/skills/typo3-mask-element-rebuild`);
`<old-site>`/`<new-site>` are the hostnames of your old and new installation.
Install Playwright once in the scratchpad (`npm i playwright`) and use the
installed Chrome (`channel: 'chrome'`), because the bundled browser revision is
often not downloaded. Use `waitUntil: 'load'`; autoplay videos keep TYPO3
frontends from reaching `networkidle`.

```bash
cp <skill-dir>/scripts/media-coverage.mjs <scratchpad>/
cd <scratchpad>
OLD_URL=https://<old-site>/ OLD_TILE='.header-image-two li' OLD_MEDIA='video, img:not(.headertwologo)' OLD_WRAPPER='.header-image-video-two' \
NEW_URL=https://<new-site>/ NEW_TILE='.ce-headertwo__item' NEW_MEDIA='.ce-headertwo__video, .ce-headertwo__image' NEW_WRAPPER='.ce-headertwo' \
node media-coverage.mjs
HEIGHT=400 WIDTHS=900,700 ONLY=new … node media-coverage.mjs      # landscape phones
SHOT=1 OUT=. WIDTHS=2200,375 … node media-coverage.mjs             # screenshots to compare
```

Read the screenshots of both sites at the same widths (desktop > 1900 px,
1200, 800, 375) and compare tile height, logo position, overlay and button.
Expect the font of the new site to differ when the old web font is not present.

## Backend preview in light and dark mode

```bash
ddev typo3 backend:user:create --username=cbpreviewtest --password='<random>' --admin --email=test@example.org -n
cp <skill-dir>/scripts/backend-preview-shot.mjs <scratchpad>/
BASE=https://<new-site> BE_USER=cbpreviewtest BE_PASS='<random>' PID=8 PREVIEW='.cb-headertwo-preview' OUT=. \
  node backend-preview-shot.mjs
```

If the script reports "preview not found", the full-page screenshot usually
shows a Fluid exception (e.g. `TypolinkParameter could not be converted to string`).

Remove the user afterwards:

```bash
ddev mysql -N -e "delete from be_sessions where ses_userid=(select uid from be_users where username='cbpreviewtest');
  delete from be_users where username='cbpreviewtest';"
```

## Inspecting generated TCA

There may be no lowlevel module. A throw-away bootstrap script shows the TCA:

```php
<?php // helperscripts/.tca-check.php — delete after use
use TYPO3\CMS\Core\Core\Bootstrap;
use TYPO3\CMS\Core\Core\SystemEnvironmentBuilder;
$classLoader = require __DIR__ . '/../vendor/autoload.php';
SystemEnvironmentBuilder::run(0, SystemEnvironmentBuilder::REQUESTTYPE_CLI);
Bootstrap::init($classLoader);
echo json_encode($GLOBALS['TCA']['headertwo_items']['ctrl'], JSON_PRETTY_PRINT), "\n";
```

```bash
ddev exec php helperscripts/.tca-check.php; rm helperscripts/.tca-check.php
```

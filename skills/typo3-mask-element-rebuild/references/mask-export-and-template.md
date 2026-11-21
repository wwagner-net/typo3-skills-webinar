# Mask Export, config.yaml And Template Conversion

## Reading the Mask JSON export

Structure of a Mask 8.x export (example `headertwo`, abbreviated):

```json
{
  "version": "8.1.0",
  "tables": {
    "tt_content": {
      "elements": {
        "headertwo": {
          "key": "headertwo", "label": "Header 2-Spaltig",
          "columns": ["tx_mask_headertwo_item"], "labels": ["Item"]
        }
      },
      "tca": {
        "tx_mask_headertwo_item": {
          "type": "inline",
          "config": {
            "type": "inline", "foreign_table": "--inlinetable--",
            "minitems": "2", "maxitems": "2",
            "appearance": {"levelLinksPosition": "top", "useSortable": 1}
          }
        }
      }
    },
    "tx_mask_headertwo_item": {
      "tca": {
        "tx_mask_auswahlimgvideo": {
          "type": "check", "label": "Auswahl Bild / Video",
          "description": "Nur bei der Nutzung eines Videos anklicken!",
          "config": {"type": "check", "items": [{"label": "Video nutzen"}]},
          "inlineParent": "tx_mask_headertwo_item", "order": 1
        },
        "tx_mask_headertwo_img": {
          "type": "file", "label": "Bild/Video",
          "allowedFileExtensions": "jpg, mp4, png", "order": 2
        }
      }
    }
  }
}
```

- The element's own fields are listed in `elements.<key>.columns` (labels in `labels`, same index).
- Repeaters are `type: inline` with `foreign_table: --inlinetable--`; their child
  fields live under `tables.<repeater column>.tca`, ordered by `order`.
- `fullKey` is the database column (`tx_mask_…`), `key` the short name.
- `sql` blocks show the column types; useful for the field type decision.

## config.yaml

Example result for `headertwo`:

```yaml
name: acme/headertwo
typeName: acme_headertwo
group: special
prefixFields: false
prefixType: full
basics:
  - TYPO3/Appearance
  - TYPO3/Links
  - TYPO3/Categories
fields:
  - identifier: headertwo_items
    type: Collection
    minitems: 2
    maxitems: 2
    appearance:
      levelLinksPosition: top
      showAllLocalizationLink: true
      showPossibleLocalizationRecords: true
      useSortable: true
    fields:
      - identifier: auswahlimgvideo
        type: Checkbox
        items:
          - label: 'Video nutzen'
      - identifier: headertwo_img
        type: File
        allowed: 'jpg,mp4,png'
      - identifier: headertwo_logoone
        type: File
        allowed: common-image-types
      - identifier: headertwo_linktext
        type: Text
      - identifier: headertwo_link
        type: Link
```

Notes:

- With `prefixFields: false` the collection becomes its own table named after
  the identifier (`headertwo_items`) with a `foreign_table_parent_uid` column.
- Keep field order identical to Mask `order`.
- A Mask file field without `allowedFileExtensions` allows everything; restricting
  a logo field to `common-image-types` is a sensible deviation; mention it.
- The generated collection TCA uses the first text field as `ctrl.label`
  (here `headertwo_linktext`), while Mask showed its first field. Check with a
  TYPO3 bootstrap script if in doubt (see testing.md) and decide with the user.

## labels.xlf

Fields inside a Collection are prefixed with the collection identifier; checkbox
and select items count from 0:

```xml
<trans-unit id="title"><source>Header 2-Spaltig</source></trans-unit>
<trans-unit id="headertwo_items.label"><source>Item</source></trans-unit>
<trans-unit id="headertwo_items.auswahlimgvideo.label"><source>Auswahl Bild / Video</source></trans-unit>
<trans-unit id="headertwo_items.auswahlimgvideo.description"><source>Nur bei der Nutzung eines Videos anklicken!</source></trans-unit>
<trans-unit id="headertwo_items.auswahlimgvideo.items.0.label"><source>Video nutzen</source></trans-unit>
<trans-unit id="headertwo_items.headertwo_img.label"><source>Bild/Video</source></trans-unit>
```

Writing `auswahlimgvideo.label` (without prefix) or `items.1.label` is silently
ignored: the backend then shows the raw identifier. Verify with
`ddev typo3 content-blocks:language:generate <vendor>/<name> --print`: once all
keys are right, its output lists exactly the keys of the file.

## Frontend template conversion

| Mask template | Content Block template |
|---|---|
| no `f:layout` — the output is exactly the template | no layout either, if the output must stay identical; the project's `Default` layout adds its own frame wrapper |
| `{data.tx_mask_headertwo_item}` | `{data.headertwo_items}` |
| `{data_item.tx_mask_headertwo_img}` | `{item.headertwo_img}` (files are resolved automatically) |
| `src="/fileadmin{file.identifier}"` | `src="{file.publicUrl}"` (same output for fileadmin, works for other storages) |
| `<f:if condition="{data_item.tx_mask_headertwo_link}">` | `<f:if condition="{item.headertwo_link.url}">` |
| `<f:link.typolink parameter="{…link}">` | unchanged; the `TypolinkParameter` object is accepted |

- Link fields are `TYPO3\CMS\Core\LinkHandling\TypolinkParameter` objects
  (public properties `url`, `target`, `class`, `title`, …). An object is always
  truthy, so `condition="{item.link}"` renders empty `<a>` tags for items
  without a link, and printing `{item.link}` throws "could not be converted to
  string". Use `.url`.
- `f:link.typolink` with empty content outputs the page title (or URL) as link
  text, as the Mask element did.
- Mask templates sometimes carry invalid markup (e.g. `<li>` directly in a
  `<div>`) and empty `<style>` blocks. Keep markup identical in the first pass;
  fix it together with the CSS encapsulation (step 6), when class names change anyway.
- Frame classes: Mask templates often print `frame-layout-{data.layout}` etc.
  themselves; keep them. Adding `id="c{data.uid}"` restores `#c<uid>` anchors
  that the Mask element lacked.

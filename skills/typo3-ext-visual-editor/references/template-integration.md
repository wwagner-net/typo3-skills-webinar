# Template Integration

## Readiness

Backend layout in page TSconfig (e.g. the site set's `page.tsconfig`), with identifiers and sliding:

```typoscript
mod.web_layout.BackendLayouts {
    default {
        title = Standard layout
        config {
            backend_layout {
                colCount = 1
                rowCount = 3
                rows {
                    1 {
                        columns {
                            1 {
                                name = Emotion
                                colPos = 1
                                identifier = emotion
                                slideMode = slide
                            }
                        }
                    }
                    2 {
                        columns {
                            1 {
                                name = Content
                                colPos = 0
                                identifier = main
                            }
                        }
                    }
                }
            }
        }
    }
}
```

`slideMode` accepts `slide`, `collect`, `collectReverse` (core enum `ContentSlideMode`).

Pages that reference a database backend layout (`backend_layout = '1'`) must be switched to
`pagets__default` (both `backend_layout` and `backend_layout_next_level`); do it with a repeatable
upgrade wizard so deployments apply it unattended.

PAGEVIEW:

```typoscript
page.10 = PAGEVIEW
page.10 {
    paths.100 = EXT:my_sitepackage/Resources/Private/
    dataProcessing.10 = language-menu
    dataProcessing.10.as = languageMenu
}
```

PAGEVIEW resolves `Pages/<Layout>.html`, `Layouts/`, `Partials/` below each path and provides
`site`, `language`, `page`, `settings` and `content` (the content areas).

```html
<f:render.contentArea contentArea="{content.emotion}" />
<f:render.contentArea contentArea="{content.main}" />
<f:render partial="Footer" arguments="{content: content}"/>
```

Pass variables to partials explicitly. Switching a partial call to `{_all}` can change output:
partials that never received variables before suddenly render loops that were empty.

## Text fields

Inventory: list text fields per Content Block and how the template outputs them.

```bash
cd packages/<sitepackage>/ContentBlocks/ContentElements
for b in *; do echo "== $b: $(grep -E '^\s*type:|identifier:|enableRichtext' $b/config.yaml | tr -s ' ' | tr '\n' ' ')"; done
grep -nE '\{data\.[a-z_]+\}' */templates/frontend.html | grep -v 'condition='
```

Replacements (Content Blocks pass `{data}` as `ContentBlockData`, which implements
`RecordInterface`, so no data processor is needed):

| Before | After |
|---|---|
| `<h2>{data.my_title}</h2>` | `<h2>{data -> f:render.text(field: 'my_title')}</h2>` |
| `<f:format.html parseFuncTSPath="lib.parseFunc_RTE">{data.my_rte}</f:format.html>` | `{data -> f:render.text(field: 'my_rte')}` |
| `{item.my_text -> f:format.html()}` (Collection item) | `{item -> f:render.text(field: 'my_text')}` |
| `<f:format.nl2br>{data.my_textarea}</f:format.nl2br>` | `{data -> f:render.text(field: 'my_textarea')}` |
| `<f:if condition="{data.my_title}">` | unchanged (condition on the raw value) |

Why output stays identical: the core `f:render.text` renders input fields with `htmlspecialchars`,
non-RTE textareas with `nl2br(htmlspecialchars())` and RTE fields through `f:format.html`, whose
default parseFunc path is `lib.parseFunc_RTE`. A rich-text field that used a different
`parseFuncTSPath` is not a 1:1 replacement — compare before switching.

A Perl one-liner that only touches the listed fields and skips conditions:

```bash
FIELDS='my_title|my_rte|my_textarea'
perl -pi -e "s#<f:format\.html parseFuncTSPath=\"lib\.parseFunc_RTE\">\{data\.($FIELDS)\}</f:format\.html>#{data -> f:render.text(field: '\$1')}#g; s#<f:format\.nl2br>\{data\.($FIELDS)\}</f:format\.nl2br>#{data -> f:render.text(field: '\$1')}#g; s#(?<!condition=\")\{data\.($FIELDS)\}#{data -> f:render.text(field: '\$1')}#g" my-block/templates/frontend.html
```

Leave plain: fields used only in attributes, ids, CSS classes, embed/iframe code, link targets.

Headers rendered by the fluid_styled_content `Default` layout use
`{record -> f:render.text(field: 'header', optional: true)}`; a Content Block with that layout needs
`dataProcessing.<n> = record-transformation` on its `tt_content.<ctype>` to provide `record`.

Fluid components: render the text outside and pass it in; declare the argument as
`string|Stringable` (README of the extension).

### Templates with many copied variants

If a template repeats the same markup per variant (`f:switch` with near-identical cases), merge it
before adding `f:render.text`, otherwise every field exists several times:

```html
<f:switch expression="{data.my_variant}">
    <f:case value="1"><f:variable name="layout" value="{known: 1, grayBg: 0, imageCol: 'col-md-5', textCol: 'col-md-7'}"/></f:case>
    <f:case value="2"><f:variable name="layout" value="{known: 1, grayBg: 1, imageCol: 'col-md-6', textCol: 'col-md-6'}"/></f:case>
    <f:defaultCase><f:variable name="layout" value="{known: 0}"/></f:defaultCase>
</f:switch>
<f:if condition="{layout.known}"> … one markup block using {layout.*} … </f:if>
```

Verify every variant, including unused ones, by switching one test record through all values and
comparing the normalised output (see verification).

## Containers

See SKILL.md step 5. Containers that use the extension's default rendering (no own template) are
not marked by this skill; give them an own template if editors must edit inside them.

## Images

The extension overrides `f:image`: in edit mode rendered images get a `data-veedit` attribute and
can be edited. Images output as CSS backgrounds (`style="background-image:url(…)"`) or through
hand-built URLs are not editable; convert them to `f:image` / `f:uri.image` if needed.

## Edit-mode specific markup

`<f:editMode>` is a condition ViewHelper of the extension:
`<header class="{f:editMode(then: 'edit-mode')}">`. Use it for editor-only hints, not for visitor
markup.

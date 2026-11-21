# TYPO3 Content Blocks Patterns

This reference captures practical patterns from the official Content Blocks documentation for `friendsoftypo3/content-blocks`.

Official docs:

- Main docs: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/
- Definition: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Definition/Index.html
- Registration: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Registration/Index.html
- Kickstart command: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Commands/Make/Index.html
- Lint command: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Commands/Lint/Index.html
- JSON Schema: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/JsonSchema/Index.html
- Templating: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Templating/Index.html
- Container Integration: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Guides/ContainerIntegration/Index.html
- Nested Content Elements: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/API/NestedContentElements/Index.html
- Known Problems: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/KnownProblems/Index.html

## Minimal Content Element

```yaml
name: vendor/teaser
group: default
labelField: header
fields:
  - identifier: header
    useExistingField: true
  - identifier: text
    type: Textarea
```

Expected path:

```text
EXT:site_package/ContentBlocks/ContentElements/teaser/config.yaml
```

The `name` must be unique in the installation. It follows a Composer-like `vendor/package` shape and is used when Content Blocks generates field names, table names, and type identifiers.

## Common Content Element Root Options

- `description`: Editor-facing description. Prefer `language/labels.xlf` for translated projects.
- `group`: Backend wizard and selector group. TYPO3 core groups include `default`, `menu`, `special`, `forms`, and `plugins`.
- `typeName`: Explicit content element identifier. If omitted, it is generated from `name`.
- `saveAndClose`: Useful for elements/plugins without configuration.
- `labelField`: Field or fields used as backend record title.
- `fallbackLabelFields`: Fallback fields when a single `labelField` is empty.

## Generator Commands

One-line creation:

```bash
vendor/bin/typo3 make:content-block --content-type="content-element" --vendor="my-vendor" --name="my-name" --title="My Content Element" --extension="my_sitepackage"
```

Interactive creation:

```bash
vendor/bin/typo3 make:content-block
```

Non-Composer fallback:

```bash
typo3/sysext/core/bin/typo3 make:content-block
```

Useful options:

- `--content-type`: `content-element`, `page-type`, or `record-type`.
- `--vendor`: Lowercase vendor name, separated by dashes.
- `--name`: Lowercase Content Block name, separated by dashes.
- `--extension`: Host extension key.
- `--title`: Human-readable title.
- `--type-name`: Custom type name. Required and integer for page types.
- `--skeleton-path`: Project-relative skeleton folder.
- `--config-path`: YAML defaults file, defaulting to `content-blocks.yaml`.

## Skeleton Defaults

Projects can provide a `content-blocks-skeleton` folder at the project root. The generator copies matching content-type skeleton files into new blocks, except `language/labels.xlf` and `config.yaml`, which are generated dynamically.

Example:

```text
content-blocks-skeleton/
  content-element/
    assets/icon.svg
    templates/backend-preview.fluid.html
    templates/frontend.fluid.html
  page-type/
  record-type/
```

Projects can also provide command defaults in `content-blocks.yaml`:

```yaml
vendor: my-vendor
extension: site_package
content-type: content-element
skeleton-path: content-blocks-skeleton
config:
  content-element:
    basics:
      - TYPO3/Appearance
      - TYPO3/Links
    group: default
    prefixFields: true
    prefixType: vendor
```

## Validation And IDE Schemas

The extension ships JSON Schemas under `JsonSchema/`. The integrated lint command validates all loaded Content Blocks:

```bash
vendor/bin/typo3 content-blocks:lint
```

Schema file patterns:

```text
JsonSchema/content-element.schema.json -> **/ContentBlocks/ContentElements/*/config.yaml
JsonSchema/page-type.schema.json      -> **/ContentBlocks/PageTypes/*/config.yaml
JsonSchema/record-type.schema.json    -> **/ContentBlocks/RecordTypes/*/config.yaml
JsonSchema/file-type.schema.json      -> **/ContentBlocks/FileTypes/*/config.yaml
JsonSchema/basic.schema.json          -> **/ContentBlocks/Basics/*.yaml
```

When lint reports a path such as `/fields/3/fields/0`, walk the YAML object by array indexes and keys. Fix the nearest invalid option according to the field type schema.

## Templating Patterns

Content Blocks provides separate frontend and backend preview templates (**MUST be strictly lowercase**):

```text
templates/frontend.html          # or frontend.fluid.html
templates/backend-preview.html   # or backend-preview.fluid.html
```

> **Warning — Strict Lowercase Filename Required:**
> In Content Blocks, template filenames must be all lowercase. Using PascalCase (`Frontend.html`) breaks on Linux/Docker environments because `file_exists()` fails to locate the template, causing `tt_content.<typeName>` TypoScript generation to be skipped (`ERROR: Content Element with uid "..." and type "..." has no rendering definition!`).


Use processed fields on `{data}`:

```html
<h2>{data.header}</h2>
<p>{data.text}</p>
```

Use `rawRecord` only when the database value is needed:

```html
{data.rawRecord.my_vendor_my_field}
```

Relation-like fields are resolved automatically, including `Collection`, `Select`, `Relation`, `File`, `Folder`, `Category`, and `FlexForm`.

```html
<f:for each="{data.cards}" as="card">
    <article>
        <h3>{card.title}</h3>
        <p>{card.text}</p>
    </article>
</f:for>
```

Use local Content Block assets through the Content Blocks ViewHelper:

```html
<f:asset.css identifier="teaserCss" href="{cb:assetPath()}/frontend.css" />
<f:asset.script identifier="teaserJs" src="{cb:assetPath()}/frontend.js" />
```

Use local labels through the Content Blocks language path:

```html
<f:translate key="{cb:languagePath()}:header" />
```

## Troubleshooting Checklist

### Content Block Is Not Registered

- Confirm the extension is loaded and depends on `content_blocks`.
- Confirm path spelling is exactly `ContentBlocks/ContentElements`, `ContentBlocks/PageTypes`, or `ContentBlocks/RecordTypes`.
- Confirm `config.yaml` exists directly inside the block folder.
- Confirm `name` is unique and has the `vendor/name` form.
- Flush system cache.
- Run extension setup/database compare after adding generated fields.
- Check backend user group permissions for generated fields, tables, and CType.

### Backend Shows Identifiers Instead Of Labels

- Add or repair `language/labels.xlf`.
- Use expected keys such as `title`, `description`, and field identifiers.
- In backend contexts where Content Blocks cannot provide central field labels, add a TCA override:

```php
$GLOBALS['TCA']['tt_content']['columns']['my_prefix_my_identifier']['label'] = 'LLL:EXT:my_extension/path/to/locallang.xlf';
```

### Fields Do Not Appear Or Persist

- Re-run system cache flush and extension setup/database compare.
- Check generated field names when `prefixFields` or `prefixType` is enabled.
- Check whether a `Basic` includes fields with prefixes that duplicate columns across many blocks.
- Avoid reusing system fields; only use `useExistingField: true` for sensible reusable fields.

### Template Data Looks Wrong

- Use `{data.identifier}` for processed values.
- Use `{data.rawRecord.column_name}` only for raw database values.
- Do not use `_processed` in Fluid access even if debug output shows processed internals.
- For relation fields, iterate the resolved property on `{data}` before adding custom DataProcessors.

### Row Size Too Large

- Reduce duplicated generated columns.
- Prefer relation-style structures for repeated or large data.
- Review `Basic` usage with field prefixing; shared basics can generate many columns if every included field is prefixed per Content Block.

## Implementation Discipline

- Keep Content Blocks copy-pasteable across projects when possible; avoid hard dependencies on unrelated extension resources.
- Update frontend and backend preview templates together when editor preview matters.
- Use project command wrappers, DDEV, or composer scripts when the repository provides them.
- Verify with `content-blocks:lint` before considering schema work complete.

## Container Integration Patterns (EXT:container / b13/container)

Source: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/Guides/ContainerIntegration/Index.html

Content Blocks and EXT:container can be combined: Content Blocks owns the element definition and frontend template, EXT:container owns the grid configuration and backend preview.

### Step 1 — Content Block config.yaml

```yaml
name: vendor/two-column-container
typeName: vendor_two_columns_container
group: container
saveAndClose: true
fields:
  - identifier: header
    useExistingField: true
```

- `typeName` must match the CType used in the TCA override below.
- `saveAndClose: true` is recommended for containers (no additional config needed).
- Do **not** add `Collection` fields for child columns — EXT:container manages those.

### Step 2 — TCA Override (Direct Assignment, Not Registry)

File: `EXT:site_package/Configuration/TCA/Overrides/tt_content.php`

```php
<?php

use B13\Container\Tca\ContainerConfiguration;

$containerConfiguration = new ContainerConfiguration(
    cType: 'vendor_two_columns_container',
    label: '',       // Leave empty — Content Blocks manages the label
    description: '', // Leave empty — Content Blocks manages the description
    grid: [
        [
            ['name' => 'Left',  'colPos' => 200],
            ['name' => 'Right', 'colPos' => 201],
        ],
    ]
);
$GLOBALS['TCA']['tt_content']['containerConfiguration'][$containerConfiguration->getCType()] = $containerConfiguration->toArray();
```

**Important:** Use direct `$GLOBALS['TCA']` assignment — **not** `Registry::configureContainer()`. The Registry method is for pure EXT:container setups without Content Blocks.

**EXT:container 4.0.0+**: The preview renderer override (`ContainerPreviewRenderer`) is no longer needed; Content Blocks handles it automatically via its own preview mechanism.

### Step 3 — TypoScript Rendering Definition

The Content Block's TypoScript object (`tt_content.vendor_two_columns_container`) is auto-generated. Extend it with a `ContainerProcessor`:

```typoscript
tt_content.vendor_two_columns_container {
    dataProcessing {
        100 = B13\Container\DataProcessing\ContainerProcessor
        100 {
            colPos = 200
            as = children_left
        }
        110 = B13\Container\DataProcessing\ContainerProcessor
        110 {
            colPos = 201
            as = children_right
        }
    }
}
```

Parameter-free form — auto-names variables `children_<colPos>`:

```typoscript
tt_content.vendor_two_columns_container {
    dataProcessing {
        100 = B13\Container\DataProcessing\ContainerProcessor
    }
}
```

#### TYPO3 v14+ — ContentAreaProcessor (recommended for v14)

EXT:container 4.0+ ships `ContentAreaProcessor`, which lazily loads columns and exposes them via the `content` variable:

```typoscript
tt_content.vendor_two_columns_container {
    dataProcessing {
        100 = B13\Container\DataProcessing\ContentAreaProcessor
    }
}
```

Options:
- `contentId` — ID of the container to process (defaults to current element UID).
- `as` — variable name for processed data (defaults to `content`).

### Step 4 — Fluid Template (`templates/frontend.fluid.html`)

**With ContainerProcessor** (children_left / children_right pattern):

```html
<div class="row">
    <div class="col-12 col-md-6">
        <f:for each="{children_left}" as="child">
            <f:format.raw>{child.renderedContent}</f:format.raw>
        </f:for>
    </div>
    <div class="col-12 col-md-6">
        <f:for each="{children_right}" as="child">
            <f:format.raw>{child.renderedContent}</f:format.raw>
        </f:for>
    </div>
</div>
```

**With ContentAreaProcessor** (TYPO3 v14+ / EXT:container 4.0+):

```html
<!-- Render all children in a colPos at once -->
<f:if condition="{content.200}">
    <div class="col-left">{content.200 -> f:render.contentArea()}</div>
</f:if>

<!-- Or iterate records individually -->
<f:if condition="{content.201}">
    <div class="col-right">
        <f:for each="{content.201}" as="record">
            {record -> f:render.record()}
        </f:for>
    </div>
</f:if>
```

### Responsibility Split Summary

| Concern | Owner |
|---|---|
| CType registration | Content Blocks (`config.yaml`, `typeName`) |
| Label / description / icon | Content Blocks (`labels.xlf`, `assets/icon.svg`) |
| Column grid (`colPos`) | EXT:container (TCA `containerConfiguration`) |
| Backend preview renderer | EXT:container ≥ 4.0 (automatic with CB) |
| Frontend Fluid template | Content Blocks (`templates/frontend.fluid.html`) |
| Child element styling fields | Both: TCA columns on `tt_content`, Content Block fields if needed |

## Content Blocks 2.4 Features

Source: https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/ChangeLog/2.4/Index.html — check the installed version before using any of these.

### Hidden Record Types

`hideInUi: true` (Record Types only) hides the Record Type from the backend record overview.

### Identifier Alias

Fields can define an `alias` to use a different name in Fluid templates. The original `identifier` is still used for the database column name.

```yaml
name: example/cta
fields:
  - identifier: header
    alias: title
  - identifier: body_text
    alias: text
```

In Fluid, use the alias:

```html
<h2>{data.title}</h2>
<p>{data.text}</p>
```

Useful when reusing a field with a generic identifier but wanting a semantically clear template variable.

### SelectText Field Type

A select field that stores plain text values. The database column is `varchar(255)`.

```yaml
fields:
  - identifier: layout_variant
    type: SelectText
    items:
      - label: 'Default'
        value: 'default'
      - label: 'Wide'
        value: 'wide'
      - label: 'Narrow'
        value: 'narrow'
```

Use `SelectText` when the selectable options are plain strings and you want a compact database column type.

### Regenerate Templates

```bash
vendor/bin/typo3 content-blocks:generate:frontend vendor/my-block
vendor/bin/typo3 content-blocks:generate:backend-preview vendor/my-block
```

### Site Data In Backend Previews

`backend-preview.fluid.html` has access to `{site}` and `{siteSettings}`:

```html
<f:if condition="{siteSettings.myFeatureFlag}">
    <div class="preview-hint">Feature active on {site.identifier}</div>
</f:if>
```

### Automatic Label Keys

Add to `language/labels.xlf`:

```xml
<!-- placeholder for input fields -->
<trans-unit id="my_field.placeholder">
    <source>Enter a value…</source>
</trans-unit>
<!-- checkboxLabeledToggle states -->
<trans-unit id="my_toggle.labelChecked">
    <source>Enabled</source>
</trans-unit>
<trans-unit id="my_toggle.labelUnchecked">
    <source>Disabled</source>
</trans-unit>
```


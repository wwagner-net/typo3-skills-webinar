# typo3-mask-element-rebuild

## What this skill solves

Rebuilds one TYPO3 Mask content element as a Content Block by hand, from the
Mask JSON export and its Fluid template, so that backend form and frontend
output match the original. It then extracts and encapsulates the original CSS,
creates an icon and an editor-friendly backend preview (light and dark mode,
link targets as page title and tree path), and tests the result against the
original page across many viewport widths.

## Use when

- A Mask element from an old installation (e.g. TYPO3 v12) has to exist as a
  Content Block in a new TYPO3 v14 project.
- The user provides a Mask JSON export and template and a URL of the original.
- The rebuilt element needs the original CSS, a preview or an icon.

Not for bulk migration inside a running v13 instance (`typo3-mask-to-content-blocks`)
or new Content Blocks without a Mask original (`typo3-content-blocks`).

## Expected outputs

- `ContentBlocks/ContentElements/<name>/` with `config.yaml`, `language/labels.xlf`,
  `templates/frontend.fluid.html`, `templates/backend-preview.fluid.html`,
  `assets/frontend.css`, `assets/backend-preview.css`, `assets/icon.svg`.
- Optionally `Classes/ViewHelpers/Backend/LinkTargetViewHelper.php` and
  `Configuration/Services.yaml` in the site package.
- A summary of deliberate deviations from the original and the test results.

## Context requirements

- Composer-based TYPO3 v14 project in DDEV with friendsoftypo3/content-blocks 2.4.
- Access to the old site (DDEV or live) for reading CSS and screenshots.
- Node.js with the `playwright` package and an installed Google Chrome.

## Installation

Copy the folder into your agent's skills directory, e.g. `~/.claude/skills/typo3-mask-element-rebuild/`.

## Example prompts

- "In mask_temp liegt eine JSON-Datei und ein Fluid-Template aus einer v12-Installation. Bau das bitte als Content Block nach."
- "Extrahier das CSS des Original-Elements von der alten Seite und leg es gekapselt im Content Block ab."
- "Mach mir für das Element noch ein Icon und eine Backend-Preview, die Dark- und Light-Mode berücksichtigt."
- "Bei manchen Viewport-Breiten verhält sich das neue Element anders als das Original, teste bitte verschiedene Breiten."

## Validation

- `ddev typo3 content-blocks:lint` shows no error for the block.
- `content-blocks:language:generate --print` lists exactly the keys in `labels.xlf`.
- `scripts/media-coverage.mjs` reports no `GAP` lines.
- `scripts/backend-preview-shot.mjs` produces light and dark screenshots without errors.

## Related skills

- `typo3-content-blocks`
- `typo3-mask-to-content-blocks`
- `typo3-playwright-workflow`

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

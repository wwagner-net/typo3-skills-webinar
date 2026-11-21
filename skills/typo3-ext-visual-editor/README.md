# typo3-ext-visual-editor

Integrates EXT:visual_editor (`friendsoftypo3/visual-editor`) into an existing TYPO3 v14 site
package so editors can edit content in place, while visitors keep seeing exactly the same pages.

## What this skill solves

The visual editor only makes fields and areas editable that templates mark. This skill checks the
prerequisites (PAGEVIEW, backend layout column identifiers, `f:render.contentArea`), switches own
templates to `f:render.text`, marks container columns with `f:mark.contentArea`, fixes edit-mode
blockers (orphaned CTypes, consent banner, tracking) and verifies the result both for visitors and
inside the editor.

## Use when

- A TYPO3 v14 project should get frontend/in-place editing for editors.
- Content Block or custom Fluid templates must become editable in the visual editor.
- The editor fails with `No TCA schema exists for the name "tt_content.<ctype>"`.
- The consent banner covers the page in the editor.

## Expected outputs

- Readiness report (what is missing for the editor) or confirmation.
- Templates using `f:render.text` and `f:mark.contentArea`, with identical visitor output.
- Optional repeatable upgrade wizard for orphaned content elements and an edit-mode TypoScript
  condition.
- Verification results: visitor comparison and editor probe per reference page.

## Context requirements

- TYPO3 14.3 or newer, Composer mode, DDEV.
- Node.js with Playwright for the comparisons and the editor probe.
- Approval for Composer changes, database writes, upgrade wizards and temporary backend users.

## Installation

Copy the whole folder into `~/.claude/skills/typo3-ext-visual-editor/` (personal) or
`.claude/skills/typo3-ext-visual-editor/` in a project.

## Example prompts

- "Integriere den visual_editor in dieses Projekt, damit der Kunde Inhalte direkt auf der Seite bearbeiten kann."
- "Make the texts of our Content Blocks editable in the visual editor without changing the frontend."
- "Im Visual Editor kommt auf der Buchungsseite ein Fehler 500: No TCA schema exists for the name tt_content.powermail_pi1."
- "Das Cookie-Banner verdeckt im Visual Editor die Seite."

## Validation

- `check_integration.py` from `typo3-skill-author` and the upstream `validate-skill.py --strict-portable`.
- Practical test on a customer site (TYPO3 14.3.7, visual-editor 1.10.3), see `references/sources.md`.

## Related skills

- `typo3-site-sets`, `typo3-sitepackage`, `typo3-menu-dataprocessor` — PAGEVIEW/Site Set migration.
- `typo3-content-blocks`, `typo3-ext-container` — element and container definitions.
- `typo3-playwright-ddev`, `typo3-playwright-workflow` — browser checks.

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

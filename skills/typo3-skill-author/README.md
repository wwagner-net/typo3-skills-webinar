# TYPO3 Skill Author

## What this skill solves

Creates new TYPO3 agent skills that look and behave like the upstream TYPO3 skills and contain only verified statements. It adds a TYPO3 layer on top of generic skill writing: scope intake, overlap check, evidence collection, the user's project experience, a practical test in DDEV, and integration into the installed skill set.

## Use when

- A new skill for a TYPO3 extension, core topic, upgrade, migration or TYPO3 tooling is wanted.
- Own project experience should become a reusable skill.
- An existing own TYPO3 skill should be rebuilt to the current conventions.

## Expected outputs

A complete skill folder (SKILL.md, README, evals, openai.yaml, references including the evidence log `sources.md`), both validation reports at zero errors, and a short hand-over naming what was tested in practice.

## Context requirements

Topic and package name, target TYPO3 and extension versions, scope and out-of-scope tasks, two or three typical requests, the intended visibility, and optionally a DDEV project with the package installed.

## Installation

Copy the folder to `~/.claude/skills/typo3-skill-author/` (personal) or `.claude/skills/typo3-skill-author/` inside a project (team).

## Example prompts

- "Erstell mir einen Skill für EXT:powermail."
- "Mach aus meinen Erfahrungen mit Solr in TYPO3 einen Skill."
- "Rebuild my ELTS Renovate skill to the current conventions."

## Validation

Run `scripts/check_integration.py` on the new skill and the upstream `validate-skill.py --strict-portable` from ai-skills-plugin; both must report zero errors.

## Related skills

`typo3-skills-upstream-sync` keeps the upstream skills current; Anthropic's `skill-creator` (optional) runs evals and tunes descriptions.

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

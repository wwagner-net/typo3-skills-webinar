# TYPO3 Skills Upstream Sync

## What this skill solves

Keeps the installed TYPO3 skills in line with the upstream plugins by Sven Kalbhenn without duplicates and without losing deliberate local versions or merged local sections. Earlier decisions are stored in `references/sync-state.json`, so a later sync only asks about what changed.

## Use when

- Upstream published new or updated TYPO3 skills.
- The user wants to know whether the installed TYPO3 skills are current.
- A renamed upstream skill has to be reconciled with a local copy.

Optionally, a scheduled job (cron, GitHub Action, n8n …) can watch upstream and tell you when a sync is due; see SKILL.md.

## Expected outputs

A grouped comparison table, concrete gain/loss summaries for every changed skill, the executed decisions, repaired references in skills and agents, and an updated sync state.

## Context requirements

Network access to GitHub, `~/.claude/skills` under git with a clean status, and the user available to decide on changed skills.

## Installation

Copy the folder to `~/.claude/skills/typo3-skills-upstream-sync/` together with the other TYPO3 skills.

## Example prompts

- "Sven hat seine TYPO3-Skills aktualisiert, bring meine auf den neuesten Stand."
- "Gibt es neue TYPO3-Skills in den Upstream-Repos?"
- "Compare my TYPO3 skills with upstream, but keep my local versions where I chose them."

## Validation

Run `scripts/compare_upstream.py` again after the sync; only recorded local or merged skills may differ, and none may show `changed since sync: yes`.

## Related skills

`typo3-skill-author` creates new TYPO3 skills for gaps found during a sync.

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

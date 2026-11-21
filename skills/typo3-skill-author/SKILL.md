---
name: typo3-skill-author
description: "Create or substantially extend a TYPO3-specific agent skill (an extension such as EXT:news or EXT:powermail, a core topic such as Site Sets or CSP, an upgrade or migration, or TYPO3 tooling such as Renovate or Deployer) that matches the conventions of the installed upstream TYPO3 skills and is backed by verified sources. Use when the user wants a new TYPO3 skill, wants their own TYPO3 knowledge or project experience turned into a skill, or wants an existing own TYPO3 skill rebuilt to the current conventions. Do not use for updating skills from upstream (use typo3-skills-upstream-sync) or for non-TYPO3 skills (use a generic skill-creation tool such as Anthropic's skill-creator)."
license: CC-BY-4.0
compatibility: Works with personal skills in ~/.claude/skills or project skills in .claude/skills (ideally under git); uses python3, git, curl and optionally DDEV for practical tests and the upstream validator from github.com/Starraider/ai-skills-plugin.
---

# TYPO3 Skill Author

Turn a TYPO3 topic into a skill that sits next to the upstream TYPO3 skills
without looking different, and that contains nothing unverified. The
generic mechanics of skill writing (description tuning, eval runs) belong to
a generic tool such as Anthropic's `skill-creator` (optional); this skill adds the TYPO3 layer: scope, evidence, practical
test, conventions and integration into the existing skill set.

Read [references/conventions.md](references/conventions.md) before writing
any file and [references/evidence-sources.md](references/evidence-sources.md)
before researching.

## Workflow

1. **Agree the scope with the user.** Ask, one question at a time when
   answers depend on each other:
   - topic: Packagist name and extension key, or core feature, or upgrade path;
   - TYPO3 versions (and extension versions) the skill must cover;
   - tasks in scope and explicitly out of scope;
   - two or three requests the user would actually type (German is fine);
   - visibility: private, shared with the team inside a project
     (`.claude/skills/`), own public repository, or contribution to the
     upstream TYPO3 plugins by Sven Kalbhenn (ask every time, it changes README
     and installation text);
   - licence and copyright holder (default suggestion: CC BY 4.0 with the
     user's name; for an upstream contribution use the upstream licence);
   - a DDEV project with the package installed for the practical test, or none.
   **Complete when:** scope, versions, visibility, licence and test
   environment are recorded.

2. **Check for existing coverage.** List installed skills
   (`ls ~/.claude/skills` and, inside a project, `ls .claude/skills`) and
   read the descriptions of related ones; check
   the upstream plugins (see `typo3-skills-upstream-sync`) for a skill on the
   same topic. If one exists, propose extending it or a clear boundary instead
   of a second skill. Choose the name from the naming table in the
   conventions.
   **Complete when:** the name is free and the boundary to neighbouring skills
   is stated in one sentence each.

3. **Collect evidence.** Work through the sources in
   [references/evidence-sources.md](references/evidence-sources.md): installed
   code first, then official documentation and changelog, then Packagist/TER
   metadata. Keep a running evidence table (claim → source) that becomes
   `references/sources.md`. Anything that cannot be verified is dropped or
   marked "Unverified — check against the installed version:".
   **Complete when:** every instruction you intend to write has a source row.

4. **Ask for the user's experience.** Ask which pitfalls, project conventions
   and "only works if …" rules they know for this topic, and which mistakes
   they have seen. Record them as user-sourced rows in the evidence table.
   These are usually the most valuable lines of the skill.

5. **Write the skill.** Create the files described in the conventions:
   SKILL.md (workflow with **Complete when:**, Safety, References, Related
   skills, License), `references/` for long material and `sources.md`,
   `README.md`, `agents/openai.yaml`, `evals/evals.json` with at least one
   representative, one edge-case and one near-miss case. Keep concrete
   commands and snippets; do not abstract them away. Write in English like
   the upstream skills, unless the user decides on another language (for
   example German for a team-internal skill).
   **Complete when:** SKILL.md stays under 500 lines and every reference file
   is linked from it.

6. **Test in practice when a DDEV project is available.** Walk through the
   workflow against the project. Read-only steps may run freely; Composer
   changes, database writes, upgrade wizards and file changes in the project
   need the user's approval first. Fix the skill where reality differs, then
   record the result in `sources.md` as `Practical test: passed on …`. Without
   a project write `Practical test: not run (documentation-based only)` and
   say so to the user.

7. **Validate.** Run both checks and fix every error:

   ```bash
   # add --skills-dir .claude/skills when the skill lives in a project
   python3 ~/.claude/skills/typo3-skill-author/scripts/check_integration.py ~/.claude/skills/<name>
   git clone -q --depth 1 https://github.com/Starraider/ai-skills-plugin.git <scratchpad>/ai-skills-plugin
   python3 <scratchpad>/ai-skills-plugin/skills/new-skill/scripts/validate-skill.py ~/.claude/skills/<name> --strict-portable
   ```

   The integration check covers local rules (name, licence, evidence log,
   resolvable skill references, overlaps with installed skills). The upstream
   validator covers structure, README sections, evals and links.
   **Complete when:** both report zero errors; remaining warnings are
   explained to the user.

8. **Test the triggering.** Use `skill-creator` (if installed) to run the evals, or at least
   check the description against the user's example requests and two
   near-miss requests. Adjust the description, not the workflow, when
   triggering is off.

9. **Integrate.** Add the new skill to the `Related skills` of neighbouring
   skills only where it helps and only in own (non-upstream) skills;
   upstream skills are overwritten on the next sync. If the user keeps
   upstream skills current with `typo3-skills-upstream-sync`, add own skills
   to `local_only` in its `references/sync-state.json`.
   **Complete when:** the sync skill will not flag the new skill as an
   orphan.

10. **Hand over.** Summarise for the user what the skill covers, what was
    tested and what is documentation-based only. Commit and push only when
    the user asks, following the commit conventions of the user or project. For an upstream
    contribution prepare the files and a PR description, but let the user
    decide on opening the PR.

## Safety

- Never state an API, option or command in the skill that the evidence table
  does not support.
- Do not modify upstream skills to fit a new skill; describe the boundary in
  the new skill instead.
- Practical tests run in a local DDEV project only; never against production.
- Do not publish or open pull requests without explicit approval.

## References

- [references/conventions.md](references/conventions.md) — naming, layout,
  frontmatter, body shape, evidence log, README, evals, openai.yaml, language.
- [references/evidence-sources.md](references/evidence-sources.md) — ordered
  sources with URL patterns and commands.
- [scripts/check_integration.py](scripts/check_integration.py) — local
  convention and integration check.

## Related skills

- `typo3-skills-upstream-sync` — keeps upstream skills current; lists the
  upstream repositories and own skills.
- `skill-creator` (Anthropic, optional) — generic skill mechanics, eval runs,
  description tuning.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.

# Conventions for TYPO3 Skills

These conventions match the upstream TYPO3 plugins by Sven Kalbhenn
(ai-typo3-integrator-plugin, ai-typo3-extension-developer-plugin,
ai-typo3-migrator-plugin), so own skills sit next to upstream skills without
looking different and can be offered upstream later. Additions that go
beyond upstream are marked **(local rule)**; adopt or drop them as you like.

## Naming

| Kind | Pattern | Examples |
|---|---|---|
| One extension | `typo3-ext-<short-name>` | `typo3-ext-news`, `typo3-ext-container` |
| Core topic or feature | `typo3-<topic>` | `typo3-site-sets`, `typo3-csp`, `typo3-xml-sitemap` |
| Version upgrade | `typo3-v<from>-to-v<to>-upgrade` | `typo3-v13-to-v14-upgrade` |
| Migration between tools | `typo3-<from>-to-<to>` | `typo3-gridelements-to-container`, `typo3-mask-to-content-blocks` |
| Operations / tooling | `typo3-<tool>-<purpose>` | `typo3-deployer-deployment`, `typo3-elts-renovate` |

Lowercase, hyphens only, at most 64 characters. The folder name and the
`name:` field are identical.

## Directory layout

```text
typo3-<name>/
├── SKILL.md              # required, < 500 lines, operational instructions
├── README.md             # required by the upstream validator, for humans
├── agents/openai.yaml    # optional Codex display metadata (keep it, it is cheap)
├── evals/evals.json      # required here: at least representative, edge-case, near-miss
├── references/           # detail loaded on demand; each file linked from SKILL.md
│   └── sources.md        # (local rule) evidence log, see below
├── scripts/              # only when a deterministic check or transformation helps
└── templates/            # only when files are copied into projects
```

## Frontmatter

```yaml
---
name: typo3-ext-example
description: "<What it does>. Use when <concrete triggers: package name, class
  names, config keys, commands, error messages, typical user phrasings>. Do not
  use for <near misses>; use <other skill> instead."
license: CC-BY-4.0
compatibility: Requires TYPO3 v13.4 or v14 with vendor/example <constraint>; <tools such as DDEV/Composer/browser tests>.
---
```

- `description` ≤ 1024 characters, third person, trigger-rich. It decides
  whether the skill is used at all, so include the Packagist name, EXT key,
  important class/config names and error messages users would paste.
- End the description with a near-miss boundary ("Do not use for …").
- `compatibility` ≤ 500 characters and names the verified versions.
- `license:` is required. Upstream uses `CC-BY-4.0`; for own skills choose
  the licence when scoping (CC BY 4.0 is a good default for shared skills).
  Keep the original licence and attribution when you adapt an upstream skill.

## SKILL.md body

Follow the upstream shape:

```markdown
# <Title>

<Two to four sentences: what this skill owns, what the source of truth is
(the installed package in vendor/ beats docs beats memory), and what it hands
off.>

## Workflow

1. **<Step name>.** <What to inspect or do. Name commands exactly.>
   **Complete when:** <observable condition>.
2. ...

## Safety

<Actions that need explicit user approval: Composer changes, database
writes, upgrade wizards, cache flushes on shared systems, production
deployments, deleting files. What never to do.>

## References

- <Markdown link to references/FILE.md> — <when to read it>.

## Related skills

- `typo3-<other>` — <when to hand off>.

## License

This skill is licensed under <licence>. Copyright (c) <year> <your name>.
```

Rules:

- Workflow steps end with **Complete when:** so an agent knows when to stop.
- Every consequential action has an approval boundary in the step or in
  Safety. Analysis and planning stay read-only.
- Concrete beats abstract. Keep exact commands, config keys, file paths, and
  small working snippets; move long examples into `references/`. (Upstream
  sometimes over-abstracts; do not copy that.)
- Every file in `references/` must be linked from SKILL.md (the upstream
  validator enforces this).
- Only reference skills that exist; the integration check verifies it.

## Evidence log — `references/sources.md` **(local rule)**

Every skill carries the list of sources its claims were checked against, so a
later update knows what to re-check:

```markdown
# Sources

Verified: <yyyy-mm-dd> against vendor/example 3.2.1 on TYPO3 14.1.0 (local DDEV test project)
Practical test: passed | not run (documentation-based only)

| Claim / section | Source |
|---|---|
| Plugin registration via … | https://docs.typo3.org/p/vendor/example/main/en-us/… |
| Default TypoScript key … | vendor/vendor/example/Configuration/Sets/Example/setup.typoscript |
| Known pitfall … | user's project experience (<name>, <yyyy-mm>) |
```

A claim without a row here does not go into the skill. Something plausible
but unconfirmed is either dropped or written as
"Unverified — check against the installed version:" in the skill.

## README.md

The upstream validator requires these `##` sections: What this skill solves,
Use when, Expected outputs, Context requirements, Installation, Example
prompts (at least three list items), Validation, Related skills, License.
Use relative links only to files that exist inside the skill; the upstream
READMEs link `../../LICENSE`, which breaks outside a plugin, so write the
licence inline instead.

Installation text for private skills: "Lives in the user's skills directory
(`~/.claude/skills/typo3-<name>/`)." For team skills inside a project:
`.claude/skills/typo3-<name>/`, committed with the project. For public skills add the portable path
`.agents/skills/typo3-<name>/`.

## evals/evals.json

Canonical object format, one line per case is fine:

```json
{"skill_name":"typo3-ext-example","evals":[
  {"id":1,"kind":"representative","prompt":"…","expected_output":"…","files":[],"expectations":["…","…"]},
  {"id":2,"kind":"edge-case","prompt":"…","expected_output":"…","files":[],"expectations":["…"]},
  {"id":3,"kind":"near-miss","prompt":"…","expected_output":"…","files":[],"expectations":["Does not …"]}
]}
```

`kind` is one of representative, edge-case, near-miss, regression; the first
three are mandatory. Expectations are objective and checkable. Write at least
one prompt in German, as the user phrases requests in German.

## agents/openai.yaml

```yaml
interface:
  display_name: "TYPO3 Example"
  short_description: "<one line>"
  default_prompt: "Use $typo3-ext-example to <main task>."
```

## Language

Skill content, README and evals in English like upstream (British spelling),
except example prompts that reproduce how users actually ask, for example in
German. A team-internal skill may be written entirely in German if the user
prefers; then keep it consistent. The conversation follows the user's
language.

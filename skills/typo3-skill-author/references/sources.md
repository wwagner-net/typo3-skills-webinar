# Sources

Verified: 2026-09-25 against the installed upstream TYPO3 skills (integrator 5806621, extension-developer 2171df2, migrator 7d5763d) and ai-skills-plugin new-skill validator
Practical test: passed (upstream validator and integration check run on this skill and on typo3-skills-upstream-sync)

| Claim / section | Source |
|---|---|
| Frontmatter fields, body shape, Complete when, Safety, evals format, openai.yaml | Upstream skills, e.g. typo3-site-sets, typo3-csp, typo3-ext-news (2026-09-24/25) |
| README required sections, ≥3 example prompts, eval kinds, description ≤1024, compatibility ≤500, SKILL.md ≤500 lines, references linked from SKILL.md | ai-skills-plugin `skills/new-skill/scripts/validate-skill.py` |
| URL patterns docs.typo3.org (p/, c/, m/), repo.packagist.org/p2, extensions.typo3.org, get.typo3.org API | HTTP 200 checks on 2026-09-25 (georgringer/news, core changelog 14, reference-coreapi/tca/typoscript) |
| Evidence rules, no training knowledge as proof | Author's review rules from practice |
| Default licence CC BY 4.0, English content, visibility and DDEV project asked per skill | Author decisions, 2026-09-25; generalised for sharing 2026-11-21 |
| Upstream READMEs link ../../LICENSE, which breaks outside the plugin | Upstream validator run on typo3-site-sets, 2026-09-25 |

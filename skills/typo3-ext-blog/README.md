# TYPO3 Blog Extension

This skill helps install and configure `t3g/blog` and adapt its templates to an
existing custom design. It covers the complete blog page: post content, tag
cloud, short recent-post list, comments, comment form, and other sidebar widgets.

## What this skill solves

It brings installation, page composition and extension styling into one workflow
so a custom article page includes working navigation widgets and discussion.
It avoids leaving the blog in the extension's default visual theme or requiring
editors to assemble the same components on every article.

## Use when

- Adding EXT:blog to an existing TYPO3 site or repairing its configuration.
- Matching blog lists, posts, widgets, and comment forms to a site package.
- Extending a post-only page layout with a sidebar and reusable blog components.
- Diagnosing missing widgets, comments, template overrides, or filter links.

This skill does not own `georgringer/news`, blog copywriting, or generic Fluid
work without EXT:blog. The runtime workflow is in [SKILL.md](SKILL.md).

## Expected outputs

- Version-compatible dependency, set/TypoScript, page-ID, and routing changes.
- Site-package Fluid and CSS changes at the correct rendering layer.
- Dedicated list/post layouts and a configurable native sidebar.
- Distinct handling of recent comments, post discussion, and comment submission.
- Frontend verification evidence and any remaining editor/setup steps.

## Context requirements

Provide access to the TYPO3 repository, installed `t3g/blog` source or lockfile,
site package, site configuration, and project commands. For design adaptation,
provide a design reference or identify existing site components to follow.
Known frontend URLs and approved test data enable rendered verification.

Composer/PHP are needed for installation. DDEV, a CSS build, and browser tests
are used only when the target project uses them. This repository contains the
skill, not a running TYPO3 installation.

## Installation

The skill is a portable Agent Skill within `ai-typo3-integrator-plugin` and is
discovered at `skills/typo3-ext-blog/SKILL.md` by compatible plugin clients.
Use the [installation guide of this collection](../../ANLEITUNG.md). Copy the
whole skill directory, including `references/`, when installing it separately.
It needs no client-specific metadata or MCP server. Client installation and
activation have not been tested as part of authoring this skill.

## Example prompts

- "Install t3g/blog in this DDEV project and integrate it with our existing site package."
- "Match the blog list and post templates to our design. Add tags, three recent posts, and recent comments to the sidebar."
- "Our blog post only shows the article. Adapt the page template to include authors, comments, the comment form, related posts, and a mobile-friendly sidebar."
- "Restyle native blog comments and form fields; keep moderation and the submission workflow working."
- "The sidebar works on the main site but links to the wrong tags and comments on our second site. Diagnose the configuration."

## Validation

From the plugin root, with the authoring tools installed:

```bash
/path/to/validate-skill.sh skills/typo3-ext-blog --strict-portable  # upstream maintainer tooling, not shipped here
skills-ref validate skills/typo3-ext-blog
python3 /path/to/validate_agent_plugin.py . --strict  # upstream maintainer tooling, not shipped here
```

[Evaluation scenarios](evals/evals.json) cover setup, design overrides, page
composition, version drift, multi-site scope, comments, and adjacent tasks.
They are a maintainer suite, not evidence of successful model or browser runs.
The [verification guide](references/verification.md) defines checks for a real
TYPO3 project. The [source map](references/sources.md) records the inspected
upstream revision; installed-version inspection is always required.

## Related skills

- `typo3-sitepackage`: owning site-package files and page rendering.
- `typo3-fluid-patterns`: reusable Fluid and accessible component markup.
- `typo3-site-sets`: site dependencies and settings placement.
- `typo3-route-enhancers`: merging or diagnosing blog filter routes.
- `typo3-form-yaml`: Form Framework rendering/prototypes for native comments.
- `typo3-playwright-workflow`: rendered and responsive verification.
- `typo3-ext-news`: the separate `georgringer/news` extension.

## License

Original skill documentation is CC-BY-4.0 under the repository's
[LICENSE](../../LICENSE). Upstream `t3g/blog` has its own GPL-2.0-or-later code
license; this skill does not vendor its templates or PHP. The guidance and
illustrative configuration are grounded in the
[official documentation](https://docs.typo3.org/p/t3g/blog/main/en-us/) and
[upstream source](https://github.com/TYPO3GmbH/blog).

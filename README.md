# TYPO3 Agent Skills from the Webinar

A collection of 52 agent skills for Claude Code covering TYPO3 integration, extensions, upgrades, testing and deployment. It accompanies the webinar "KI-gestützte TYPO3-Integration in der Praxis" by Wolfgang Wagner.

Most skills are based on the TYPO3 skills by Sven Kalbhenn (skom). Wolfgang adapted several of them in client work and added his own. All client names, hosting accounts and personal workflows have been removed, so the skills work in any Composer-based TYPO3 project.

German installation and usage guide: [ANLEITUNG.md](ANLEITUNG.md)

## Quick start

The repository is private; webinar participants receive an invitation to their GitHub account.

```bash
git clone https://github.com/wwagner-net/typo3-skills-webinar.git
cd typo3-skills-webinar


# personal skills, available in every project
mkdir -p ~/.claude/skills
cp -R skills/typo3-* ~/.claude/skills/
```

Or copy single skill folders into `.claude/skills/` of a project and commit them with it. Restart Claude Code and check with `/skills`.

## Requirements

- Claude Code (paid Claude plan or Anthropic Console account)
- A Composer-based TYPO3 project, ideally in DDEV
- Git; Python 3 and Node.js for the helper scripts of some skills

Work in a local test instance, never directly on production. Read a skill before installing it; some contain scripts that run on your machine.

## Writing your own skills

`typo3-skill-author` guides you through creating a new TYPO3 skill in the same style: scope, overlap check with installed skills, evidence from code and official documentation, your own project experience, a practical test in DDEV, evals, and a local integration check (`scripts/check_integration.py`). Ask Claude, for example: "Erstell mir einen Skill für EXT:powermail."

## Staying up to date

`typo3-skills-upstream-sync` compares your copies with Sven Kalbhenn's upstream repositories, shows what would be gained or lost per skill and only applies what you approve. `references/sync-state.json` records where this collection deliberately differs from upstream, so local additions survive an update.

## Skills

Origin: **Sven Kalbhenn** = upstream skill, unchanged apart from removed links to tooling that is not shipped; **Sven Kalbhenn, adapted** = upstream skill with Wolfgang's additions; **Wolfgang Wagner** = own skill.

| Skill | Purpose | Origin |
|---|---|---|
| `typo3-content-blocks` | Create and troubleshoot TYPO3 Content Blocks | Sven Kalbhenn, adapted |
| `typo3-csp` | Implement and harden CSP in TYPO3 v12–v14 | Sven Kalbhenn |
| `typo3-ddev-vite` | Integrate and repair Vite SCSS/JS in TYPO3 DDEV | Sven Kalbhenn, adapted |
| `typo3-ddev-worktree` | Prepare and create independent Git worktrees for Composer-based DDEV TYPO3 projects | Sven Kalbhenn |
| `typo3-deployer-deployment` | Set up or upgrade TYPO3 deployments with Deployer 8 | Sven Kalbhenn |
| `typo3-elts-renovate` | Configure Renovate (Mend GitHub App) to detect TYPO3 ELTS updates from elts.typo3.com | Wolfgang Wagner |
| `typo3-ext-autotranslate` | Configure and troubleshoot EXT:autotranslate (DeepL), incl. IRRE/Collection child tables | Wolfgang Wagner |
| `typo3-ext-blog` | Install, configure, customize, or troubleshoot the TYPO3 Blog Extension (t3g/blog, EXT:blog) | Sven Kalbhenn |
| `typo3-ext-container` | Grid/container content elements with b13/container | Sven Kalbhenn, adapted |
| `typo3-ext-mcp-server` | Set up hn/typo3-mcp-server locally and on Apache hosting and connect AI clients | Wolfgang Wagner |
| `typo3-ext-news` | Guide for EXT:news install, overrides, and DDEV workflow | Sven Kalbhenn, adapted |
| `typo3-ext-visual-editor` | Integrate EXT:visual_editor into a TYPO3 v14 site package with identical visitor output | Wolfgang Wagner |
| `typo3-extbase-plugin` | Build Extbase plugins: domain models, controllers, TCA | Sven Kalbhenn |
| `typo3-extension-documentation` | Create, preview, validate, and publish TYPO3 extension docs | Sven Kalbhenn |
| `typo3-favicon-manifest` | Configure favicons and web app manifest for TYPO3 | Sven Kalbhenn, adapted |
| `typo3-flexforms` | Implement and maintain FlexForms for TYPO3 v14+ | Sven Kalbhenn |
| `typo3-fluid-patterns` | Battle-tested Fluid template patterns for site packages | Sven Kalbhenn |
| `typo3-form-yaml` | EXT:form YAML configuration, security, and styling in site packages | Sven Kalbhenn, adapted |
| `typo3-frontend-registration` | Use when setting up or reviewing a TYPO3 protected frontend area with self-registration, email confirmation, administrator approval, CAPTCHA, group assignment, and frontend login using felogin, sf_register, and bw_captcha | Sven Kalbhenn, adapted |
| `typo3-gridelements-to-container` | Replace Gridelements layouts and relations safely | Sven Kalbhenn |
| `typo3-iconpack` | Install, configure, use, and troubleshoot quellenform/t3x-iconpack and provider packs such as Font Awesome in TYPO3 Composer projects | Sven Kalbhenn |
| `typo3-language-menu` | Language switcher with browser detection and cookie | Sven Kalbhenn |
| `typo3-mask-element-rebuild` | Rebuild a Mask element as a Content Block with original CSS, icon, preview and viewport tests | Wolfgang Wagner |
| `typo3-mask-to-content-blocks` | Migrate Mask content elements to Content Blocks on TYPO3 v13 before the v14 upgrade | Wolfgang Wagner |
| `typo3-matomo-cookieless` | Self-hosted Matomo without cookies for TYPO3 v12-v14 | Wolfgang Wagner |
| `typo3-menu-dataprocessor` | Navigation menus via menu/language-menu processors | Sven Kalbhenn |
| `typo3-merge-sitepackages` | Merge TYPO3 site packages safely | Sven Kalbhenn |
| `typo3-mont3-monitoring` | Install and configure the crontis/mont3 TYPO3 extension (v0.4.x) for centralised logging/monitoring via mont3.de: private Composer repository and auth.json credentials, extension configuration (API domain/key, pinned instance identifier), the Production-only reporting gate, a mandatory check that SYS/sitename is project-specific before any push, the Scheduler task, CI secrets for GitHub Actions/Deployer and Mend hostRules for Renovate | Wolfgang Wagner |
| `typo3-playwright-ddev` | Set up Playwright infrastructure for TYPO3 in DDEV | Sven Kalbhenn |
| `typo3-playwright-deploy-pipeline` | Testing stage with Playwright, rollback and safe Renovate automerge | Wolfgang Wagner |
| `typo3-playwright-workflow` | Day-to-day Playwright verification and VRT in DDEV | Sven Kalbhenn |
| `typo3-project-template` | Use when creating or adapting a TYPO3 v14 project template, Composer distribution, or sitepackage that installs a reproducible starter site with sample pages, assets, and site configuration | Sven Kalbhenn |
| `typo3-renovate-optimization` | Review and optimise the Renovate configuration of a Composer-based TYPO3 project and diagnose Renovate problems from a downloaded Mend log: hostRules throttling, ignorePaths vs | Wolfgang Wagner |
| `typo3-renovate-troubleshooting` | Find why Renovate opens no PR and fix it across all repositories | Wolfgang Wagner |
| `typo3-rich-snippets` | Structured data (JSON-LD) for TYPO3 SEO | Sven Kalbhenn |
| `typo3-route-enhancers` | Speaking URLs via TYPO3 site-config routeEnhancers | Sven Kalbhenn |
| `typo3-rte-ckeditor` | Configure TYPO3 rich text editor presets | Sven Kalbhenn |
| `typo3-scheduler-task` | Create and modify TYPO3 v14 Scheduler tasks | Sven Kalbhenn |
| `typo3-secure-form` | Harden TYPO3 EXT:form or sf_register frontend forms against automated submissions | Sven Kalbhenn |
| `typo3-site-sets` | Placement authority for TYPO3 v14 site configuration | Sven Kalbhenn |
| `typo3-sitepackage` | Create or extend a TYPO3 v13/v14 site package extension | Sven Kalbhenn |
| `typo3-skill-author` | Create verified TYPO3 skills that match upstream conventions | Wolfgang Wagner |
| `typo3-skills-upstream-sync` | Update local TYPO3 skills from upstream without duplicates | Wolfgang Wagner |
| `typo3-tailwind-migration` | Migrate a TYPO3 theme to Tailwind v4 in DDEV | Sven Kalbhenn, adapted |
| `typo3-ter-publication` | Prepare, publish, and maintain TYPO3 extensions in TER | Sven Kalbhenn |
| `typo3-translatable-extension-data` | Localize custom extension records in TYPO3 v13+/v14+ | Sven Kalbhenn |
| `typo3-typoscript-conditions` | Frontend TypoScript conditions for TYPO3 v14 | Sven Kalbhenn |
| `typo3-upgrade-strategy-analysis` | Choose a TYPO3 version-upgrade path | Sven Kalbhenn |
| `typo3-v11-to-v12-upgrade` | Upgrade TYPO3 11 to TYPO3 12: analyze blockers and migrate | Sven Kalbhenn |
| `typo3-v12-to-v13-upgrade` | Plan and execute TYPO3 12 to 13 upgrades | Sven Kalbhenn |
| `typo3-v13-to-v14-upgrade` | Upgrade TYPO3 13 to TYPO3 14: analyze, plan, execute migrations | Sven Kalbhenn, adapted |
| `typo3-xml-sitemap` | Configure XML sitemaps with EXT:seo, route enhancers, custom providers | Sven Kalbhenn |

## Upstream sources

- [ai-typo3-integrator-plugin](https://github.com/Starraider/ai-typo3-integrator-plugin)
- [ai-typo3-extension-developer-plugin](https://github.com/Starraider/ai-typo3-extension-developer-plugin)
- [ai-typo3-migrator-plugin](https://github.com/Starraider/ai-typo3-migrator-plugin)

## Licence

CC BY 4.0, see [LICENSE](LICENSE). Keep the credits to Sven Kalbhenn and Wolfgang Wagner and note your own changes when you share adapted skills.

Questions: [t3forum.net](https://t3forum.net)

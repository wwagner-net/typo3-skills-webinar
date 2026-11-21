# Sources

Verified: 2026-09-25 during the first full sync of the three upstream plugins
Practical test: passed (compare_upstream.py run against the synced state; all recorded decisions detected, no change since sync)

| Claim / section | Source |
|---|---|
| Upstream repositories and their skills | github.com/Starraider/ai-typo3-{integrator,extension-developer,migrator}-plugin, cloned 2026-09-25 |
| Renames container/news/site-config-sets | Upstream commit "rename typo3-news-extension to typo3-ext-news" and skill folder listings |
| Upstream rewrites drop concrete content | Diffs of 2026-09-25 (recorded per skill in sync-state.json) |
| rm -rf with variables is blocked, rsync --delete and git mv work | Harness behaviour in the session of 2026-09-25 |
| Content Blocks 2.4 features | https://docs.typo3.org/p/friendsoftypo3/content-blocks/main/en-us/ChangeLog/2.4/Index.html |
| Remote may have newer commits; fetch and rebase instead of force-pushing | Push rejection in the session of 2026-09-25 |

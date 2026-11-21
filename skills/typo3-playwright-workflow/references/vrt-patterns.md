# Playwright VRT Patterns

## Screenshot Commands

Visual-regression tests carry the tag `@vrt` in their title (`test('quick menu @vrt', …)`), so `--grep @vrt` selects them. Rename the tag to the project's own convention if needed, but keep it identical in all specs and commands.

```bash
# Run VRT for specific spec
ddev exec "cd packages/[theme-name] && npx playwright test Tests/e2e/<file>.spec.ts --grep @vrt"

# Update snapshots
ddev exec "cd packages/[theme-name] && npx playwright test Tests/e2e/<file>.spec.ts --update-snapshots"

# Single project
ddev exec "cd packages/[theme-name] && npx playwright test Tests/e2e/<file>.spec.ts --project=chromium"

# VRT only, per browser (fast iteration)
ddev exec "cd packages/[theme-name] && npx playwright test Tests/e2e/<file>.spec.ts --project=chromium --grep @vrt"
ddev exec "cd packages/[theme-name] && npx playwright test Tests/e2e/<file>.spec.ts --project=firefox --grep @vrt"

# Update snapshots for one project only (after reviewing the change)
ddev exec "cd packages/[theme-name] && npx playwright test Tests/e2e/<file>.spec.ts --update-snapshots --project=chromium"
```

## Section-Level VRT Pattern

```ts
const section = page.locator('#site-quick-menu').first();
await expect(section).toBeVisible();
await expect(section).toHaveScreenshot('quick-menu-01-homepage.png', {
  maxDiffPixelRatio: 0.05,
});
```

## Common Test URLs

- `HOMEPAGE_TEST_URL`
- `QUICK_MENU_TEST_URL`
- `NEWS_DETAIL_TEST_URL`
- `NEWS_SEARCH_RESULTS_TEST_URL`

## Recommended Baseline IDs

- `#foc-homepage-hero`
- `#site-quick-menu`
- `#foc-popular-outlets`

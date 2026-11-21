import { test, expect, Page } from '@playwright/test';

// Runs against PRODUCTION right after its deploy (BASE_URL = PRODUCTION_URL).
// A failure here triggers an automatic rollback, so only assert what production
// really delivers: verify every check against the live URL before the first run.
// The generic checks below work for every TYPO3 site. Add three to five
// project-specific checks (logo, a key content element, a form) with selectors
// taken from the real page, see the "ADJUST" block.

// ADJUST: pages from the user's list without a hint (paths without domain).
// Pages with a hint (contact form, order form, …) get their own test below,
// see references/test-scope.md.
const SUBPAGES = [
  '/impressum',
  '/datenschutz',
];

async function expectNoErrorPage(page: Page, response: Awaited<ReturnType<Page['goto']>>) {
  expect(response?.status()).toBeLessThan(400);
  const bodyText = await page.locator('body').innerText();
  // No bare "404"/"500" here: phone numbers, dates or prices contain them and
  // would fail a healthy page (and roll back production). The status is checked above.
  expect(bodyText).not.toMatch(/(Oops.*error|Seite nicht gefunden|Page Not Found)/i);
}

test.describe('Production - Smoke Tests', () => {
  test('TYPO3 Backend ist erreichbar', async ({ page }) => {
    const response = await page.goto('/typo3');
    expect(response?.status()).toBeLessThan(400);

    const loginForm = page.locator('form, input[name="username"], input[name="userident"]');
    await expect(loginForm.first()).toBeVisible({ timeout: 10000 });
  });

  test('Startseite liefert keinen Fehler', async ({ page }) => {
    const response = await page.goto('/');
    await expectNoErrorPage(page, response);
  });

  // ADJUST: project-specific checks, e.g.
  // test('Logo ist auf der Startseite sichtbar', async ({ page }) => {
  //   await page.goto('/');
  //   await expect(page.locator('a.navbar-brand img.logo')).toBeVisible();
  // });

  for (const url of SUBPAGES) {
    test(`Unterseite ${url} ist erreichbar und liefert keinen Fehler`, async ({ page }) => {
      const response = await page.goto(url);
      await expectNoErrorPage(page, response);
    });
  }

  // Pure HTTP checks use the request fixture: Chromium renders /sitemap.xml via
  // XSLT into HTML when loaded with page.goto(), which breaks body assertions.
  test('404-Fehlerseite wird korrekt ausgeliefert', async ({ request }) => {
    const response = await request.get('/dieser-pfad-existiert-nicht-e2e-check');
    expect(response.status()).toBe(404);

    const bodyText = await response.text();
    expect(bodyText.trim().length).toBeGreaterThan(0);
  });

  test('robots.txt ist erreichbar und verweist auf die Sitemap', async ({ request }) => {
    const response = await request.get('/robots.txt');
    expect(response.status()).toBe(200);

    const content = await response.text();
    expect(content).toContain('User-agent: *');
    expect(content).toContain('Sitemap:');
    expect(content).toContain('sitemap.xml');
  });

  test('sitemap.xml ist erreichbar und liefert gültiges XML', async ({ request }) => {
    const response = await request.get('/sitemap.xml');
    expect(response.status()).toBe(200);

    const contentType = response.headers()['content-type'] ?? '';
    expect(contentType).toContain('xml');

    const content = await response.text();
    expect(content).toMatch(/<(urlset|sitemapindex)[\s>]/);
  });
});

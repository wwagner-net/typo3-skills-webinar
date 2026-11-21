// Logs into the TYPO3 backend, opens the page module for a page and screenshots
// the content element card that contains the Content Block preview, once in
// light and once in dark colour scheme.
//
// Usage (all values are environment variables; replace the placeholders):
//   BASE=https://<your-project>.ddev.site BE_USER=<temp-admin> BE_PASS='<password>' PID=<page-uid> \
//   PREVIEW='.cb-foo-preview' [OUT=/path] node backend-preview-shot.mjs
//
// BASE, BE_USER, BE_PASS, PID and PREVIEW are required.
//
// The page module renders inside an iframe, so the script searches all frames.
// The temporary admin is created/deleted by the caller (see references/testing.md).
import { chromium } from 'playwright';

const { BASE, BE_USER, BE_PASS, PID, PREVIEW } = process.env;
const missing = ['BASE', 'BE_USER', 'BE_PASS', 'PID', 'PREVIEW'].filter((k) => !process.env[k]);
if (missing.length) {
  console.error(`Missing environment variables: ${missing.join(', ')}. See the usage comment at the top of this file.`);
  process.exit(1);
}
const OUT = process.env.OUT || '.';
const browser = await chromium.launch({ channel: 'chrome' });

for (const scheme of ['light', 'dark']) {
  const ctx = await browser.newContext({ viewport: { width: 1500, height: 1100 }, ignoreHTTPSErrors: true, colorScheme: scheme });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/typo3/`);
  await page.fill('#t3-username', BE_USER);
  await page.fill('#t3-password', BE_PASS);
  await page.click('#t3-login-submit');
  await page.waitForLoadState('networkidle').catch(() => {});
  await page.goto(`${BASE}/typo3/module/web/layout?id=${PID}`, { waitUntil: 'load' });
  await page.waitForTimeout(3000);

  let found = false;
  for (const frame of page.frames()) {
    if (await frame.locator(PREVIEW).count()) {
      const card = frame.locator(`.t3-page-ce:has(${PREVIEW})`).first();
      await card.scrollIntoViewIfNeeded();
      await page.waitForTimeout(1500);
      await card.screenshot({ path: `${OUT}/preview-${scheme}.png` });
      console.log(scheme, 'ok');
      found = true;
      break;
    }
  }
  if (!found) {
    // Usually a Fluid exception in the preview template: inspect this screenshot.
    await page.screenshot({ path: `${OUT}/preview-${scheme}-full.png` });
    console.log(scheme, 'preview not found, full-page screenshot written');
  }
  await ctx.close();
}
await browser.close();

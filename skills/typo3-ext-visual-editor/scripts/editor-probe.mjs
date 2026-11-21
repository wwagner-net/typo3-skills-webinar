// Probe the TYPO3 visual editor (EXT:visual_editor) for editing markup per page.
//
// Usage:
//   TYPO3_BASE=https://project.ddev.site TYPO3_BE_USER=admin TYPO3_BE_PASSWORD=secret \
//     node editor-probe.mjs <outDir> <pageUid,pageUid,...>
//
// Requires: npm i playwright && npx playwright install chromium
// Prints per page the counts of ve-* elements, editable fields, content areas (colPos and container
// parent) and collects browser console errors. Saves a screenshot per page to <outDir>.
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const base = process.env.TYPO3_BASE;
const user = process.env.TYPO3_BE_USER;
const password = process.env.TYPO3_BE_PASSWORD;
const [outDir, ids] = process.argv.slice(2);
if (!base || !user || !password || !outDir || !ids) {
  console.error('Set TYPO3_BASE, TYPO3_BE_USER, TYPO3_BE_PASSWORD and pass <outDir> <pageUids>.');
  process.exit(1);
}
mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch();
const context = await browser.newContext({ ignoreHTTPSErrors: true, viewport: { width: 1500, height: 1000 } });
const page = await context.newPage();
const consoleErrors = [];
page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 200)); });

await page.goto(`${base}/typo3/`);
await page.fill('input[name=username]', user);
await page.fill('input[name=p_field]', password);
await Promise.all([page.waitForURL(/typo3\/(main|module)/), page.click('#t3-login-submit')]);

for (const id of ids.split(',')) {
  await page.goto(`${base}/typo3/module/web/edit?id=${id}`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  await page.waitForTimeout(8000);
  await page.screenshot({ path: `${outDir}/editor-${id}.png` });
  const frame = page.frames().find(f => f.url().includes('editMode'));
  if (!frame) { console.log('page', id, 'no editMode frame found'); continue; }
  const info = await frame.evaluate(() => {
    const tags = {};
    for (const el of document.querySelectorAll('*')) {
      const t = el.tagName.toLowerCase();
      if (t.startsWith('ve-')) tags[t] = (tags[t] || 0) + 1;
    }
    const fieldCounts = {};
    for (const el of document.querySelectorAll('ve-editable-text, ve-editable-rich-text')) {
      const f = el.getAttribute('field');
      fieldCounts[f] = (fieldCounts[f] || 0) + 1;
    }
    const areas = [...document.querySelectorAll('ve-content-area')].map(a =>
      `colPos ${a.getAttribute('colpos')}` + (a.getAttribute('tx_container_parent') ? ` in container ${a.getAttribute('tx_container_parent')}` : ''));
    return { tags, fieldCounts, areas };
  });
  console.log('page', id, JSON.stringify(info));
}
console.log('console errors:', JSON.stringify([...new Set(consoleErrors)].slice(0, 10)));
await browser.close();

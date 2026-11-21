// Measures whether the image/video inside each tile of an element fully covers
// the tile, for many viewport widths, on the old (Mask) and the new (Content
// Block) page. Prints one line per site and width; "GAP" marks empty space.
//
// Usage (run from a folder where `npm i playwright` was done, e.g. the scratchpad).
// All values are passed as environment variables; <old-site>/<new-site> and the
// selectors are placeholders for your own URLs and classes:
//   OLD_URL=https://<old-site>/<page> OLD_TILE='.header-image-two li' OLD_MEDIA='video, img:not(.logo)' \
//   NEW_URL=https://<new-site>/<page> NEW_TILE='.ce-foo__item' NEW_MEDIA='.ce-foo__video, .ce-foo__image' \
//   NEW_WRAPPER='.ce-foo' OLD_WRAPPER='.header-image-video-two' \
//   [WIDTHS=3000,2560,...] [HEIGHT=1000] [ONLY=old|new] [SHOT=1 OUT=/path] node media-coverage.mjs
//
// At least one of OLD_URL / NEW_URL is required, each with its *_TILE and *_MEDIA.
//
// Uses the installed Google Chrome (channel 'chrome'), so no Playwright browser
// download is needed. Uses waitUntil 'load' because TYPO3 frontends with
// autoplay videos often never reach 'networkidle'.
import { chromium } from 'playwright';

const env = process.env;
const sites = {};
if (env.OLD_URL) sites.old = { url: env.OLD_URL, tile: env.OLD_TILE, media: env.OLD_MEDIA, wrapper: env.OLD_WRAPPER };
if (env.NEW_URL) sites.new = { url: env.NEW_URL, tile: env.NEW_TILE, media: env.NEW_MEDIA, wrapper: env.NEW_WRAPPER };
for (const [name, s] of Object.entries(sites)) {
  if (!s.tile || !s.media) {
    console.error(`${name.toUpperCase()}_TILE and ${name.toUpperCase()}_MEDIA are required when ${name.toUpperCase()}_URL is set.`);
    process.exit(1);
  }
}
if (Object.keys(sites).length === 0) {
  console.error('Set OLD_URL and/or NEW_URL (plus *_TILE and *_MEDIA). See the usage comment at the top of this file.');
  process.exit(1);
}
const widths = (env.WIDTHS || '3000,2560,2200,1920,1900,1700,1400,1200,1000,993,992,900,800,769,768,700,600,577,576,500,451,450,375,320')
  .split(',').map(Number);
const height = Number(env.HEIGHT || 1000);

const browser = await chromium.launch({ channel: 'chrome' });
for (const [name, s] of Object.entries(sites)) {
  if (env.ONLY && env.ONLY !== name) continue;
  for (const w of widths) {
    const page = await browser.newPage({ viewport: { width: w, height }, ignoreHTTPSErrors: true });
    await page.goto(s.url, { waitUntil: 'load' });
    await page.waitForTimeout(1500);
    const rows = await page.$$eval(s.tile, (tiles, media) => tiles.map((t) => {
      const tb = t.getBoundingClientRect();
      const m = t.querySelector(media);
      if (!m) return 'no media';
      const mb = m.getBoundingClientRect();
      const gap = {
        top: Math.round(mb.top - tb.top), left: Math.round(mb.left - tb.left),
        right: Math.round(tb.right - mb.right), bottom: Math.round(tb.bottom - mb.bottom),
      };
      const bad = Object.values(gap).some((v) => v > 1);
      return `${m.tagName} tile ${Math.round(tb.width)}x${Math.round(tb.height)} media ${Math.round(mb.width)}x${Math.round(mb.height)}${bad ? ' GAP ' + JSON.stringify(gap) : ''}`;
    }), s.media);
    console.log(name, `${w}x${height}`, rows.join(' | '));
    if (env.SHOT && s.wrapper) {
      // Screenshot the wrapper, not the tile list: floated tiles give the list zero height.
      await page.locator(s.wrapper).first().screenshot({ path: `${env.OUT || '.'}/coverage-${name}-${w}.png` });
    }
    await page.close();
  }
}
await browser.close();

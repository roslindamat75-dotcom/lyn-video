// node snap.js -> PNG 1080x1350 setiap slaid
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.resolve(__dirname, 'index.html')); await pg.evaluate(() => document.fonts.ready);
  for (let i = 1; i <= 7; i++) await pg.locator('#p' + i).screenshot({ path: path.join(__dirname, `protein-${i}.png`) });
  await b.close();
})();

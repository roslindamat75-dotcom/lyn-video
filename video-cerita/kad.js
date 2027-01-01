// node kad.js -> kad-N.png lutsinar 960x1920 untuk setiap ayat
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const A = JSON.parse(fs.readFileSync(path.join(__dirname, 'ayat.json')));
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 960, height: 1920 } });
  for (let i = 0; i < A.length; i++) {
    await pg.setContent(`<html><head><style>
    @font-face{font-family:M;src:url(file://${__dirname}/montserrat-latin-900-normal.woff2);font-weight:900}
    body{margin:0;background:transparent;width:960px;height:1920px;position:relative;font-family:M,sans-serif}
    .t{position:absolute;left:36px;right:36px;top:1260px;text-align:center;color:#fff;font-weight:900;font-size:68px;line-height:1.22;
      text-shadow:0 0 3px #000,0 0 3px #000,0 4px 14px rgba(0,0,0,.85),0 0 30px rgba(0,0,0,.45)}
    .k{color:#B9F27C}
    </style></head><body><div class="t">${A[i][2]}</div></body></html>`);
    await pg.evaluate(() => document.fonts.ready);
    await pg.screenshot({ path: path.join(__dirname, `kad-${i + 1}.png`), omitBackground: true });
  }
  await b.close();
})();

// node kad.js -> kad-N.png lutsinar 960x1920 untuk setiap ayat
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const A = JSON.parse(fs.readFileSync(path.join(__dirname, process.argv[2] || 'ayat.json')));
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
    await pg.screenshot({ path: path.join(__dirname, `${process.argv[3] || 'kad'}-${i + 1}.png`), omitBackground: true });
  }
  await pg.setContent(`<html><head><style>
    @font-face{font-family:M;src:url(file://${__dirname}/montserrat-latin-900-normal.woff2);font-weight:900}
    @font-face{font-family:M;src:url(file://${__dirname}/montserrat-latin-800-normal.woff2);font-weight:800}
    body{margin:0;background:transparent;width:960px;height:1920px;position:relative;font-family:M,sans-serif}
    .b{position:absolute;right:30px;top:350px;width:340px;background:#fff;border:5px solid #3BAA5C;border-radius:30px;padding:20px 24px;color:#1E3A2A;box-shadow:0 14px 30px -10px rgba(0,0,0,.35)}
    .n{font-weight:900;font-size:50px;line-height:1}.n span{color:#E0679E}
    .r{font-weight:800;font-size:29px;margin-top:12px;line-height:1.2}.r b{font-weight:900;color:#3BAA5C}
    </style></head><body><div class="b"><div class="n">Lyn<span>,</span> 51</div>
    <div class="r">🎂 Umur <b>51 tahun</b></div><div class="r">💚 Dah consume<br><b>lebih 5 tahun</b></div></div></body></html>`);
  await pg.evaluate(() => document.fonts.ready);
  await pg.screenshot({ path: path.join(__dirname, 'lencana.png'), omitBackground: true });
  await b.close();
})();

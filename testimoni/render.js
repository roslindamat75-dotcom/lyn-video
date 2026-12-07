// Render reel.html -> MP4 (1080x1920, 30fps)
// Guna: node render.js            -> video penuh
//       node render.js still 2 8  -> gambar pegun pada saat 2 dan 8
//       HTML=reel-top3.html OUT=top3-november.mp4 node render.js  -> video Top 3
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

const FPS = 30;
const HTML = process.env.HTML || 'reel.html';
const OUT = path.join(__dirname, process.env.OUT || 'testimoni-21hari.mp4');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.addInitScript(() => { window.__RENDER__ = true; });
  await page.goto('file://' + path.join(__dirname, HTML));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const dur = await page.evaluate(() => window.DURASI);

  if (process.argv[2] === 'still') {
    for (const s of process.argv.slice(3)) {
      await page.evaluate(t => window.render(t), parseFloat(s));
      await page.screenshot({ path: path.join(process.env.STILL_DIR || __dirname, `still-${s}.png`) });
    }
    await browser.close();
    return;
  }

  const ff = spawn('ffmpeg', ['-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20',
    '-c:a', 'aac', '-movflags', '+faststart', OUT], { stdio: ['pipe', 'ignore', 'inherit'] });

  const total = Math.round(dur * FPS);
  for (let f = 0; f < total; f++) {
    await page.evaluate(t => window.render(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 90 === 0) console.log(`bingkai ${f}/${total}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('Siap:', OUT, `(${dur.toFixed(1)}s)`);
})();

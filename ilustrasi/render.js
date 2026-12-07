// Usage: node render.js <html> <out.mp4|stills-dir> [--stills t1,t2,...] [--fps 30]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path'); const fs = require('fs');
(async () => {
  const [html, out, ...rest] = process.argv.slice(2);
  const opt = {}; for (let i = 0; i < rest.length; i += 2) opt[rest[i].replace(/^--/, '')] = rest[i + 1];
  const fps = +(opt.fps || 30);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await pg.goto('file://' + path.resolve(html) + '?cap=1');
  await pg.evaluate(() => document.fonts.ready);
  const total = await pg.evaluate(() => window.TOTAL);
  if (opt.stills) {
    fs.mkdirSync(out, { recursive: true });
    for (const t of opt.stills.split(',')) {
      await pg.evaluate(t => render(t), +t);
      await pg.screenshot({ path: `${out}/t${(+t).toFixed(1).padStart(5, '0')}.png` });
    }
  } else {
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      ...(opt.audio ? ['-i', opt.audio, '-c:a', 'aac', '-b:a', '192k', '-shortest'] : []),
      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const n = Math.round(total * fps);
    for (let f = 0; f < n; f++) {
      await pg.evaluate(t => render(t), f / fps);
      const buf = await pg.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 150 === 0) console.log(`frame ${f}/${n}`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await b.close();
})();

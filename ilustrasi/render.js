// Usage: node render.js <html> <out.mp4|stills-dir> [--stills t1,t2,...] [--fps 30] [--warp warp.json] [--audio a.wav]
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
  let total = await pg.evaluate(() => window.TOTAL);
  // optional time-warp: map output time -> animation time (sync to voice over)
  let warp = t => t;
  if (opt.warp) {
    const W = JSON.parse(fs.readFileSync(opt.warp, 'utf8')); const A = W.anchors;
    total = W.out_dur;
    warp = tOut => { const v = tOut + W.vo_start;
      if (v <= A[0][1]) return A[0][0];
      for (let i = 1; i < A.length; i++) if (v <= A[i][1]) { const [a0, v0] = A[i-1], [a1, v1] = A[i]; return a0 + (a1 - a0) * (v - v0) / (v1 - v0); }
      return A[A.length-1][0]; };
  }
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
      await pg.evaluate(t => render(t), warp(f / fps));
      const buf = await pg.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 150 === 0) console.log(`frame ${f}/${n}`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await b.close();
})();

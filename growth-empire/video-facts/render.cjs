// usage: node render.cjs <out.mp4> [anim.html] [durationSec]   |   STILLS="1,5,9" node render.cjs x anim.html
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path'), fs = require('fs');
const FPS = 30;
const out = process.argv[2] || 'out.mp4';
const html = process.argv[3] || 'anim.html';
const DUR = Number(process.argv[4] || 30);
(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (e) => console.error('PAGEERROR', e.message));
  await page.goto('file://' + path.resolve(__dirname, html));
  await page.evaluate(() => window.ready);
  if (process.env.VIDEO) await page.evaluate((v) => { window.VIDEO = v; }, process.env.VIDEO);
  if (process.env.WARPFILE) { const w = JSON.parse(fs.readFileSync(process.env.WARPFILE, 'utf8')); await page.evaluate((x) => { window.WARP = x; }, w.warp); }
  if (process.env.NO_CAPS) await page.evaluate(() => { window.NO_CAPS = true; });
  if (process.env.STILLS) {
    const dir = path.resolve(__dirname, 'stills'); fs.mkdirSync(dir, { recursive: true });
    for (const t of process.env.STILLS.split(',').map(Number)) {
      const b64 = await page.evaluate((x) => window.render(x), t);
      fs.writeFileSync(path.join(dir, `t${t}.jpg`), Buffer.from(b64, 'base64'));
    }
    await browser.close(); return;
  }
  const af = `sine=f=82:d=${DUR}[a];sine=f=123:d=${DUR}[b];sine=f=165:d=${DUR}[c];[a][b][c]amix=inputs=3,tremolo=f=0.2:d=0.5,lowpass=f=500,afade=t=in:d=2,afade=t=out:st=${DUR - 3}:d=3,volume=0.5[aout]`;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-filter_complex', af, '-map', '0:v', '-map', '[aout]',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-movflags', '+faststart',
    '-c:a', 'aac', '-b:a', '128k', '-shortest', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < FPS * DUR; i++) {
    const b64 = await page.evaluate((x) => window.render(x), i / FPS);
    if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r)); await browser.close(); console.log('done', out);
})();

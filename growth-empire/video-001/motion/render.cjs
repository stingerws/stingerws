// Renders anim.html frame by frame and pipes JPEGs to ffmpeg.
// usage: node render.cjs <out.mp4> [stillsOnly]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const FPS = 30, DUR = 30;
const out = process.argv[2] || 'video-001.mp4';
const stills = process.argv[3] === 'stills';

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (e) => console.error('PAGEERROR', e.message));
  await page.goto('file://' + path.resolve(__dirname, 'anim.html'));
  await page.evaluate(() => window.ready);

  if (stills) {
    const dir = path.resolve(__dirname, 'stills');
    fs.mkdirSync(dir, { recursive: true });
    for (const t of [1, 4, 6.5, 9.5, 11.5, 13, 15.8, 19, 20.8, 24, 28.5]) {
      const b64 = await page.evaluate((x) => window.render(x), t);
      fs.writeFileSync(path.join(dir, `t${t}.jpg`), Buffer.from(b64, 'base64'));
    }
    await browser.close();
    return;
  }

  const ff = spawn('ffmpeg', [
    '-y', '-loglevel', 'error',
    '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-filter_complex_script', path.resolve(__dirname, 'audio.txt'),
    '-map', '0:v', '-map', '[aout]',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-movflags', '+faststart',
    '-c:a', 'aac', '-b:a', '128k', '-shortest', out
  ], { stdio: ['pipe', 'inherit', 'inherit'] });

  const total = FPS * DUR;
  for (let i = 0; i < total; i++) {
    const b64 = await page.evaluate((x) => window.render(x), i / FPS);
    if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise((r) => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
  console.log('done', out);
})();

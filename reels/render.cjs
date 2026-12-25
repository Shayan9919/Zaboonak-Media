// Render a reel page to MP4: draws every frame at 30 fps via window.renderAt(t), screenshots it,
// mixes the voice lines at the page's TIMELINE times, and encodes with ffmpeg.
//   npm run reel -- conversation [out.mp4]        (or: node reels/render.cjs conversation)
// Needs Chrome and ffmpeg (`npm run setup` installs them on a cloud machine). Voice clips: audio/<reel>/*.wav (from make_audio.py).
const path = require('path'), fs = require('fs'), http = require('http'), os = require('os');
const { execFileSync } = require('child_process');
const puppeteer = require('puppeteer-core');
const { chromePath, CHROME_ARGS } = require('../tools/chrome.cjs');

const HERE = __dirname, FPS = 30;
const name = process.argv[2] || 'conversation';
const outFile = path.resolve(process.argv[3] || path.join(HERE, '..', 'out', 'reels', `zaboonak-${name}-FA.mp4`));
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };

(async () => {
  const server = http.createServer((req, res) => {
    const f = path.join(HERE, decodeURIComponent(req.url.split('?')[0]));
    if (!f.startsWith(HERE) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const port = server.address().port;
  fs.mkdirSync(path.dirname(outFile), { recursive: true });
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'reel-'));
  const browser = await puppeteer.launch({ executablePath: chromePath(), headless: true, args: CHROME_ARGS });
  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
    await page.goto(`http://127.0.0.1:${port}/${name}.html?capture`, { waitUntil: 'networkidle0' });
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(() => window.READY || null);   // pages that embed other reels wait for them
    const { T, CLIPS, TAPS, AMBIENCE, SFX } = await page.evaluate(() =>
      ({ T: window.TIMELINE, CLIPS: window.CLIPS, TAPS: window.TAPS, AMBIENCE: window.AMBIENCE, SFX: window.SFX }));
    const n = process.env.AUDIO_ONLY ? 1 : Math.round(T.total * FPS);   // AUDIO_ONLY=1: just build the sound, to check it
    for (let i = 0; i < n; i++) {
      await page.evaluate(t => window.renderAt(t), i / FPS);
      await page.screenshot({ path: path.join(tmp, `${String(i).padStart(4, '0')}.png`) });
      if (i % 120 === 0) process.stdout.write(`${name}: frame ${i}/${n}\n`);
    }
    // audio: each voice clip at its time, a soft tap per tap, ambience, and a chime on the end card
    const ms = s => Math.round(s * 1000);
    const st = 'aresample=48000,aformat=channel_layouts=stereo';
    const args = ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(tmp, '%04d.png')];
    CLIPS.forEach(c => args.push('-i', path.join(HERE, c.src)));
    const parts = CLIPS.map((c, j) => `[${j + 1}:a]${c.fx ? c.fx + ',' : ''}volume=${c.gain},${st},adelay=${ms(c.at)}|${ms(c.at)}[v${j}]`);
    const labels = CLIPS.map((_, j) => `[v${j}]`);
    TAPS.forEach((at, j) => { parts.push(`aevalsrc='0.45*sin(2*PI*1500*t)*exp(-t*60)':s=48000:d=0.12,${st},adelay=${ms(at)}|${ms(at)}[t${j}]`); labels.push(`[t${j}]`); });
    parts.push(`aevalsrc='0.22*(sin(2*PI*784*t)*exp(-t*3)+sin(2*PI*1175*max(t-0.12,0))*exp(-max(t-0.12,0)*2.5)*gte(t,0.12))':s=48000:d=1.6,${st},adelay=${ms(T.end + .3)}|${ms(T.end + .3)}[chime]`);
    labels.push('[chime]');
    // optional sound effects a page lists in window.SFX: pop, tick, whoosh
    (SFX || []).forEach((s, j) => {
      const src = {
        pop: `aevalsrc='0.55*sin(2*PI*(260+700*exp(-t*30))*t)*exp(-t*16)':s=48000:d=0.3`,
        tick: `aevalsrc='0.18*sin(2*PI*2400*t)*exp(-t*90)':s=48000:d=0.05`,
        whoosh: `anoisesrc=color=pink:amplitude=0.6:d=0.6:r=48000,bandpass=f=900:w=1400,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.3`,
      }[s.kind];
      parts.push(`${src},${st},adelay=${ms(s.at)}|${ms(s.at)}[s${j}]`); labels.push(`[s${j}]`);
    });
    if (AMBIENCE && AMBIENCE.kind === 'rain') {
      const d = AMBIENCE.to - AMBIENCE.from;
      parts.push(`anoisesrc=color=pink:amplitude=0.12:d=${d}:r=48000,highpass=f=400,lowpass=f=5000,volume=${AMBIENCE.gain},afade=t=in:d=0.4,afade=t=out:st=${d - 0.6}:d=0.6,${st},adelay=${ms(AMBIENCE.from)}|${ms(AMBIENCE.from)}[amb]`);
      labels.push('[amb]');
    }
    parts.push(`${labels.join('')}amix=inputs=${labels.length}:normalize=0,apad=whole_dur=${T.total},loudnorm=I=-14:TP=-1.5:LRA=11[a]`);
    // build the sound on its own first (with many inputs, -shortest cut it off early), then join it to the frames
    const wav = path.join(tmp, 'mix.wav');
    args.push('-filter_complex', parts.join(';'), '-map', '[a]', '-ar', '48000', '-t', String(T.total), wav);
    execFileSync('ffmpeg', args, { stdio: 'inherit' });   // the frames input stays so the [n:a] numbering holds; it isn't mapped
    if (process.env.AUDIO_ONLY) { fs.copyFileSync(wav, outFile.replace(/\.mp4$/, '.wav')); fs.writeFileSync(outFile.replace(/\.mp4$/, '.graph.txt'), parts.join(';\n')); return; }
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(tmp, '%04d.png'), '-i', wav,
      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
      '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', String(T.total), outFile], { stdio: 'inherit' });
    // a cover image for the post
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(tmp, `${String(Math.round(T.cover * FPS)).padStart(4, '0')}.png`),
      '-q:v', '2', outFile.replace(/\.mp4$/, '-cover.jpg')]);
    console.log('wrote', outFile);
  } finally {
    await browser.close(); server.close(); fs.rmSync(tmp, { recursive: true, force: true });
  }
})().catch(e => { console.error(e); process.exit(1); });

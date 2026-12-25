// Draws the captions, app panels and end card as see-through PNG frames.
//   node situations/overlay.cjs <framesDir> [fromSecond] [toSecond] [film folder]
const path = require('path'), fs = require('fs'), http = require('http');
const puppeteer = require('puppeteer-core');
const { chromePath, CHROME_ARGS } = require('../tools/chrome.cjs');
const FILM = path.resolve(process.argv[5] || __dirname), ROOT = path.join(__dirname, '..'), FPS = 30, PAGES = 3;
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.ttf': 'font/ttf' };

(async () => {
  const dir = path.resolve(process.argv[2]); fs.mkdirSync(dir, { recursive: true });
  const T = JSON.parse(fs.readFileSync(path.join(FILM, 'timeline.json')));
  const first = Math.round((process.argv[3] || 0) * FPS), last = Math.round((process.argv[4] || T.total) * FPS);
  const server = http.createServer((req, res) => {
    const f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
    if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const browser = await puppeteer.launch({ executablePath: chromePath(), headless: true, args: CHROME_ARGS });
  try {
    const size = Math.ceil((last - first) / PAGES);
    await Promise.all(Array.from({ length: PAGES }, async (_, p) => {
      const page = await (await browser.createBrowserContext()).newPage();
      await page.setViewport({ width: 1080, height: 1920 });
      await page.goto(`http://127.0.0.1:${server.address().port}/${path.basename(FILM)}/overlay.html?capture`, { waitUntil: 'networkidle0' });
      await page.evaluate(() => Promise.all([window.READY, document.fonts.ready]));
      let seen = '', prev = '';
      for (let i = first + p * size; i < Math.min(last, first + (p + 1) * size); i++) {
        const file = path.join(dir, String(i - first).padStart(5, '0') + '.png');
        const state = await page.evaluate(t => { window.renderAt(t); return document.body.innerHTML; }, i / FPS);
        if (state === seen) fs.copyFileSync(prev, file);           // nothing moved: reuse the last frame
        else await page.screenshot({ path: file, omitBackground: true, optimizeForSpeed: true });
        seen = state; prev = file;
      }
    }));
  } finally { await browser.close(); server.close(); }
})().catch(e => { console.error(e); process.exit(1); });

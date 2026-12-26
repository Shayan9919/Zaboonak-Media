// Opens index.html in headless Chrome, ready to draw.
const http = require('http'), fs = require('fs'), path = require('path'), puppeteer = require('puppeteer-core');
const { chromePath, CHROME_ARGS } = require('../tools/chrome.cjs');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.png': 'image/png' };
exports.open = async (file = 'sayings/index.html') => {
  const root = path.join(__dirname, '..'), server = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root + path.sep) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const browser = await puppeteer.launch({ executablePath: chromePath(), headless: true, args: CHROME_ARGS }), page = await browser.newPage();
  page.on('pageerror', e => console.error('page error:', e.message)); page.on('console', m => m.type() === 'error' && console.error(m.text())); await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await page.goto(`http://127.0.0.1:${server.address().port}/${file}?capture`); await page.evaluate(() => window.READY);
  return { page, close: async () => { await browser.close(); server.close(); } };
};

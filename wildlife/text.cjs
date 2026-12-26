// All the words in the film -> see-through PNGs at double size, which film.cpp prints on paper. Usage: node wildlife/text.cjs
const path = require('path'), fs = require('fs'), puppeteer = require('puppeteer-core'); const { chromePath, CHROME_ARGS } = require('../tools/chrome.cjs');
(async () => { const dir = path.join(__dirname, 'work/text'); fs.mkdirSync(dir, { recursive: true }); const b = await puppeteer.launch({ executablePath: chromePath(), headless: true, args: [...CHROME_ARGS, '--allow-file-access-from-files'] });
  try { const p = await b.newPage(); await p.setViewport({ width: 1300, height: 6000, deviceScaleFactor: 2 }); await p.goto('file://' + path.join(__dirname, 'text.html'), { waitUntil: 'networkidle0' }); await p.evaluate(() => document.fonts.ready);
    for (const e of await p.$$('.s')) await e.screenshot({ path: path.join(dir, await e.evaluate(x => x.id) + '.png'), omitBackground: true });
  } finally { await b.close(); } })().catch(e => { console.error(e); process.exit(1); });

// Caption text -> see-through PNGs that film.cpp prints on paper signs. Usage: node situations/captions.cjs [film folder]
const path = require('path'), fs = require('fs'), puppeteer = require('puppeteer-core'); const { chromePath, CHROME_ARGS } = require('../tools/chrome.cjs');
(async () => { const film = path.resolve(process.argv[2] || __dirname), dir = path.join(film, 'work'); fs.mkdirSync(dir, { recursive: true }); const b = await puppeteer.launch({ executablePath: chromePath(), headless: true, args: [...CHROME_ARGS, '--allow-file-access-from-files'] });
  try { const p = await b.newPage(); await p.setViewport({ width: 1200, height: 2600 }); await p.goto('file://' + path.join(film, 'captions.html')); await p.evaluate(() => document.fonts.ready);
    for (const e of await p.$$('.s')) await e.screenshot({ path: path.join(dir, await e.evaluate(x => x.id) + '.png'), omitBackground: true });
  } finally { await b.close(); } })().catch(e => { console.error(e); process.exit(1); });

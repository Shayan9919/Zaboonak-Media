// Stills to look at: node still.cjs <out-dir> <seconds> [seconds ...]
const { open } = require('./page.cjs'), fs = require('fs'), path = require('path');
(async () => { const [dir, ...ts] = process.argv.slice(2); fs.mkdirSync(dir, { recursive: true }); const { page, close } = await open(process.env.FILM);
  for (const t of ts) fs.writeFileSync(path.join(dir, t + '.jpg'), Buffer.from((await page.evaluate(t => { renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', .9); }, +t)).split(',')[1], 'base64'));
  await close(); })();

// Render a film: node mouths/render.cjs [people]  (first, with the same word: python3 mouths/voices.py && python3 mouths/sound.py)
// Four browsers draw a quarter of the frames each; writes renders/zaboonak-50-<languages|people>-FA.mp4 and its cover.
const { open } = require('./page.cjs'), fs = require('fs'), path = require('path'), os = require('os');
const { execFileSync } = require('child_process'); const { T } = require('./langs.js');
const film = process.argv[2] || 'mouths';
(async () => {
  const root = path.join(__dirname, '..'), out = path.join(root, `renders/zaboonak-50-${film === 'mouths' ? 'languages' : film}-FA.mp4`), dir = fs.mkdtempSync(path.join(os.tmpdir(), 'mouths-')), n = Math.round(T.total * 30), W = 4;
  const grab = (page, t, q) => page.evaluate((t, q) => { renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', q); }, t, q).then(s => Buffer.from(s.split(',')[1], 'base64'));
  await Promise.all([...Array(W).keys()].map(async w => { const { page, close } = await open(film); for (let i = w; i < n; i += W) fs.writeFileSync(path.join(dir, String(i).padStart(4, '0') + '.jpg'), await grab(page, i / 30, .97)); await close(); }));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '30', '-i', path.join(dir, '%04d.jpg'), '-i', path.join(root, `out/${film}/mix.wav`), '-vf', 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-t', String(T.total), out], { stdio: 'inherit' });
  const { page, close } = await open(film); fs.writeFileSync(out.replace('.mp4', '-cover.jpg'), await grab(page, T.tongue + 1.6, .92)); await close();
  fs.rmSync(dir, { recursive: true, force: true }); console.log('wrote', out, n, 'frames');
})().catch(e => { console.error(e); process.exit(1); });

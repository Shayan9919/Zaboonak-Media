// "50 languages, 50 people": the same cut, voices and music as mouths/, with a person in national dress and a flag per language.
(function () {
  const { clamp, lerp, ease, back, INK, CREAM, YEL, RED, mix } = D, cv = document.getElementById('c'), c = cv.getContext('2d', { alpha: false }), FA = 'VazirBlack', PO = 'Poster, VazirBlack';
  const LX = LANGS.map((l, i) => ({ ...l, i, look: D.look(i), who: PEOPLE[l.code], lines: l.name.startsWith('BAHASA') ? l.name.split(' ') : [l.name] }));
  const fa = n => String(n).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]), img = src => { const i = new Image(); i.src = src; return i.decode().then(() => i, () => null); };
  let grain, logo; const flags = {}, art = {};
  window.READY = (async () => { grain = D.grain(); logo = await img('../mouths/logo.png');
    await Promise.all([...new Set(LX.map(l => l.who[0]))].map(async f => { flags[f] = await img(`flags/${f}.svg`); })); await Promise.all(LX.map(async l => { if (FACES[l.code]) art[l.code] = await img(`art/${l.code}.webp`); }));
    await Promise.all([...LANGS.map(l => document.fonts.load(`900 100px ${PO}`, l.name)), document.fonts.load(`900 100px ${FA}`, 'زبونک۵۰')]); await document.fonts.ready; })();
  const shape = (l, x) => { const v = VOICES[l.code], at = a => { const i = x * 30, k = Math.floor(i); return i < 0 ? 0 : lerp(a[k] || 0, a[k + 1] || 0, i - k); }; return { o: at(v.open), r: at(v.round) }; };

  function flag(id, x, y, w, stroke = 8, col = INK) { const h = w * .75; c.fillStyle = col; c.fillRect(x + 8, y + 8, w, h); if (flags[id]) c.drawImage(flags[id], x, y, w, h); c.strokeStyle = col; c.lineWidth = stroke; c.strokeRect(x, y, w, h); }

  // a person standing on y = 0, `w` wide; the mouth is redrawn over the portrait and follows the voice
  function person(l, w, m) {
    const a = art[l.code], f = FACES[l.code];
    if (!a) { c.fillStyle = INK; c.beginPath(); c.ellipse(0, -w * .86, w * .2, w * .26, 0, 0, 7); c.fill(); c.beginPath(); c.ellipse(0, 0, w * .42, w * .5, 0, Math.PI, 0); c.fill(); return; }
    const h = w * a.height / a.width; c.drawImage(a, -w / 2, -h, w, h); if (m && m.o > .1) talk(f, w, h, m);
  }
  function talk(f, w, h, m) {
    const s = f.w * w / 2, o = clamp((m.o - .1) / .9), W = s * (1.02 - .22 * m.r), H = s * (.14 + .82 * o), lip = Math.max(2, s * .15);
    c.save(); c.translate((f.x - .5) * w, (f.y - 1) * h); c.rotate(f.a || 0);
    const p = (gx, up, lo) => { c.beginPath(); c.moveTo(-W - gx, 0); c.bezierCurveTo(-W * .55, -up, -W * .2, -up * 1.05, 0, -up * .9); c.bezierCurveTo(W * .2, -up * 1.05, W * .55, -up, W + gx, 0); c.bezierCurveTo(W * .62, lo * 1.2, W * .3, lo * 1.32, 0, lo * 1.32); c.bezierCurveTo(-W * .3, lo * 1.32, -W * .62, lo * 1.2, -W - gx, 0); c.closePath(); };
    p(lip * .7, H * .42 + lip * 1.1, H * .58 + lip * 1.35); c.fillStyle = f.lip; c.fill(); c.strokeStyle = INK; c.lineWidth = Math.max(1.5, s * .05); c.stroke();
    p(0, H * .42, H * .58); c.save(); c.clip(); c.fillStyle = '#4A1022'; c.fillRect(-s * 2, -s * 2, s * 4, s * 4);
    c.fillStyle = '#E8566B'; c.beginPath(); c.ellipse(0, H * .8, W * .55, H * .38, 0, 0, 7); c.fill(); c.fillStyle = '#FFFDF4'; c.beginPath(); c.roundRect(-W * .7, -H, W * 1.4, H * .6 + s * .16, s * .08); c.fill(); c.restore();
    p(0, H * .42, H * .58); c.stroke(); c.restore();
  }

  function shot(l, t) {
    const S = l.look, x = t - l.at, n = l.n, m = shape(l, x + .02); c.fillStyle = S.p[0]; c.fillRect(0, 0, 1080, 1920); D.pattern(c, S.pat, S.p[1], t, 1080, 1920, 1100);
    const punch = .1 * Math.exp(-x * 16), rise = n >= 2 ? 60 * Math.exp(-x * 14) : 0;
    c.save(); c.translate(540, 1930 + rise); c.rotate((l.i % 2 ? 1 : -1) * (.03 * Math.exp(-x * 9) + .006 * Math.sin(x * 7))); const z = 1 + punch + .03 * x + .012 * m.o; c.scale(z, z); person(l, 990, m); c.restore();
    const k = (n === 1 ? 1 + .08 * Math.exp(-x * 20) : lerp(1.2, 1, back(x / .16))) * (1 + .03 * m.o);
    c.save(); c.translate(540, 505); c.scale(k, k); D.text(c, l.lines, PO, 0, 0, 930, 215, S.p[2], S.p[3], 14, 330); c.restore();
    flag(l.who[0], 72, 236, 168); D.text(c, [fa(l.i + 1)], FA, 950, 298, 160, 78, S.p[2], null, 0, 120);
    const kf = n >= 3 ? back((x - .1) / .2) : 1; if (kf > 0) { c.save(); c.translate(540, 1480); c.rotate(-.03); c.scale(kf, kf); const f = D.fit([l.fa], FA, 760, 140, 140), w = Math.max(320, f.w + 120);
      c.fillStyle = S.p[3] === S.p[5] ? S.p[2] : S.p[3]; c.fillRect(-w / 2 + 14, -78, w, 184); c.fillStyle = S.p[5]; c.fillRect(-w / 2, -92, w, 184); D.text(c, [l.fa], FA, 0, 0, 760, 140, S.p[6], null, 0, 140); c.restore(); }
  }

  // opening: flags rain past behind the question
  const order = [...new Set(LX.map(l => l.who[0]))];
  function hook(t) {
    c.fillStyle = INK; c.fillRect(0, 0, 1080, 1920); D.pattern(c, 'rays', '#22223B', t * .6, 1080, 1920, 900);
    const rush = Math.pow(clamp((t - 2.5) / .7), 2) * 900;
    for (let k = 0; k < 40; k++) { const col = k % 5, row = Math.floor(k / 5), sp = 90 + 34 * ((col * 3) % 5), y = ((row * 290 + col * 130 + t * sp + rush) % 2320) - 240, a = .09 * Math.sin(t * 2 + k);
      c.save(); c.translate(108 + col * 216, y); c.rotate(a); c.globalAlpha = 1; flag(order[(k * 7) % order.length], -74, -56, 148, 7, '#05050F'); c.restore(); }
    const band = (y, h, col) => { c.fillStyle = '#05050F'; c.fillRect(0, y + 16, 1080, h); c.fillStyle = col; c.fillRect(0, y, 1080, h); };
    const k2 = t >= 1.8, k = k2 ? back((t - 1.8) / .28) : 1; c.save(); c.translate(540, 900); c.rotate(-.035); c.translate(-540, -900);
    c.save(); c.translate(-60, 0); c.scale(1.12, 1); band(690, 420, k2 ? RED : YEL); c.restore(); c.translate(540, 900); c.scale(k, k);
    D.text(c, k2 ? ['آماده ای؟'] : ['۳۰ ثانیه،', '۵۰ زبان.'], FA, 0, 0, 940, k2 ? 210 : 330, k2 ? CREAM : INK, k2 ? INK : null, 12, 300); c.restore();
  }

  const COLS = 5, CW = 216, CH = 192 * 1.0, slots = (() => { const last = 22, a = []; let i = 0; for (let k = 0; k < 50; k++) a[k] = k === last ? 49 : i++; return a; })();
  function tiles(z, cx, cy, mouth) {
    c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-cx, -cy);
    slots.forEach((li, s) => { const X = (s % COLS) * CW, Y = Math.floor(s / COLS) * CH; if ((X + CW - cx) * z < -540 || (X - cx) * z > 540 || (Y + CH - cy) * z < -960 || (Y - cy) * z > 960) return;
      const l = LX[li]; c.save(); c.beginPath(); c.rect(X, Y, CW + .5, CH + .5); c.clip(); c.fillStyle = l.look.bg; c.fill(); c.translate(X + CW / 2, Y + CH + 52); person(l, 190, mouth(l, li)); c.restore(); }); c.restore();
  }
  function wall(t) { const x = t - T.wall, z = Math.exp(lerp(Math.log(5), 0, ease(x / .95))), k = (5 - z) / 4, hush = t >= T.hush;
    tiles(z, lerp(2.5 * CW, 540, k), lerp(4.5 * CH, 960, k), (l, li) => hush ? null : shape(l, (x + li * .137) % (VOICES[l.code].dur + .06))); }

  // the number lands on the crowd
  function number(t) {
    const x = t - T.tongue, sh = 22 * Math.exp(-x * 7); c.save(); c.translate(sh * Math.sin(x * 90), sh * Math.cos(x * 77)); tiles(1.06 + .012 * x, 540, 960, l => ({ o: .5 + .5 * Math.sin(x * 11 + l.i * 1.9), r: .2 }));
    const slam = (a, d = .22) => lerp(2.2, 1, back((x - a) / d, 1.2)), k = clamp(x / .1); c.translate(540, 960); c.rotate(-.035); c.scale(1.12, 1); c.fillStyle = INK; c.fillRect(-540, -470 * k + 22, 1080, 940 * k); c.fillStyle = YEL; c.fillRect(-540, -470 * k, 1080, 940 * k); c.scale(1 / 1.12, 1);
    const put = (s, a, y, bw, bh, col, shc, off, max) => { if (x < a) return; const q = slam(a); c.save(); c.translate(0, y); c.scale(q, q); c.globalAlpha = clamp((x - a) / .06); D.text(c, [s], FA, 0, 0, bw, bh, col, shc, off, max); c.restore(); };
    put('بیش از', .04, -325, 700, 150, INK, null, 0, 210); put('۵۰', .32, 5, 900, 430, RED, INK, 22, 720); put('زبان', .55, 335, 700, 190, INK, null, 0, 250); c.restore();
  }

  function end(t) {
    const x = t - T.end; c.fillStyle = CREAM; c.fillRect(0, 0, 1080, 1920); D.pattern(c, 'rays', '#FBE9C8', x * .5, 1080, 1920, 640);
    const pop = (a, d = .4) => back((x - a) / d), put = (y, k, f) => { if (k <= 0) return; c.save(); c.translate(540, y); c.scale(k, k); f(); c.restore(); };
    put(610, lerp(.55, 1, pop(-.08, .42)), () => { const w = 640, h = w * logo.height / logo.width; c.drawImage(logo, -w / 2, -h / 2, w, h); });
    put(1010, pop(.18), () => D.text(c, ['زبونک'], FA, 0, 0, 700, 230, INK, null, 0, 260)); put(1225, pop(.4), () => D.text(c, ['با همه دنیا حرف بزن.'], FA, 0, 0, 860, 100, '#0B8792', null, 0, 82));
    put(1425, pop(.7), () => { c.fillStyle = INK; c.fillRect(-290, -54, 600, 128); c.fillStyle = YEL; c.fillRect(-300, -64, 600, 128); D.text(c, ['دانلود رایگان'], FA, 0, 0, 500, 74, INK, null, 0, 66); });
    put(1550, pop(.85), () => { c.textAlign = 'center'; c.fillStyle = INK; c.font = "900 38px VazirBlack"; c.fillText('App Store   ·   Google Play', 0, 14); });
  }
  window.renderAt = t => { c.setTransform(1, 0, 0, 1, 0, 0); t += 1e-4; if (t < T.hook) hook(t); else if (t < T.wall) { let l = LX[0]; for (const q of LX) if (q.at <= t) l = q; shot(l, t); } else if (t < T.tongue) wall(t); else if (t < T.end) number(t); else end(t);
    c.save(); c.fillStyle = c.createPattern(grain, 'repeat'); c.globalAlpha = .4; c.fillRect(0, 0, 1080, 1920); c.restore(); };
  const q = new URLSearchParams(location.search); window.READY.then(() => { if (q.has('t')) renderAt(+q.get('t')); else if (!q.has('capture')) { const t0 = performance.now(); (function loop() { renderAt(((performance.now() - t0) / 1000) % T.total); requestAnimationFrame(loop); })(); } });
})();

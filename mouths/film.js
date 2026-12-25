// "One mouth, 50 languages": window.renderAt(t) draws any moment.
(function () {
  const { clamp, lerp, out, ease, back, INK, CREAM, TEAL, YEL, RED, mix } = D, NB = '\u00a0';
  const cv = document.getElementById('c'), c = cv.getContext('2d', { alpha: false }), FA = 'VazirBlack', PO = "Poster, VazirBlack";
  // looks set by hand where the automatic mix gave an unflattering or clichéd face
  const LOOK = { ar: { teeth: 'full', face: 'none' }, zh: { teeth: 'full', face: 'freckles' }, es: { face: 'mole' }, sv: { face: 'beard' }, en: { teeth: 'full', face: 'curl' } };
  const LANGSX = LANGS.map((l, i) => ({ ...l, i, look: { ...D.look(i), ...LOOK[l.code] }, lines: l.name.startsWith('BAHASA') ? l.name.split(' ') : [l.name] }));
  const fa = n => String(n).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[d]);
  let grain, logo;
  window.READY = (async () => { grain = D.grain(); logo = new Image(); logo.src = 'logo.png'; await logo.decode();
    await Promise.all([...LANGS.map(l => document.fonts.load(`900 100px ${PO}`, l.name)), document.fonts.load(`900 100px ${FA}`, 'زبونک۵۰')]); await document.fonts.ready; })();

  // mouth shape of a language at x seconds into its clip, from the recording itself
  const shape = (l, x) => { const v = VOICES[l.code]; const at = a => { const i = x * 30, k = Math.floor(i); return i < 0 ? 0 : lerp(a[k] || 0, a[k + 1] || 0, i - k); }; return { o: at(v.open), r: at(v.round) }; };
  const base = (S, t) => { c.fillStyle = S.p[0]; c.fillRect(0, 0, 1080, 1920); D.pattern(c, S.pat, S.p[1], t); };
  const finish = () => { c.save(); c.fillStyle = c.createPattern(grain, 'repeat'); c.globalAlpha = .4; c.fillRect(0, 0, 1080, 1920); c.restore(); };

  function hook(t) {
    const S = { bg: INK, lip: RED, teeth: 'full', face: 'none', full: 1.05, p: [INK, '#22223B'], pat: 'rays' };
    base(S, t * .6);
    const k2 = t >= 1.8, talk = k2 ? .5 + .3 * Math.sin((t - 1.8) * 9) * Math.exp(-(t - 1.8) * 1.2) : .34 * ease((t - .35) / .35) + .1 * Math.sin(t * 7) * clamp((t - .5) * 3);
    c.save(); c.translate(540, 985); const z = 1.05 + .06 * t / 3.2 + .16 * Math.pow(clamp((t - 2.8) / .4), 3); c.scale(z, z); D.mouth(c, S, { o: clamp(talk), r: k2 ? .15 : .1, tongue: k2 ? .8 : .2 }); c.restore();
    const line = (lines, a, col, sh) => { const k = back((t - a) / .28); if (t < a) return; c.save(); c.translate(540, 415); c.scale(k, k); D.text(c, lines, FA, 0, 0, 900, 330, col, sh, 12, 150); c.restore(); };
    if (!k2) line(['هر آدمی', `یک زبان دارد.`], -1, CREAM, RED); else line(['تو چند تا', 'زبان داری؟'], 1.8, YEL, RED);
  }

  function shot(l, t) {
    const S = l.look, x = t - l.at, n = l.n; base(S, t);
    const punch = 1 + .13 * Math.exp(-x * 16), m = shape(l, x + .02), push = 1 + .05 * x;
    c.save(); c.translate(540, 945); c.rotate((l.i % 2 ? 1 : -1) * .035 * Math.exp(-x * 9)); c.scale(1.04 * punch * push, 1.04 * punch * push); D.mouth(c, S, { o: .1 + .9 * m.o, r: m.r, tongue: .3 }); c.restore();
    // the name slams in and pulses with the voice
    const k = n === 1 ? 1 + .1 * Math.exp(-x * 20) : lerp(1.22, 1, back(x / .16)), sc = k * (1 + .05 * m.o);
    c.save(); c.translate(540, 415); c.scale(sc, sc); D.text(c, l.lines, PO, 0, 0, 930, 300, S.p[2], S.p[3], 16, 430); c.restore();
    // Farsi name on a block
    const kf = n >= 3 ? back((x - .1) / .2) : 1; if (kf > 0) { c.save(); c.translate(540, 1430); c.rotate(-.03); c.scale(kf, kf); const f = D.fit([l.fa], FA, 760, 150, 150), w = Math.max(320, f.w + 120);
      c.fillStyle = S.p[3] === S.p[5] ? S.p[2] : S.p[3]; c.fillRect(-w / 2 + 14, -98 + 14, w, 196); c.fillStyle = S.p[5]; c.fillRect(-w / 2, -98, w, 196); D.text(c, [l.fa], FA, 0, 0, 760, 150, S.p[6], null, 0, 150); c.restore(); }
    D.text(c, [fa(l.i + 1)], FA, 540, 1600, 300, 62, S.p[2], null, 0, 90);
  }

  // the wall: every mouth in its own tile, talking at once, then all shut together
  const COLS = 5, ROWS = 10, CW = 216, CH = 192, slots = (() => { const last = 4 * COLS + 2, a = []; let i = 0; for (let k = 0; k < 50; k++) a[k] = k === last ? 49 : i++; return a; })();
  function wall(t) {
    const x = t - T.wall, z = Math.exp(lerp(Math.log(5), 0, ease(x / .95))), hush = t >= T.hush, fx = 2.5 * CW, fy = 4.5 * CH, k = (5 - z) / 4;
    const cx = lerp(fx, 540, k), cy = lerp(fy, 960, k); c.save(); c.translate(540, 960); c.scale(z, z); c.translate(-cx, -cy);
    slots.forEach((li, s) => { const col = s % COLS, row = Math.floor(s / COLS), X = col * CW, Y = row * CH; if ((X + CW - cx) * z < -540 || (X - cx) * z > 540 || (Y + CH - cy) * z < -960 || (Y - cy) * z > 960) return;
      const l = LANGSX[li], S = l.look, v = VOICES[l.code], m = hush ? { o: 0, r: 0 } : shape(l, (x + li * .137) % (v.dur + .06));
      c.save(); c.beginPath(); c.rect(X, Y, CW + .5, CH + .5); c.clip(); c.fillStyle = S.bg; c.fill(); c.translate(X + CW / 2, Y + CH / 2 - 4); c.scale(.2, .2); D.mouth(c, S, { o: .06 + .94 * m.o - (hush ? .06 : 0), r: m.r }); c.restore(); });
    c.restore();
  }

  // the tongue rolls out and carries the number
  function tongue(t) {
    const x = t - T.tongue, S = { bg: YEL, lip: RED, teeth: 'full', face: 'none', full: 1.05, p: [YEL, '#F7AC00'], pat: 'rays' }; c.fillStyle = YEL; c.fillRect(0, 0, 1080, 1920); D.pattern(c, 'rays', '#F7AC00', x * 1.4, 1080, 1920, 520);
    const roll = back((x - .05) / .42, 1.25) * (1 - ease((x - 2.92) / .26)), o = clamp(.2 + 1.2 * x / .14) * lerp(1, .55, ease((x - 2.95) / .25)), shake = 16 * Math.exp(-x * 7);
    c.save(); c.translate(shake * Math.sin(x * 90), shake * Math.cos(x * 77)); const cy = 520, z = 1.16 + .02 * Math.sin(x * 3); c.save(); c.translate(540, cy); c.scale(z, z); const g = D.mouth(c, S, { o, r: .12 }); c.restore();
    const top = cy - 30, len = 1110 * roll, w = 318; if (len > 300) {
      const sway = y => 12 * Math.sin(x * 5 - y / 260) * clamp((y - top) / 500), path = () => { c.beginPath(); const bot = top + len; for (let y = top; y <= bot - w * .8; y += 12) c.lineTo(540 - lerp(w * .8, w, clamp((y - top) / 260)) + sway(y), y);
        const yb = Math.max(top, bot - w * .8), s = sway(yb); c.bezierCurveTo(540 - w + s, bot + 40, 540 - w * .45 + s, bot + 20, 540 + s, bot); c.bezierCurveTo(540 + w * .45 + s, bot + 20, 540 + w + s, bot + 40, 540 + w + s, yb);
        for (let y = yb; y >= top; y -= 12) c.lineTo(540 + lerp(w * .8, w, clamp((y - top) / 260)) + sway(y), y); c.closePath(); };
      c.save(); c.beginPath(); c.rect(0, cy + 10, 1080, 1500); c.clip();
      c.save(); c.translate(20, 22); path(); c.fillStyle = INK; c.fill(); c.restore();
      path(); c.fillStyle = '#FF5A70'; c.fill(); c.save(); c.clip(); c.fillStyle = '#D93A57'; c.beginPath();
      for (let j = 0, y = top; y < top + len + 40; y += 12, j++) for (let X = 200 + (j & 1) * 12; X < 880; X += 24) { const e = clamp((Math.abs(X - 540) - w * .66) / (w * .4)) + clamp((190 - (y - top)) / 190) * .9; if (e > .08) { const r = 12.5 * Math.min(1, e); c.moveTo(X + r, y); c.arc(X, y, r, 0, 7); } } c.fill();
      const tx = (s, y, bh, bw, max, sh) => { const k = back((x - .3 - (y - 700) / 2600) / .22); if (k > 0 && y + bh * .4 < top + len) { c.save(); c.translate(540 + sway(y), y); c.scale(k, k); D.text(c, [s], FA, 0, 0, bw, bh, CREAM, INK, sh, max); c.restore(); } };
      tx('بیش از', 795, 135, 480, 190, 11); tx('۵۰', 1070, 310, 520, 520, 18); tx('زبان', 1390, 205, 470, 250, 13);
      c.restore(); path(); c.strokeStyle = INK; c.lineWidth = 15; c.stroke(); c.restore();
    }
    c.restore();
  }

  function end(t) {
    const x = t - T.end; c.fillStyle = CREAM; c.fillRect(0, 0, 1080, 1920); D.pattern(c, 'rays', '#FBE9C8', x * .5, 1080, 1920, 640);
    const pop = (a, d = .4) => back((x - a) / d), put = (y, k, f) => { if (k <= 0) return; c.save(); c.translate(540, y); c.scale(k, k); f(); c.restore(); };
    put(610, lerp(.55, 1, pop(-.08, .42)), () => { const w = 640, h = w * logo.height / logo.width; c.drawImage(logo, -w / 2, -h / 2, w, h); });
    put(1010, pop(.18), () => D.text(c, ['زبونک'], FA, 0, 0, 700, 230, INK, null, 0, 260));
    put(1225, pop(.4), () => D.text(c, ['با همه دنیا حرف بزن.'], FA, 0, 0, 860, 100, '#0B8792', null, 0, 82));
    put(1425, pop(.7), () => { c.fillStyle = INK; c.fillRect(-300 + 10, -64 + 10, 600, 128); c.fillStyle = YEL; c.fillRect(-300, -64, 600, 128); D.text(c, ['دانلود رایگان'], FA, 0, 0, 500, 74, INK, null, 0, 66); });
    put(1550, pop(.85), () => { c.font = '900 40px Poster'; c.textAlign = 'center'; c.fillStyle = INK; c.font = "700 38px 'VazirBlack'"; c.fillText('App Store   ·   Google Play', 0, 14); });
  }

  window.TIMELINE = { total: T.total, fps: 30 };
  window.renderAt = t => { c.setTransform(1, 0, 0, 1, 0, 0); t += 1e-4;
    if (t < T.hook) hook(t); else if (t < T.wall) { let l = LANGSX[0]; for (const q of LANGSX) if (q.at <= t) l = q; shot(l, t); } else if (t < T.tongue) wall(t); else if (t < T.end) tongue(t); else end(t); finish(); };
  const q = new URLSearchParams(location.search);
  window.READY.then(() => { if (q.has('t')) renderAt(+q.get('t')); else if (!q.has('capture')) { const t0 = performance.now(); (function loop() { renderAt(((performance.now() - t0) / 1000) % T.total); requestAnimationFrame(loop); })(); } });
})();

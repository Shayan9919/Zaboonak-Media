// Drawing kit for "one mouth, 50 languages": screen-print mouths on a 2D canvas.
(function () {
  const D = window.D = {};
  const clamp = D.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = D.lerp = (a, b, k) => a + (b - a) * k;
  D.out = k => 1 - Math.pow(1 - clamp(k), 3);
  D.ease = k => { k = clamp(k); return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
  D.back = (k, c = 1.7) => { k = clamp(k); return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
  const INK = D.INK = '#161629', CREAM = D.CREAM = '#FFF3DF', TEAL = D.TEAL = '#12AFBB', YEL = D.YEL = '#FFBE1A';
  const RED = D.RED = '#F0413C', PINK = '#FF93B0', ORG = '#FF7A2B', VIO = '#6B45D9', GRN = '#12875F', SKY = '#8FDDF0', MAG = '#D92B77', NAVY = '#1B2A6B';

  // poster colours: background, pattern, name, name's shadow, lips, Farsi block, Farsi text
  const PAL = D.PAL = [
    [TEAL, '#0E9DA9', CREAM, INK, RED, YEL, INK],
    [YEL, '#F7AC00', INK, CREAM, MAG, INK, YEL],
    [RED, '#DB3230', CREAM, INK, PINK, INK, CREAM],
    [CREAM, '#F6E2BF', INK, YEL, RED, TEAL, INK],
    [VIO, '#5C37C8', YEL, INK, ORG, CREAM, INK],
    [PINK, '#FB7F9F', INK, CREAM, RED, INK, PINK],
    [NAVY, '#24378A', YEL, RED, TEAL, RED, CREAM],
    [ORG, '#F3691A', INK, CREAM, VIO, CREAM, INK],
    [GRN, '#0D7852', CREAM, INK, PINK, YEL, INK],
    [SKY, '#79CFE4', INK, CREAM, ORG, INK, SKY],
    [MAG, '#C42068', CREAM, INK, YEL, INK, CREAM],
    [INK, '#23233D', YEL, RED, TEAL, YEL, INK],
  ];
  const mix = (a, b, k) => { const p = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); const A = p(a), B = p(b);
    return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * k).toString(16).padStart(2, '0')).join(''); };
  D.mix = mix;

  const PATTERNS = ['rays', 'dots', 'stripes', 'rings', 'checks', 'waves', 'zigzag', 'plus', 'scales', 'tri'];
  const TEETH = ['full', 'gap', 'full', 'gold', 'full', 'braces', 'full', 'kid'];
  const FACE = ['none', 'curl', 'mole', 'stubble', 'freckles', 'thick', 'ring', 'none', 'goatee', 'pencil', 'dimples', 'beard'];
  const FULL = [1, .72, 1.2, .85, 1.08, .65, 1.15];
  D.look = i => { const p = PAL[(i * 5 + Math.floor(i / 12)) % 12]; return { p, pat: PATTERNS[(i * 3) % 10], teeth: TEETH[(i * 3 + 1) % 8], face: FACE[(i * 7) % 12], full: FULL[(i * 2) % 7], lip: p[4], bg: p[0] }; };

  D.pattern = (c, kind, col, t, w = 1080, h = 1920, cy = 930) => {
    c.save(); c.fillStyle = c.strokeStyle = col; c.lineWidth = 34; c.beginPath();
    if (kind === 'rays') { const n = 18, a0 = t * .35; for (let i = 0; i < n; i++) { const a = a0 + i * 2 * Math.PI / n; c.moveTo(w / 2, cy);
      c.lineTo(w / 2 + 1700 * Math.cos(a), cy + 1700 * Math.sin(a)); c.lineTo(w / 2 + 1700 * Math.cos(a + Math.PI / n), cy + 1700 * Math.sin(a + Math.PI / n)); c.closePath(); } c.fill(); }
    else if (kind === 'dots') { const s = 108, d = (t * 60) % s; for (let y = -1; y * s < h + s; y++) for (let x = -1; x * s < w + s; x++) { const X = x * s + (y & 1) * s / 2, Y = y * s + d - (y & 1 ? 0 : 0); c.moveTo(X + 30, Y); c.arc(X, Y, 30, 0, 7); } c.fill(); }
    else if (kind === 'stripes') { const s = 120, d = (t * 80) % s; for (let x = -h; x < w + s; x += s) { c.moveTo(x + d, h); c.lineTo(x + d + h * .6, 0); c.lineTo(x + d + h * .6 + 60, 0); c.lineTo(x + d + 60, h); c.closePath(); } c.fill(); }
    else if (kind === 'rings') { c.lineWidth = 46; const d = (t * 90) % 100; for (let r = 50 + d; r < 1300; r += 100) { c.moveTo(w / 2 + r, cy); c.arc(w / 2, cy, r, 0, 7); } c.stroke(); }
    else if (kind === 'checks') { const s = 135, d = (t * 50) % (2 * s); for (let y = -2; y * s < h + s; y++) for (let x = 0; x < 8; x++) if ((x + y) & 1) c.rect(x * s, y * s + d, s, s); c.fill(); }
    else if (kind === 'waves') { for (let y = -60; y < h + 120; y += 110) { for (let x = -40; x <= w + 40; x += 20) { const Y = y + 30 * Math.sin(x / 85 + t * 3); x === -40 ? c.moveTo(x, Y) : c.lineTo(x, Y); } } c.stroke(); }
    else if (kind === 'zigzag') { c.lineJoin = 'miter'; for (let y = -60; y < h + 120; y += 120) for (let k = -1; k <= 9; k++) { const X = k * 135, Y = y + ((t * 60) % 120) + (k & 1 ? 56 : 0); k === -1 ? c.moveTo(X, Y) : c.lineTo(X, Y); } c.stroke(); }
    else if (kind === 'plus') { const s = 150, d = (t * 50) % (2 * s); for (let y = -2; y * s < h + s; y++) for (let x = -1; x * s < w + s; x++) { const X = x * s + (y & 1) * s / 2, Y = y * s + d; c.rect(X - 36, Y - 11, 72, 22); c.rect(X - 11, Y - 36, 22, 25); c.rect(X - 11, Y + 11, 22, 25); } c.fill(); }
    else if (kind === 'scales') { c.lineWidth = 16; const s = 135; for (let y = 0; y < h / 68 + 2; y++) for (let x = -1; x < 9; x++) { const X = x * s + (y & 1) * s / 2, Y = y * 68; for (const r of [60, 30]) { c.moveTo(X + r, Y); c.arc(X, Y, r, 0, Math.PI); } } c.stroke(); }
    else if (kind === 'tri') { const s = 135; for (let y = 0; y * 120 < h; y++) for (let x = -1; x < 9; x++) { const X = x * s + (y & 1) * s / 2, Y = y * 120 + 20; c.moveTo(X, Y + 80); c.lineTo(X + 48, Y); c.lineTo(X + 96, Y + 80); c.closePath(); } c.fill(); }
    c.restore();
  };

  // lip geometry: open 0..1, round 0..1, smile 0..1. All paths are around (0, 0), about 800 wide.
  function geo(o, r, full, smile = 0) {
    const W = 392 * (1 - .3 * r) * (1 + .05 * o), h = 12 + 330 * o * (1 + .18 * r), up = h * .42, lo = h * .58, U = 122 * full * (1 + .12 * r), L = 158 * full * (1 + .12 * r), cy = -smile * 95;
    const inner = c => { c.moveTo(-W * .86, cy + 4); c.bezierCurveTo(-W * .5, cy * .25 - up * 1.25, -W * .16, -up * 1.02, 0, -up * .94); c.bezierCurveTo(W * .16, -up * 1.02, W * .5, cy * .25 - up * 1.25, W * .86, cy + 4);
      c.bezierCurveTo(W * .56, lo * 1.3 + smile * 26, W * .22, lo * 1.12 + smile * 14, 0, lo * 1.12 + smile * 14); c.bezierCurveTo(-W * .22, lo * 1.12 + smile * 14, -W * .56, lo * 1.3 + smile * 26, -W * .86, cy + 4); c.closePath(); };
    const top = c => { c.moveTo(-W, cy); c.bezierCurveTo(-W * .72, cy * .5 - up * .8 - U * .45, -W * .42, -up - U * 1.25, -W * .2, -up - U * 1.12); c.quadraticCurveTo(-W * .08, -up - U * 1.05, 0, -up - U * .76);
      c.quadraticCurveTo(W * .08, -up - U * 1.05, W * .2, -up - U * 1.12); c.bezierCurveTo(W * .42, -up - U * 1.25, W * .72, cy * .5 - up * .8 - U * .45, W, cy); };
    const bottom = c => c.bezierCurveTo(W * .82, lo * 1.05 + L * .72 + smile * 20, W * .42, lo * 1.12 + L * 1.06 + smile * 20, 0, lo * 1.12 + L + smile * 18), bottom2 = c => c.bezierCurveTo(-W * .42, lo * 1.12 + L * 1.06 + smile * 20, -W * .82, lo * 1.05 + L * .72 + smile * 20, -W, cy);
    return { W, h, up, lo, U, L, inner, outer: c => { top(c); bottom(c); bottom2(c); c.closePath(); } };
  }
  D.geo = geo;

  // halftone dots inside the current clip; size(x, y) gives 0..1
  function halftone(c, col, x0, y0, x1, y1, size, s = 21) {
    c.fillStyle = col; c.beginPath();
    for (let j = 0, y = y0; y < y1; y += s * .5, j++) for (let x = x0 + (j & 1) * s / 2; x < x1; x += s) { const k = clamp(size(x, y)); if (k > .06) { const r = s * .52 * k; c.moveTo(x + r, y); c.arc(x, y, r, 0, 7); } }
    c.fill();
  }

  function hair(c, face, g, col) {
    const { W, up, U, lo, L } = g, y = -up - U * 1.3; c.fillStyle = c.strokeStyle = col; c.lineCap = 'round'; c.lineJoin = 'round';
    if (face === 'curl') { for (const s of [-1, 1]) { c.beginPath(); c.moveTo(0, y - 4); c.bezierCurveTo(s * 70, y - 84, s * 220, y - 40, s * 300, y + 30); c.bezierCurveTo(s * 370, y + 84, s * 440, y + 20, s * 386, y - 28); c.bezierCurveTo(s * 462, y - 14, s * 462, y + 122, s * 340, y + 112); c.bezierCurveTo(s * 220, y + 104, s * 110, y + 44, 0, y + 46); c.fill(); } }
    if (face === 'thick') { c.beginPath(); c.moveTo(-300, y + 118); c.bezierCurveTo(-270, y - 6, -120, y - 62, 0, y - 18); c.bezierCurveTo(120, y - 62, 270, y - 6, 300, y + 118); c.bezierCurveTo(210, y + 74, 90, y + 58, 0, y + 78); c.bezierCurveTo(-90, y + 58, -210, y + 74, -300, y + 118); c.fill(); }
    if (face === 'pencil') { c.lineWidth = 20; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(s * 20, y + 6); c.bezierCurveTo(s * 90, y - 8, s * 200, y + 6, s * 300, y + 96); c.stroke(); } }
    if (face === 'goatee') { const b = lo * 1.12 + L; c.beginPath(); c.moveTo(-110, b + 46); c.quadraticCurveTo(0, b + 14, 110, b + 46); c.bezierCurveTo(100, b + 130, 40, b + 190, 0, b + 200); c.bezierCurveTo(-40, b + 190, -100, b + 130, -110, b + 46); c.fill(); }
    if (face === 'beard') { const b = lo * 1.12 + L, B = Math.max(W + 62, 372); c.beginPath(); c.moveTo(-B - 14, -70); c.bezierCurveTo(-B + 20, -20, -W * .98, -up * .5 - 30, -W * .7, y + 74); c.bezierCurveTo(-W * .4, y - 26, -80, y - 40, 0, y - 6); c.bezierCurveTo(80, y - 40, W * .4, y - 26, W * .7, y + 74);
      c.bezierCurveTo(W * .98, -up * .5 - 30, B - 20, -20, B + 14, -70); c.bezierCurveTo(B + 40, b * .75, B * .62, b + 175, 0, b + 185); c.bezierCurveTo(-B * .62, b + 175, -B - 40, b * .75, -B - 14, -70); c.fill();
      c.strokeStyle = 'rgba(255,255,255,.16)'; c.lineWidth = 7; c.beginPath(); for (let k = -6; k <= 6; k++) { c.moveTo(k * 62, b + 40 - Math.abs(k) * 12); c.lineTo(k * 56, b + 112 - Math.abs(k) * 15); } c.stroke(); }
    if (face === 'stubble') { let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; const b = lo * 1.12 + L; c.beginPath();
      for (let k = 0; k < 230; k++) { const a = rnd() * Math.PI, q = 1.06 + rnd() * .42, X = Math.cos(a) * W * q, Y = 20 + Math.sin(a) * b * q; c.moveTo(X, Y); c.lineTo(X + 3, Y + 13); }
      for (let k = 0; k < 90; k++) { const X = (rnd() * 2 - 1) * W * .72, Y = y - 22 - rnd() * 76; c.moveTo(X, Y); c.lineTo(X + 2, Y + 12); } c.lineWidth = 7; c.stroke(); }
  }

  // S: { lip, bg, teeth, face, full }. m: { o, r, smile, tongue }
  D.mouth = (c, S, m) => {
    const o = clamp(m.o, 0, 1.15), g = geo(o, clamp(m.r || 0), S.full, m.smile || 0), { W, up, lo, U, L } = g;
    const lip = S.lip, dk = mix(lip, INK, .42), lt = mix(lip, '#ffffff', .62), skin = mix(S.bg, INK, .17), OFF = 9;
    const line = S.bg === INK ? CREAM : INK;
    // face shading: a halftone glow around the mouth
    c.save(); halftone(c, skin, -W * 1.3, -up - U * 2.1, W * 1.3, lo + L * 2.1, (x, y) => { const d = Math.hypot(x / (W * 1.28), (y - (lo - up) * .5) / ((g.h + U + L) * .5 + 118)); return d < 1 ? (1 - d) * 1.7 : 0; }, 24); c.restore();
    // philtrum and chin
    c.strokeStyle = line; c.lineWidth = 11; c.lineCap = 'round'; c.lineJoin = 'round';
    const hc = S.bg === INK ? '#3B3B66' : INK, beardy = S.face === 'beard' || S.face === 'thick';
    if (!['curl', 'thick', 'beard', 'pencil'].includes(S.face)) { c.beginPath(); for (const s of [-1, 1]) { c.moveTo(s * 38, -up - U * 1.12 - 28); c.quadraticCurveTo(s * 29, -up - U * 1.12 - 56, s * 32, -up - U * 1.12 - 84); } c.stroke(); }
    if (!['goatee', 'beard'].includes(S.face)) { c.beginPath(); c.moveTo(-86, lo * 1.12 + L + 66); c.quadraticCurveTo(0, lo * 1.12 + L + 36, 86, lo * 1.12 + L + 66); c.stroke(); }
    if (S.face === 'dimples' || m.smile > .3) { c.beginPath(); for (const s of [-1, 1]) { const y = -(m.smile || 0) * 95; c.moveTo(s * (W + 40), y - 74); c.quadraticCurveTo(s * (W + 88), y, s * (W + 40), y + 74); } c.stroke(); }
    hair(c, S.face, g, hc);
    if (S.face === 'mole') { c.fillStyle = line; c.beginPath(); c.arc(W * .7, -up - U * 1.5, 19, 0, 7); c.fill(); }
    if (S.face === 'freckles') { c.fillStyle = mix(S.bg, INK, .5); c.beginPath(); for (const s of [-1, 1]) [[.55, 1.9], [.72, 1.55], [.82, 2.05], [.94, 1.7], [.66, 2.3], [1.02, 1.25], [.42, 2.25]].forEach(([x, y], k) => { const X = s * W * x, Y = -up * .7 - U * y, r = 9 + (k % 3) * 2; c.moveTo(X + r, Y); c.arc(X, Y, r, 0, 7); }); c.fill(); }
    // lips: colour plate slightly off its outline, like a screen print
    c.save(); c.translate(OFF, OFF * .8); c.beginPath(); g.outer(c); c.fillStyle = lip; c.fill(); c.clip();
    halftone(c, dk, -W, lo * .4, W, lo * 1.2 + L * 1.15, (x, y) => (y - (lo * 1.12 + L * .42 - Math.pow(x / W, 2) * L * .75)) / (L * .8), 19);
    halftone(c, dk, -W, -up - U * 1.3, W, 8, (x, y) => (y + up + U * .55 - Math.pow(x / W, 2) * U * .6) / (U * .85) * .9, 19);
    c.fillStyle = lt; c.beginPath(); c.ellipse(-W * .3, lo * 1.12 + L * .4, W * .2, L * .1, .1, 0, 7); c.fill(); c.beginPath(); c.ellipse(-W * .02, lo * 1.14 + L * .43, W * .045, L * .085, 0, 0, 7); c.fill();
    c.beginPath(); c.ellipse(-W * .24, -up - U * .78, W * .11, U * .075, -.16, 0, 7); c.fill();
    c.restore();
    // inside
    c.save(); c.beginPath(); g.inner(c); c.fillStyle = '#3A0A1E'; c.fill(); c.clip();
    if (o > .05) {
      const ty = lo * 1.12 - 150 * Math.min(1, o * 1.6) + 34 - (m.tongue || 0) * 40;
      c.fillStyle = '#FF6B7E'; c.beginPath(); c.ellipse(0, ty + 150, W * .56, 165, 0, 0, 7); c.fill();
      halftone(c, '#D93A57', -W * .56, ty, W * .56, ty + 200, (x, y) => (y - ty - 60) / 170, 19);
      c.strokeStyle = '#C22A4A'; c.lineWidth = 9; c.beginPath(); c.moveTo(0, ty + 34); c.lineTo(0, ty + 220); c.stroke();
      // teeth
      const th = 62 + 46 * Math.min(1, o * 1.4), tw = W * .235, y0 = -up * 1.02 - 26, kid = S.teeth === 'kid';
      const tooth = (x, w, h, col) => { c.fillStyle = col; c.beginPath(); c.roundRect(x, y0 - 30, w, h + 30, [0, 0, 20, 20]); c.fill(); c.strokeStyle = INK; c.lineWidth = 6; c.stroke(); };
      const xs = [-3, -2, -1, 0, 1, 2]; xs.forEach(k => { const aw = Math.abs(k + .5), w = tw * (aw < 1 ? 1.08 : .9), gap = S.teeth === 'gap' ? 17 : 0; let x = k >= 0 ? (k === 0 ? 0 : tw * 1.08 + (k - 1) * tw * .9) : (k === -1 ? -w : -tw * 1.08 + (k + 1) * tw * .9);
        x += k >= 0 ? gap : -gap; if (kid && k === 0) return; tooth(x + 2, w - 4, th * (aw < 1 ? 1.05 : .92) + Math.pow(aw / 3, 2) * -8 + up * .1, S.teeth === 'gold' && k === 1 ? YEL : '#FFFDF4'); });
      if (S.teeth === 'braces') { c.strokeStyle = '#7F8BA8'; c.lineWidth = 9; c.beginPath(); c.moveTo(-W, y0 + th * .5); c.lineTo(W, y0 + th * .5); c.stroke(); xs.forEach(k => { c.fillStyle = TEAL; c.strokeStyle = INK; c.lineWidth = 4; c.beginPath(); c.roundRect((k + .5) * tw - 15, y0 + th * .5 - 15, 30, 30, 6); c.fill(); c.stroke(); }); }
      if (o > .7) { c.fillStyle = '#FFFDF4'; c.strokeStyle = INK; c.lineWidth = 6; for (let k = -2; k < 2; k++) { c.beginPath(); c.roundRect(k * tw * .74, lo * 1.12 - 95 * (o - .55), tw * .74, 90, [16, 16, 0, 0]); c.fill(); c.stroke(); } }
    }
    c.restore();
    // outlines
    c.strokeStyle = line; c.lineWidth = 14; c.beginPath(); g.outer(c); c.stroke(); c.strokeStyle = INK; c.lineWidth = 12; c.beginPath(); g.inner(c); c.stroke();
    if (S.face === 'ring') { c.strokeStyle = line; c.lineWidth = 30; const y = lo * 1.12 + L * .96; c.beginPath(); c.arc(W * .3, y - 8, 38, -.4, Math.PI + .5); c.stroke(); c.strokeStyle = YEL; c.lineWidth = 15; c.stroke(); }
    return g;
  };

  // text fitted into a box, centred at (x, y); print shadow behind it. Returns the font size.
  const ctxM = document.createElement('canvas').getContext('2d'), cache = {};
  D.fit = (lines, font, bw, bh, max = 900, gap = 1) => { const key = lines + font + bw + bh + max; if (cache[key]) return cache[key];
    ctxM.font = `900 200px ${font}`; ctxM.textAlign = 'center'; ctxM.direction = font === 'VazirBlack' ? 'rtl' : 'ltr'; const M = lines.map(s => ctxM.measureText(s));
    const w = Math.max(...M.map(m => m.actualBoundingBoxLeft + m.actualBoundingBoxRight)), hs = M.map(m => m.actualBoundingBoxAscent + m.actualBoundingBoxDescent), pad = 26 * (lines.length - 1) * gap;
    const size = Math.min(max, 200 * bw / w, 200 * (bh - pad) / hs.reduce((a, b) => a + b)), k = size / 200; let y = 0;
    const pos = M.map((m, i) => { const b = y + m.actualBoundingBoxAscent * k; y += hs[i] * k + 26 * gap; return b; }); const H = y - 26 * gap;
    return cache[key] = { size, H, w: w * k, pos: pos.map((b, i) => ({ y: b - H / 2, x: (M[i].actualBoundingBoxLeft - M[i].actualBoundingBoxRight) * k / 2 })) }; };
  D.text = (c, lines, font, x, y, bw, bh, col, shadow, off = 14, max) => { const f = D.fit(lines, font, bw, bh, max); c.save(); c.translate(x, y); c.font = `900 ${f.size}px ${font}`; c.textAlign = 'center'; c.direction = font === 'VazirBlack' ? 'rtl' : 'ltr';
    lines.forEach((s, i) => { const p = f.pos[i]; if (shadow) { c.fillStyle = shadow; for (let k = off; k > 0; k -= 2) c.fillText(s, p.x + k, p.y + k); } c.fillStyle = col; c.fillText(s, p.x, p.y); }); c.restore(); return f; };

  // paper grain, drawn once
  D.grain = () => { const g = document.createElement('canvas'); g.width = 540; g.height = 540; const x = g.getContext('2d'), d = x.createImageData(540, 540); let s = 12345; for (let i = 0; i < d.data.length; i += 4) { s = (s * 1103515245 + 12345) & 0x7fffffff; const v = (s >> 16) & 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v > 127 ? 255 : 0; d.data[i + 3] = Math.abs(v - 127) * .16; } x.putImageData(d, 0, 0); return g; };
})();

// Flat drawing kit: solid shapes with one hard shade, thick round limbs, text. Nothing has an outline.
(function () {
  const K = window.K = {}, cv = document.getElementById('c'), c = K.c = cv.getContext('2d', { alpha: false }), TAU = K.TAU = Math.PI * 2;
  K.P = { ink: '#2B1B4D', teal: '#12AFBB', deep: '#0B7F92', yel: '#FFC531', cor: '#FF5E5B', cream: '#FFF3DC', pink: '#FF9EB5', pur: '#7B4DD6', grn: '#3DBE7B' };
  const clamp = K.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)); K.lerp = (a, b, k) => a + (b - a) * k;
  K.ease = k => { k = clamp(k); return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; }; K.out = k => 1 - Math.pow(1 - clamp(k), 3);
  K.back = (k, s = 1.9) => { k = clamp(k); return 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2); };
  K.mix = (a, b, k) => { const f = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), p = f(a), q = f(b); return '#' + p.map((v, i) => Math.round(v + (q[i] - v) * k).toString(16).padStart(2, '0')).join(''); };
  K.at = (x, y, r, sx, f, sy = sx) => { c.save(); c.translate(x, y); if (r) c.rotate(r); if (sx !== 1 || sy !== 1) c.scale(sx, sy); f(); c.restore(); };
  let flip = 1; K.flip = v => { flip = v; };
  const big = new DOMMatrix();
  // fill a path; sh: how far the shade reaches in from the lower right
  const fill = K.fill = (p, col, sh = 0, dark = 'rgba(43,27,77,.17)') => { c.fillStyle = col; c.fill(p); if (!sh) return; c.save(); c.clip(p); const q = new Path2D(); q.rect(-4000, -4000, 8000, 8000); q.addPath(p, big.translate(-sh * flip, -sh * .55)); c.fillStyle = dark; c.fill(q, 'evenodd'); c.restore(); };
  K.inside = (p, f) => { c.save(); c.clip(p); f(); c.restore(); };
  K.rr = (x, y, w, h, r) => { const p = new Path2D(); p.roundRect(x, y, w, h, r); return p; };
  K.el = (x, y, rx, ry = rx, r = 0) => { const p = new Path2D(); p.ellipse(x, y, rx, ry, r, 0, TAU); return p; };
  K.poly = (...a) => { const p = new Path2D(); a.forEach((q, i) => i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])); p.closePath(); return p; };
  // smooth closed curve through points
  K.sm = pts => { const p = new Path2D(), n = pts.length, m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; let s = m(pts[n - 1], pts[0]); p.moveTo(s[0], s[1]); for (let i = 0; i < n; i++) { const e = m(pts[i], pts[(i + 1) % n]); p.quadraticCurveTo(pts[i][0], pts[i][1], e[0], e[1]); } p.closePath(); return p; };
  K.line = (pts, w, col) => { c.strokeStyle = col; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); if (pts.length === 3) c.quadraticCurveTo(pts[1][0], pts[1][1], pts[2][0], pts[2][1]); else for (const q of pts.slice(1)) c.lineTo(q[0], q[1]); c.stroke(); };
  // two-bone limb from a to b; bend says which side the joint goes. returns [joint, end]
  K.limb = (ax, ay, bx, by, L, bend, w, col) => { let dx = bx - ax, dy = by - ay, d = Math.hypot(dx, dy) || 1; if (d > L) { bx = ax + dx / d * L; by = ay + dy / d * L; dx = bx - ax; dy = by - ay; d = L; } const h = Math.sqrt(Math.max(0, L * L / 4 - d * d / 4)) * bend, jx = (ax + bx) / 2 - dy / d * h, jy = (ay + by) / 2 + dx / d * h;
    c.strokeStyle = col; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.beginPath(); c.moveTo(ax, ay); c.quadraticCurveTo(jx + (jx - (ax + bx) / 2) * .35, jy + (jy - (ay + by) / 2) * .35, bx, by); c.stroke(); return [bx, by]; };
  K.text = (s, x, y, size, col, o = {}) => { c.save(); c.translate(x, y); if (o.r) c.rotate(o.r); if (o.k != null) c.scale(o.k, o.k); c.textAlign = o.al || 'center'; c.textBaseline = 'middle'; c.direction = o.ltr ? 'ltr' : 'rtl'; const f = z => c.font = `${o.wt || 400} ${z}px ${o.f || 'Fa'}`; f(size); if (o.w) { const m = c.measureText(s).width; if (m > o.w) f(size *= o.w / m); }
    if (o.pop) { c.lineJoin = 'round'; c.lineWidth = o.pop * 2; c.strokeStyle = c.fillStyle = o.pc || K.P.ink; for (const d of [0, .5, 1]) c.strokeText(s, 0, d * (o.dy ?? o.pop)); } else if (o.dy) { c.fillStyle = o.pc || K.P.ink; for (let d = 1; d <= o.dy; d++) c.fillText(s, 0, d); }
    c.fillStyle = col; c.fillText(s, 0, 0); c.restore(); };
})();

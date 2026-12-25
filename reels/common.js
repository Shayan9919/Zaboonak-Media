// Shared helpers for the feature reels. Each reel page defines its screen, then calls
// R.setup({ reel, clips, taps, end, total, endCard }) and R.run(renderAt).
// render.cjs reads window.TIMELINE / window.CLIPS / window.TAPS / window.AMBIENCE and calls window.renderAt(t).
(function () {
  const R = window.R = {};
  const $ = R.$ = id => document.getElementById(id);
  const clamp = R.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = R.lerp = (a, b, k) => a + (b - a) * k;
  R.ease = k => { k = clamp(k); return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
  const out = R.out = k => { k = clamp(k); return 1 - Math.pow(1 - k, 3); };
  R.back = k => { k = clamp(k); const c = 1.5; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
  R.at = {};      // clip name -> start second
  R.dur = n => ENV[n].dur;
  R.endOf = n => R.at[n] + ENV[n].dur;

  // loudness of a voice clip at time t (0..1)
  R.env = (n, t) => { const e = ENV[n]; const x = t - R.at[n]; if (!e || x < 0 || x > e.dur) return 0;
    const i = x * 30, a = e.rms[Math.floor(i)] || 0, b = e.rms[Math.ceil(i)] || 0; return lerp(a, b, i % 1); };
  R.speaking = (n, t) => t >= R.at[n] && t <= R.endOf(n);

  // text that appears word by word
  R.words = (el, text, cls) => { const p = document.createElement('p'); if (cls) p.className = cls; el.appendChild(p);
    return text.split(' ').map((w, i, a) => { const s = document.createElement('span'); s.className = 'w';
      s.textContent = w + (i < a.length - 1 ? ' ' : ''); p.appendChild(s); return s; }); };
  R.stream = (ws, t, start, stop, readStart, readDur, base = '#fff') => {
    const n = ws.length;
    ws.forEach((s, i) => {
      const k = out((t - (start + (stop - start) * (i / n))) / .22);
      s.style.opacity = k; s.style.transform = `translateY(${(1 - k) * 14}px)`; s.style.filter = `blur(${(1 - k) * 6}px)`;
      let color = base;
      if (readStart != null && t >= readStart && t <= readStart + readDur) {
        const p = Math.floor((t - readStart) / readDur * n);
        color = i < p ? base : i === p ? '#3FC4CE' : 'rgba(255,255,255,.5)';
      }
      s.style.color = color;
    });
  };

  // sound bars
  R.bars = (el, n = 7) => Array.from({ length: n }, () => el.appendChild(document.createElement('span')));
  R.setBars = (b, level, t) => b.forEach((s, i) => {
    const wob = .55 + .45 * Math.sin(t * 19 + i * 1.7) * Math.sin(t * 7.3 + i);
    s.style.height = (6 + 34 * level * Math.abs(wob)) + 'px'; s.style.opacity = level > .02 ? 1 : 0; });

  // caption visible from a to b
  R.cap = (id, t, a, b) => { const el = $(id); const kin = out((t - a - .18) / .32), kout = out((t - b) / .3);
    el.style.opacity = Math.min(kin, 1 - kout); el.style.transform = `translateY(${(1 - kin) * 30 - kout * 24}px)`; };

  // finger tap on an element inside the screen
  R.tap = (t, at, el) => { const tap = $('tap'); const k = (t - at) / .45;
    if (!(k > 0 && k < 1)) return false;
    const r = el.getBoundingClientRect(), scr = $('screen').getBoundingClientRect(), sc = scr.width / 692;
    tap.style.left = ((r.left + r.width / 2 - scr.left) / sc) + 'px'; tap.style.top = ((r.top + r.height / 2 - scr.top) / sc) + 'px';
    tap.style.opacity = (1 - k) * .9; tap.style.transform = `scale(${lerp(.5, 1.25, out(k))})`; return true; };

  const ICONS = {
    status: `<svg width="34" height="22" viewBox="0 0 34 22"><g fill="#fff"><rect x="0" y="14" width="6" height="8" rx="2"/><rect x="9" y="10" width="6" height="12" rx="2"/><rect x="18" y="5" width="6" height="17" rx="2"/><rect x="27" y="0" width="6" height="22" rx="2"/></g></svg>
      <svg width="30" height="22" viewBox="0 0 24 18"><path fill="#fff" d="M12 3.2c3.3 0 6.3 1.3 8.5 3.4l1.6-1.7C19.5 2.4 15.9.9 12 .9S4.5 2.4 1.9 4.9l1.6 1.7C5.7 4.5 8.7 3.2 12 3.2zm0 4.6c2 0 3.9.8 5.3 2.1l1.6-1.7C17.1 6.5 14.7 5.5 12 5.5S6.9 6.5 5.1 8.2l1.6 1.7C8.1 8.6 10 7.8 12 7.8zm0 4.6c.8 0 1.5.3 2.1.8L12 15.6l-2.1-2.4c.6-.5 1.3-.8 2.1-.8z"/></svg>
      <svg width="50" height="24" viewBox="0 0 50 24"><rect x="1" y="1" width="42" height="22" rx="7" fill="#34C759"/><rect x="45" y="8" width="4" height="8" rx="2" fill="#34C759" opacity=".6"/></svg>`,
    apple: `<svg width="46" height="46" viewBox="0 0 24 24" fill="#fff"><path d="M16.37 1.43c0 1.14-.49 2.27-1.18 3.08-.74.9-1.99 1.57-2.99 1.57-.12 0-.23-.02-.3-.03-.01-.06-.04-.22-.04-.39 0-1.15.57-2.27 1.2-2.98.81-.94 2.15-1.64 3.25-1.68.03.13.06.28.06.43zm4.56 15.71c-.03.07-.46 1.58-1.52 3.12-.94 1.34-1.94 2.71-3.43 2.71-1.52 0-1.9-.88-3.63-.88-1.7 0-2.3.91-3.67.91-1.38 0-2.33-1.26-3.43-2.8C3.96 18.38 2.93 15.57 2.93 12.92c0-4.28 2.8-6.55 5.55-6.55 1.45 0 2.68.95 3.6.95.87 0 2.22-1.01 3.9-1.01.61 0 2.89.06 4.38 2.19-.13.09-2.39 1.37-2.39 4.19 0 3.26 2.86 4.42 2.96 4.45z"/></svg>`,
    play: `<svg width="42" height="46" viewBox="0 0 24 26"><path d="M2 1.5l12.2 11.5L2 24.5c-.6-.3-1-.9-1-1.7V3.2c0-.8.4-1.4 1-1.7z" fill="#12AFBB"/><path d="M14.2 13L2 1.5c.5-.3 1.2-.3 1.8 0l14 8-3.6 3.5z" fill="#3FC4CE"/><path d="M14.2 13l3.6 3.5-14 8c-.6.3-1.3.3-1.8 0L14.2 13z" fill="#F08A24"/><path d="M17.8 9.5l3.7 2.1c1.2.7 1.2 2.1 0 2.8l-3.7 2.1-3.6-3.5 3.6-3.5z" fill="#F8B010"/></svg>`,
  };
  R.icon = name => ICONS[name];

  // status bar, home indicator, tap marker and the end card
  R.chrome = cfg => {
    const scr = $('screen');
    scr.insertAdjacentHTML('beforeend', `<div class="status"><span>9:41</span><div class="island"></div><div class="sicons">${ICONS.status}</div></div>
      <div class="home-ind"></div><div class="tap" id="tap"></div>`);
    $('stage').insertAdjacentHTML('beforeend', `<div id="end">
      <img src="logo.png" alt=""><div class="name">زبونک</div><div class="latin">ZABOONAK</div>
      <div class="tag">${cfg.tag}</div><div class="sub">${cfg.sub}</div>
      <div class="stores">
        <div class="store">${ICONS.apple}<div><small>دانلود از</small><b>App Store</b></div></div>
        <div class="store">${ICONS.play}<div><small>دریافت از</small><b>Google Play</b></div></div>
      </div><div class="url">zabanak.app</div></div>`);
  };

  // phone slides up at the start and away before the end card; returns the phone scale used
  R.phone = (t, endAt, opts = {}) => {
    const pin = R.back(t / .75), pout = R.ease((t - endAt) / .55);
    const drift = 1 + .035 * R.ease((t - 1) / 14);
    const s = (opts.scale || 1) * lerp(.92, 1, pin) * drift * lerp(1, .8, pout);
    const ph = $('phone');
    ph.style.transform = `translateY(${(1 - pin) * 500 + pout * 160 + (opts.y || 0)}px) scale(${s})`;
    ph.style.opacity = clamp(pin * 1.4) * (1 - pout);
  };
  R.endCard = (t, endAt) => { const k = out((t - endAt - .3) / .6); const e = $('end');
    e.style.opacity = k; e.style.transform = `translateY(${(1 - k) * 40}px) scale(${lerp(.96, 1, k)})`; };

  // timeline + audio list for the renderer
  R.setup = cfg => {
    cfg.clips.forEach(c => { R.at[c.name] = c.at; });
    window.CLIPS = cfg.clips.map(c => ({ src: `audio/${cfg.reel}/${c.name}.wav`, at: c.at, gain: c.gain || 1, fx: c.fx || '' }));
    window.TAPS = cfg.taps || [];
    window.AMBIENCE = cfg.ambience || null;
    window.TIMELINE = { end: cfg.end, total: cfg.end + 3.9, cover: cfg.cover };
    R.chrome(cfg.endCard);
  };
  R.run = render => {
    window.renderAt = t => { render(t); R.endCard(t, window.TIMELINE.end); };
    const q = new URLSearchParams(location.search);
    if (q.has('t')) window.renderAt(parseFloat(q.get('t')));
    else if (!q.has('capture')) { const t0 = performance.now();
      (function loop() { window.renderAt(((performance.now() - t0) / 1000) % window.TIMELINE.total); requestAnimationFrame(loop); })(); }
  };
})();

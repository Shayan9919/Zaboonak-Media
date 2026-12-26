"""Trims the recorded lines, gives the word-for-word voice its machine sound, and measures mouth opening (30 values a second) into voices/voices.js."""
import json
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
H = Path(__file__).parent / 'voices'; SR = 48000; out = {}; (H / 'cut').mkdir(exist_ok=True)
SPEED = dict(lit1=1.12, lit2=1.06, lit3=1.08, end=1.04, emma=1.05)
filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
def quicker(x, r):   # overlap-add, keeps the pitch
    n, hop = 1920, 480; w = np.hanning(n); m = int(len(x) / r); y = np.zeros(m + n * 2); g = np.zeros_like(y); pos = 0; prev = None
    for k in range(0, m, hop):
        a = int(k * r); best = a
        if prev is not None:
            c = range(max(0, a - 400), min(len(x) - n, a + 400), 8); best = max(c, key=lambda q: float(np.dot(x[q:q + hop * 2], prev[:hop * 2])), default=a)
        s = x[best:best + n]
        if len(s) < n: break
        y[k:k + n] += s * w; g[k:k + n] += w; prev = x[best + hop:best + hop + n]
        if len(prev) < hop * 2: break
    return (y / np.maximum(g, .05))[:m]
for p in sorted((H / 'raw').glob('*.wav')):
    x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x; x = filt(resample_poly(x, SR, sr), 80, 'high')
    e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); on = np.where(e > e.max() * .035)[0]; x = x[max(0, on[0] - 900):on[-1] + 3400]
    if p.stem in SPEED: x = quicker(x, SPEED[p.stem])
    if p.stem.startswith('lit'):
        t = np.arange(len(x)) / SR; b = filt(filt(x, 320, 'high'), 3600, 'low'); x = np.tanh((.75 * b + .55 * b * np.sign(np.sin(2 * np.pi * 95 * t))) * 5 / np.abs(b).max() * .8); d = int(.011 * SR); x[d:] += .45 * x[:-d]
    x[:200] *= np.linspace(0, 1, 200); x[-1500:] *= np.linspace(1, 0, 1500); r = np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean()); x = x * .13 / r; pk = np.abs(x).max(); x = np.tanh(x * 1.1) if pk > .9 else x
    sf.write(H / 'cut' / p.name, x, SR); f = SR // 30; v = np.array([np.sqrt((x[i:i + f] ** 2).mean()) for i in range(0, len(x), f)]); v = np.clip(v / np.percentile(v, 92), 0, 1) ** .8
    out[p.stem] = dict(d=round(len(x) / SR, 3), v=[round(float(q), 2) for q in v])
(H / 'voices.js').write_text('(typeof window!=="undefined"?window:module.exports).VOICES=' + json.dumps(out, separators=(',', ':'))); print({k: v['d'] for k, v in out.items()})

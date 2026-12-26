"""Trims and quickens the recorded lines, cuts them at their pauses, and lays the whole film out in time.
voices/raw/*.wav -> voices/cut/*.wav, work/data.txt (times and mouth opening for film.cpp), work/plan.json (for sound.py)"""
import json
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt
HERE = Path(__file__).resolve().parent; H = HERE / 'voices'; SR = 48000
(H / 'cut').mkdir(exist_ok=True); (HERE / 'work').mkdir(exist_ok=True)
PARTS = dict(n1=5, n2=2, n3=2, n4=2, n5=2, n6=3, n7=2, n8=3, a2=3, laugh=3)        # how many phrases each recording holds
filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)


def quicker(x, r):                                       # overlap-add, keeps the pitch
    n, hop = 1920, 480; w = np.hanning(n); m = int(len(x) / r); y = np.zeros(m + n * 2); g = np.zeros_like(y); prev = None
    for k in range(0, m, hop):
        a = int(k * r); best = a
        if prev is not None:
            c = range(max(0, a - 400), min(len(x) - n, a + 400), 8); best = max(c, key=lambda q: float(np.dot(x[q:q + hop * 2], prev[:hop * 2])), default=a)
        s = x[best:best + n]
        if len(s) < n: break
        y[k:k + n] += s * w; g[k:k + n] += w; prev = x[best + hop:best + hop + n]
        if len(prev) < hop * 2: break
    return (y / np.maximum(g, .05))[:m]


def phrases(x, n):                                       # split at the n-1 longest silences
    e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); on = e > e.max() * .045; idx = np.where(on)[0]
    gaps = [(b - a, a, b) for a, b in zip(idx[:-1], idx[1:]) if b - a > SR * .05]; cut = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
    edges = [idx[0]] + [v for g in cut for v in g[1:]] + [idx[-1]]
    return [x[max(0, a - 1400):b + 3000] for a, b in zip(edges[::2], edges[1::2])]


clips = {}
for p in sorted((H / 'raw').glob('*.wav')):
    x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x; x = filt(resample_poly(x, SR, sr), 70, 'high'); s = p.stem
    if s[0] == 'n': x = x + .55 * filt(x, 190, 'low')     # the narrator sits close to the microphone
    if s.startswith('de'): x = x + .8 * filt(x, 220, 'low')
    x = x * .13 / np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean())
    for i, y in enumerate(phrases(x, PARTS.get(s, 1))):
        if s[0] == 'n' and s != 'n8': y = quicker(y, 1.1)
        y = np.tanh(y * 1.05); y[:300] *= np.linspace(0, 1, 300); y[-1800:] *= np.linspace(1, 0, 1800)
        name = s + ('abcde'[i] if s in PARTS else ''); clips[name] = y; sf.write(H / 'cut' / f'{name}.wav', y, SR)

# ---- the film in order: (line, gap after the line before it). K holds the moments that are not lines
at, K, t = {}, {}, 0.
def say(name, gap=.12):
    global t; t += gap; at[name] = round(t, 3); t += len(clips[name]) / SR
def mark(name, gap=0.):
    global t; t += gap; K[name] = round(t, 3)
say('n1a', .35); say('n1b', .1); mark('meet', .1); say('n1c', .15); say('n1d', .1); say('n1e', .15)
mark('herd', .25); say('n2a', .05); say('n2b', .1)
mark('parrot', .05); say('es', .25); mark('fox', .1); say('fr', .22); mark('panda', .02); say('zh', .22)
mark('lion', .15); say('n3a', .2); say('n3b', .15); say('de1', .1)
mark('nod', .15); say('n4a', .1); say('n4b', .2)
mark('laugh', .3); say('n5a', .35); mark('late', .1); say('n5b', .05); say('laugha', .15); t += .1
mark('danger', .25); say('de2', .3); mark('freeze', .15); say('n6a', .1); say('n6b', .1); mark('hide', .1); say('n6c', .15)
mark('ear', .35); say('n7a', .15); say('n7b', .2)
mark('app', .1); say('de3', .4); say('a1', .05); mark('lost', .15); say('a2a', .2); say('a2b', .15); say('a2c', .15)
mark('hand', .35); say('ich', .35); mark('gold', -.3); t += .3; say('n8a', .25); say('n8b', .2); say('n8c', .2)
mark('end', .75); say('n9', .9); mark('total', 3.0)
out = [f'k {n} {v}' for n, v in K.items()]; f = SR // 30
for n, a in at.items():
    x = clips[n]; v = np.array([np.sqrt((x[i:i + f] ** 2).mean()) for i in range(0, len(x), f)]); v = np.clip(v / np.percentile(v, 92), 0, 1) ** .8
    out.append(f'v {n} {a} {len(x) / SR:.3f} ' + ' '.join(f'{q:.2f}' for q in v))
(HERE / 'work/data.txt').write_text('\n'.join(out) + '\n'); (HERE / 'work/plan.json').write_text(json.dumps(dict(at=at, K=K, dur={n: round(len(x) / SR, 3) for n, x in clips.items()}), indent=1))
print({n: (a, round(a + len(clips[n]) / SR, 2)) for n, a in at.items()}); print(K)

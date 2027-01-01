"""Trims and quickens the recorded lines and lays the whole film out in time: change a gap here and picture, words and sound all follow.
voices/raw/*.wav -> voices/cut/*.wav, work/data.txt (times and mouth opening for film.cpp), work/plan.json (for sound.py)"""
import json
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt
HERE = Path(__file__).resolve().parent; H = HERE / 'voices'; SR = 48000
(H / 'cut').mkdir(exist_ok=True); (HERE / 'work').mkdir(exist_ok=True)
filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
SPEED = dict(a1=1.05, b1=1.12, a4=1.0, b4=1.05, la=1.1, lb=1.1, f1=1.0, g1=1.05, end=1.05)       # everything else is quickened by 1.15


def quicker(x, r):                                       # overlap-add, keeps the pitch
    if r == 1: return x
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


def tighten(x, keep=.16):                                # trims the ends and shortens long pauses
    e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, 'same')); idx = np.where(e > e.max() * .04)[0]; out, a = [], max(0, idx[0] - 1000)
    for i, j in zip(idx[:-1], idx[1:]):
        if j - i > SR * keep * 1.6: h = int(SR * keep / 2); out.append(x[a:i + h] * np.r_[np.ones(i + h - a - 200), np.linspace(1, 0, 200)]); a = j - h
    out.append(x[a:idx[-1] + 3000]); return np.concatenate(out)


clips = {}
for p in sorted((H / 'raw').glob('*.wav')):
    x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x; s = p.stem; x = filt(resample_poly(x, SR, sr), 75, 'high')
    x = quicker(tighten(x, .22 if s in ('a4', 'end') else .14), SPEED.get(s, 1.15)); x = x * .13 / np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean())
    y = np.tanh(x * 1.05); y[:300] *= np.linspace(0, 1, 300); y[-1800:] *= np.linspace(1, 0, 1800); clips[s] = y; sf.write(H / 'cut' / f'{s}.wav', y, SR)

# ---- the film in order: (line, gap after the line before it). K holds the moments that are not lines
at, K, t = {}, {}, 0.
def say(name, gap=.12):
    global t; t += gap; at[name] = round(t, 3); t += len(clips[name]) / SR
def mark(name, gap=0.):
    global t; t += gap; K[name] = round(t, 3)
say('a1', .12); mark('look1', .05)                       # the nose: he looks up, slowly
say('b1', 1.5); say('a2', .08); mark('ear1', .05)         # one earphone, one little light
say('b2', .85); mark('look2', .05)                        # the hat
say('a3', 1.35); mark('look3', .05)                       # the dog
mark('laugh', 1.35); say('la', .0); t = at['la'] + .5; say('lb', 0.); t = at['lb'] + 2.45
mark('french', 0.); say('f1', .12); mark('german', .05); say('g1', .1)
mark('freeze', .05); mark('pull', .75); mark('papers', .85); mark('phones', 1.55); mark('dog', 1.35)
mark('dread', 1.15); say('b4', .1)
mark('twist', .1); say('n1', .2); say('p1', .15); mark('fold', .25)
mark('flat', 1.05); mark('peek', .55); say('a4', .95); mark('lean', .1)
mark('end', 1.55); say('end', .75); mark('total', 2.9)
out = [f'k {n} {v}' for n, v in K.items()]; f = SR // 30
for n, a in at.items():
    x = clips[n]; v = np.array([np.sqrt((x[i:i + f] ** 2).mean()) for i in range(0, len(x), f)]); v = np.clip(v / np.percentile(v, 92), 0, 1) ** .8
    out.append(f'v {n} {a} {len(x) / SR:.3f} ' + ' '.join(f'{q:.2f}' for q in v))
(HERE / 'work/data.txt').write_text('\n'.join(out) + '\n'); (HERE / 'work/plan.json').write_text(json.dumps(dict(at=at, K=K, dur={n: round(len(x) / SR, 3) for n, x in clips.items()}), indent=1))
print({n: (a, round(a + len(clips[n]) / SR, 2)) for n, a in at.items()}); print(K)

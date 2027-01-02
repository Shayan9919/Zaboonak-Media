"""Trims and quickens the recorded lines and lays the whole film out in time: change a gap here and picture, words and sound all follow.
voices/raw/*.wav -> voices/cut/*.wav, work/data.txt (times and mouth opening for film.cpp), work/plan.json (for sound.py)"""
import json
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt
HERE = Path(__file__).resolve().parent; H = HERE / 'voices'; SR = 48000
(H / 'cut').mkdir(exist_ok=True); (HERE / 'work').mkdir(exist_ok=True)
filt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
SPEED = dict(g1=1.0, g3=1.0, g6=1.0, g7=1.0, n5=1.0, n8=1.05, end=1.08, pf=1.12)       # everything else is quickened by 1.1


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
    x, sr = sf.read(p); x = x.mean(1) if x.ndim > 1 else x; s = p.stem
    sources = [(s, x)]
    for s, x in sources:
        x = filt(resample_poly(x, SR, sr), 75, 'high')
        x = quicker(tighten(x, .22 if s in ('g1', 'g3', 'g6', 'end') else .14), SPEED.get(s, 1.1)); x = x * .13 / np.sqrt((x[np.abs(x) > .02 * np.abs(x).max()] ** 2).mean())
        y = np.tanh(x * 1.05); y[:300] *= np.linspace(0, 1, 300); y[-1800:] *= np.linspace(1, 0, 1800); clips[s] = y; sf.write(H / 'cut' / f'{s}.wav', y, SR)

# ---- the film in order: (line, gap after the line before it). K holds the moments that are not lines
at, K, t = {}, {}, 0.
def say(name, gap=.12):
    global t; t += gap; at[name] = round(t, 3); t += len(clips[name]) / SR
def mark(name, gap=0.):
    global t; t += gap; K[name] = round(t, 3)
say('g1', .12); mark('ans', .05); say('n1', .1)                    # the hook: what is THAT?
mark('white', .2); say('g2', .22); say('n2', .1)
mark('jar', .15); say('g3', .3); say('n3', .1); mark('open', .05); mark('stink', .45); mark('faint', .7)
mark('more', .75); say('n4', .1); mark('fly', -.25); say('g4', 2.0); mark('full', .15)
mark('pot', .15); mark('reach', .75); mark('slap', .5); say('n5', .12)
mark('conf', .25); say('g5', .15); mark('stamp', -.2); mark('sad', .7)
mark('phone', 1.15); say('n6', .5); mark('tell', .15); say('pf', .18); mark('melt', .05); say('g6', .55); mark('kind', .1); say('n7', .1)
mark('taste', .1); mark('float', .6); say('g7', .1); mark('feast', .4); say('c1', .7); mark('es', .0); say('c2', .08); mark('de', .0); say('c3', .08); mark('all', .05)
mark('kid', 1.0); say('k1', .45); mark('freeze', .05); mark('tip', .8); mark('bean', .55); mark('tink', .5); say('n8', .55); mark('look', .05)
mark('end', .75); say('end', .75); mark('total', 2.7)
out = [f'k {n} {v}' for n, v in K.items()]; f = SR // 30
for n, a in at.items():
    x = clips[n]; v = np.array([np.sqrt((x[i:i + f] ** 2).mean()) for i in range(0, len(x), f)]); v = np.clip(v / np.percentile(v, 92), 0, 1) ** .8
    out.append(f'v {n} {a} {len(x) / SR:.3f} ' + ' '.join(f'{q:.2f}' for q in v))
(HERE / 'work/data.txt').write_text('\n'.join(out) + '\n'); (HERE / 'work/plan.json').write_text(json.dumps(dict(at=at, K=K, dur={n: round(len(x) / SR, 3) for n, x in clips.items()}), indent=1))
print({n: (a, round(a + len(clips[n]) / SR, 2)) for n, a in at.items()}); print(K)

"""Music and mix. 150 BPM: one pulse is 0.2 s, and every cut of the film lands on a pulse, so the picture is the drum part.
Everything is synthesised here except the 50 recorded names. Writes out/mouths/mix.wav at -14 LUFS;
`sound.py people` writes out/people/mix.wav with the names that film records again."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
HERE = Path(__file__).parent; FILM = sys.argv[1] if len(sys.argv) > 1 else 'mouths'; SR = 48000; rng = np.random.default_rng(5)
J = json.loads(subprocess.check_output(['node', '-e', f"console.log(JSON.stringify(require('{HERE}/langs.js')))"])); L, T = J['LANGS'], J['T']
N = int(T['total'] * SR); P = .2
bus = {k: np.zeros((N, 2)) for k in ('drum', 'str', 'pad', 'brass', 'fx', 'vox')}
def put(b, x, at, g=1., pan=0.):
    i = int(at * SR); x = x[:max(0, N - i)]
    if i < 0 or not len(x): return
    a = (pan + 1) * np.pi / 4; bus[b][i:i + len(x), 0] += x * g * np.cos(a) * 1.414; bus[b][i:i + len(x), 1] += x * g * np.sin(a) * 1.414
tt = lambda d: np.arange(int(d * SR)) / SR
filt = lambda x, f, k='low', o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def taiko(f=62, d=.9, hard=1.):
    t = tt(d); ph = 2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t * 38))) / SR
    body = np.sin(ph) * np.exp(-t * 5.2) + .45 * np.sin(ph * 1.59) * np.exp(-t * 10) + .2 * np.sin(ph * 2.3) * np.exp(-t * 17)
    return np.tanh((body + filt(rng.normal(size=len(t)), 2600) * np.exp(-t * 60) * .9 * hard) * 1.7)
def daf(d=.28):   # frame drum slap with its rings
    t = tt(d); n = rng.normal(size=len(t)); return filt(n, [900, 5200], 'band') * np.exp(-t * 34) * 1.1 + filt(n, 7000, 'high') * np.exp(-t * 19) * .22 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30) * .7
def tick(): t = tt(.06); return filt(rng.normal(size=len(t)), 6500, 'high') * np.exp(-t * 85)
def boom(d=3.4): t = tt(d); ph = 2 * np.pi * np.cumsum(38 + 50 * np.exp(-t * 9)) / SR; return np.tanh(np.sin(ph) * np.exp(-t * 1.5) * 2.2) + filt(rng.normal(size=len(t)), 420) * np.exp(-t * 3) * 1.4
def saw(f, d, det=(-.07, 0, .07)): t = tt(d); return sum(2 * ((f * 2 ** (c / 12) * t + rng.random()) % 1) - 1 for c in det) / len(det)
def spic(m, d=.24, bright=2600):   # short bowed string
    x = filt(saw(hz(m), d), bright); t = tt(d); return x * np.minimum(1, t / .008) * np.exp(-t * 11)
def swell(m, d, a=.35, r=.5, cut=1500, det=(-.1, -.04, .05, .11)):
    t = tt(d); return filt(saw(hz(m), d, det), cut) * np.minimum(1, t / a) * np.minimum(1, (d - t) / r)
def horn(m, d, a=.05):
    t = tt(d); x = saw(hz(m), d, (-.05, .04)); e = np.minimum(1, t / a) * np.minimum(1, (d - t) / .4) * (.65 + .35 * np.exp(-t * 2)); return np.tanh((filt(x, 700) * .8 + filt(x, 2400) * .5 * np.exp(-t * 3)) * 1.8) * e
def voice(m, d, a=.4):   # wordless choir
    t = tt(d); x = saw(hz(m) * (1 + 0), d, (-.12, -.05, .03, .1)) * np.minimum(1, t / a) * np.minimum(1, (d - t) / .5); return filt(x, [500, 900], 'band') * 1.5 + filt(x, [1000, 1500], 'band') * .7 + filt(x, 350) * .5

# ---- hook: a low held note, a heartbeat, one bell of tension
for m, g in ((26, .5), (38, .35), (45, .16)): put('pad', swell(m, 3.3, .02, .25, 480), 0, g)
for a in (0, .3, 1.6, 1.9, 2.4, 2.6, 2.8, 3.0): put('drum', taiko(54, .8, .5), a, .5 if a < 2.4 else .34 + .16 * (a - 2.4))
put('fx', boom(1.8), 0, .5); put('fx', boom(1.6), 1.8, .4)
def riser(d, lo=300, hi=6000):
    t = tt(d); n = rng.normal(size=len(t)); out = np.zeros(len(t)); k = 24
    for i in range(k): f = lo * (hi / lo) ** (i / k); a, b = int(i * len(t) / k), int((i + 1.5) * len(t) / k); seg = filt(n[a:b], [f * .8, f * 1.3], 'band'); out[a:a + len(seg)] += seg * np.hanning(len(seg)) * 1.4
    return out * (t / d) ** 2
put('fx', riser(1.3), 1.9, .8)
# ---- the languages: chords change each bar, D minor climbing
BAR = 8 * P; CH = [(38, (62, 65, 69)), (38, (62, 65, 70)), (34, (62, 65, 70)), (36, (60, 64, 67)), (38, (62, 65, 69)), (41, (60, 65, 69)), (34, (62, 65, 70)), (36, (64, 67, 72)), (38, (65, 69, 74)), (43, (62, 67, 70)), (34, (65, 70, 74)), (33, (64, 69, 73)), (33, (64, 69, 73))]
t0 = T['hook']; cuts = {round((l['at'] - t0) / P): l for l in L}; total = round((T['wall'] - t0) / P)
for k in range(total + 7):
    at = t0 + k * P; bar = k // 8; root, tri = CH[min(bar, 12)]; q = min(1, k / total)
    arp = (root + 24, tri[0], tri[1], tri[2], tri[1] + 0, tri[2], tri[0] + 12, tri[2])[k % 8]
    put('str', spic(arp, .26, 1500 + 2300 * q), at, .34 + .3 * q, -.4); put('str', spic(root + 12, .24, 1200 + 1400 * q), at, .36 + .22 * q, .35)
    if q > .5: put('str', spic(arp + 12, .2, 3600), at, .2 * q, .5); put('drum', tick(), at + P / 2, .22 * q, .3)
    if q > .72: put('drum', daf(), at + P / 2, .3 * q, -.3)
    if k % 8 == 0 and k < total: 
        for j, m in enumerate(tri): put('pad', swell(m - 12, BAR + .4, .12, .5, 900 + 1500 * q), at, .16 + .17 * q, (-.5, 0, .5)[j])
        put('pad', swell(root, BAR + .3, .05, .4, 420), at, .5)
        if bar >= 3:
            for j, m in enumerate(tri): put('pad', voice(m, BAR + .5), at, .16 + .32 * q, (.6, 0, -.6)[j])
        if bar >= 6: put('brass', horn(root + 12, BAR * .95), at, .22 + .25 * q, -.15); put('brass', horn(tri[0] - 12 + (0 if tri[0] < 64 else 0), BAR * .9), at, .16 + .2 * q, .2)
    if k in cuts:   # every cut is a hit; accents on the bar
        n = cuts[k]['n']; put('drum', taiko(60 if k % 8 == 0 else 76 if k % 2 else 68, .9 if n > 2 else .55), at, (.85 if n > 1 else .55 + .2 * (k % 4 == 0)) , .25 * (-1) ** k); put('drum', daf(), at, .42, -.2 * (-1) ** k)
    elif k >= total and k < total + 6: put('drum', taiko(76, .4), at, .6); put('drum', taiko(90, .3), at + P / 2, .5)
put('fx', riser(4.2, 250, 8000), T['wall'] - 2.9, .38)
# ---- hush, then the tongue
B = T['tongue']
put('fx', boom(), B, 1.); put('drum', taiko(48, 1.6), B, 1.1); put('drum', taiko(60, 1.2), B + .012, .7, .3)
w = tt(.45); put('fx', filt(rng.normal(size=len(w)), [500, 3500], 'band') * np.sin(np.pi * w / .45) ** 2, B + .02, .7)
for a, (root, tri) in ((B, (38, (62, 66, 69))), (B + BAR, (43, (62, 67, 71)))):   # out of the dark: D major, then G
    d = BAR + .5
    for j, m in enumerate(tri): put('pad', swell(m, d, .03, .5, 3200), a, .3, (-.6, 0, .6)[j]); put('pad', voice(m + 12, d, .1), a, .4, (.6, 0, -.6)[j]); put('brass', horn(m - 12, d), a, .34, (-.3, 0, .3)[j])
    put('brass', horn(root, d), a, .5); put('pad', swell(root - 12, d, .02, .4, 300), a, .7)
for k in range(16): put('str', spic((74, 78, 81, 86, 81, 78, 74, 69)[k % 8] if k < 8 else (74, 79, 83, 86, 83, 79, 74, 71)[k % 8], .26, 5200), B + k * P, .45, .4 * (-1) ** k); (k % 4 == 0 or k in (6, 14, 15)) and put('drum', taiko(62, .8), B + k * P, .7)
for k, a in enumerate((.32, .43, .55)): put('drum', taiko(70 + 8 * k, .5), B + a, .55)
# ---- end card
E = T['end']; put('fx', boom(3.2), E, .7); put('drum', taiko(52, 1.5), E, 1.)
for m, g, p in ((38, .5, 0), (50, .4, 0), (57, .3, -.4), (62, .3, .4), (66, .28, -.5), (69, .28, .5), (74, .22, 0)): put('pad', swell(m, 4.05, .02, 2.6, 2600), E, g, p); m >= 62 and put('pad', voice(m, 4.05, .1), E, g * 1.1, -p); m <= 62 and put('brass', horn(m, 2.4), E, g * .7, p)
for k, m in enumerate((74, 78, 81, 86)):
    t = tt(2.5); put('fx', sum(np.sin(2 * np.pi * hz(m) * r * t) * np.exp(-t * d) * g for r, d, g in ((1, 1.8, 1), (2.76, 4, .35), (5.4, 8, .15))), E + .18 + k * .13, .12, .3 * (-1) ** k)
# ---- the voices
env = lambda x, h: np.convolve(np.abs(x), np.ones(h) / h, 'same')
for i, l in enumerate(L):
    own = HERE.parent / FILM / f"voices/cut/{l['code']}.wav"; x, _ = sf.read(own if own.exists() else HERE / f"voices/cut/{l['code']}.wav"); fast = l['n'] == 1
    # the next name must win: once it starts, this one drops back quickly
    g = np.ones(len(x)); k = int((l['dur'] - .015) * SR); f = int(.05 * SR)
    if len(x) > k: g[k:] = .12; g[k:k + f] = np.linspace(1, .12, f)[:len(x) - k]
    x0, x = x, x * g
    put('vox', x, l['at'], 1. if not fast else 1.42, 0 if not fast else .6 * (-1) ** i)
    a = T['wall'] + .05 + (i * .137 % .42); end = int((T['hush'] - a) * SR)   # the crowd: everybody at once, cut off dead
    reps = np.tile(np.concatenate([x0, np.zeros(int(.06 * SR))]), 6)[:end].copy(); f = int(.02 * SR); reps[-f:] *= np.linspace(1, 0, f); put('vox', reps, a, .21, np.sin(i * 2.4) * .9)

def hall(x, d, g):
    n = int(d * SR); out = np.zeros_like(x); t = np.arange(n) / SR
    for ch in (0, 1): ir = filt(rng.normal(size=n), [250, 6000], 'band') * np.exp(-t * 6.5 / d); ir /= np.sqrt((ir ** 2).sum()); out[:, ch] = fftconvolve(x[:, ch], ir)[:N]
    return x + g * out
bus['drum'] = hall(bus['drum'], 1.6, .22); bus['str'] = hall(bus['str'], 1.4, .3); bus['pad'] = hall(bus['pad'], 2.4, .35); bus['brass'] = hall(bus['brass'], 2.2, .35)
bus['vox'] = hall(np.stack([filt(bus['vox'][:, c], 110, 'high') for c in (0, 1)], 1), .5, .1)
music = .62 * bus['drum'] + .62 * bus['str'] + .55 * bus['pad'] + .55 * bus['brass'] + .6 * bus['fx']
# silence between the crowd and the tongue
a, b = int(T['hush'] * SR), int(T['tongue'] * SR); m = np.ones(N); m[a:b] = np.maximum(.03, np.exp(-np.arange(b - a) / SR * 22)); music *= m[:, None]
duck = np.clip(env(bus['vox'].mean(1), 3600) * 5, 0, 1); duck = fftconvolve(duck, np.ones(2400) / 2400, 'same'); music *= (1 - .56 * duck)[:, None]
mix = np.tanh((music * .8 + bus['vox'] * 1.25) * .8); fade = int(.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
OUT = HERE.parent / 'out' / FILM; OUT.mkdir(parents=True, exist_ok=True); sf.write(OUT / 'raw.wav', mix * .8, SR)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(OUT / 'raw.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; q = json.loads(r[r.rindex('{'):])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(OUT / 'raw.wav'), '-af', f"volume={-14 - float(q['input_i']):.2f}dB,alimiter=limit=0.72:level=false", '-ar', '48000', str(OUT / 'mix.wav')], check=True)
v = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
print('lufs in', q['input_i'], '| voice vs music dB', [round(v(bus['vox'] * 1.25, a, a + 1.6) - v(music * .8, a, a + 1.6), 1) for a in (3.2, 8, 12.8, 16, 19, 21, 22.5)])
print('level', [round(v(mix, a, a + .5), 1) for a in np.arange(0, 31, 1)])

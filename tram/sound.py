"""Score, tram and paper sounds, and the final mix -> work/mix.wav. Reads work/plan.json, so everything follows voices.py.
An epic minor-key storm of strings, brass, choir and drums that grows with every insult, a held breath when they are caught, then a finale in the major (fluidsynth + MuseScore General)."""
import json, subprocess
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
HERE = Path(__file__).resolve().parent; W = HERE / 'work'; SR = 48000; P = json.loads((W / 'plan.json').read_text()); at, K, dur = P['at'], P['K'], P['dur']; L = K['total']; N = int(L * SR); end = lambda n: at[n] + dur[n]
rng = np.random.default_rng(5)
PROG = dict(strings=48, trem=44, pizz=45, timp=47, choir=52, horns=60, tromb=57, trumpet=56, cello=42, violin=40, bass=43, violins=49, harp=46, oboe=68); CH = {n: i + (i > 8) for i, n in enumerate(PROG)}; CH['kit'] = 9; ev = []
def add(p, n, t, d, v):
    if t < L: t = max(0, t + rng.normal(0, .004)); v = int(np.clip(v + rng.normal(0, 4), 1, 127)); ev.extend([(t, 1, CH[p], int(n), v), (t + d, 0, CH[p], int(n), 0)])
def chord(p, ns, t, d, v): [add(p, n, t, d, v) for n in ns]

def bars(a, b, want): n = max(1, round((b - a) / want)); return n, (b - a) / n
# ---- the gossip storm: four slow beats, driving low strings and war drums under a long brass theme, one more section with every insult
MIN = [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5), (0, 3, 7), (-4, 0, 3), (5, 8, 12), (-5, -1, 2)]                             # i VI III VII i VI iv V
TUNE = [[(12, 3), (14, 1)], [(15, 3), (14, 1)], [(19, 4)], [(17, 3), (14, 1)], [(15, 3), (19, 1)], [(24, 3), (22, 1)], [(20, 2), (17, 2)], [(19, 2), (23, 2)]]
def storm(a, b, key, v, level, start=0):
    n, B = bars(a, b, 2.3)
    for i in range(n):
        t = a + i * B; c = MIN[(i + start) % 8]; r = key + c[0]; e = B / 16; lo = r - 12 if r - 12 >= 46 else r
        for j in range(16): q = (0, 0, 7, 0, 3 + (c[1] - c[0] == 4), 0, 7, 0)[j % 8]; add('strings', lo + q, t + j * e, e * .9, v - (4 if j % 4 == 0 else 18)); add('cello', lo + q - 12, t + j * e, e * .9, v - (2 if j % 4 == 0 else 16))
        for j, w in ((0, 1), (6, .7), (8, .9), (14, .6)) + (((3, .5), (11, .55), (12, .7), (15, .7)) if level > 1 else ()): add('timp', 36 + r % 12, t + j * e, .8, v * w); add('kit', 41, t + j * e, .4, v * w); add('kit', 35, t + j * e, .3, v * w)
        add('bass', r - 24 + (12 if r - 24 < 28 else 0), t, B, v); chord('choir', [key + q for q in c] + [r + 12], t, B * 1.04, v - 16 + 6 * level); chord('tromb', [r - 12, r - 5], t, B * .98, v - 24 + 7 * level); level > 1 and chord('strings', [key + q + 12 for q in c], t, B * 1.03, v - 14); x = t
        for m, d in TUNE[(i + start) % 8]:
            add('horns', key + m - 12, x, d * B / 4 * 1.03, v + 2); add('horns', key + m - 24, x, d * B / 4, v - 8); level > 0 and add('violins', key + m, x, d * B / 4 * 1.03, v - 4); level > 2 and (add('violins', key + m + 12, x, d * B / 4, v), add('trumpet', key + m, x, d * B / 4, v - 8)); x += d * B / 4
def hit(t, key, v=112, m3=3): chord('strings', [key - 12, key, key + m3, key + 7, key + 12], t, .6, v); chord('horns', [key - 12, key], t, .6, v); add('timp', 36 + key % 12, t, 1, v + 8); add('kit', 49, t, 1.4, v - 30); chord('tromb', [key - 24, key - 12], t, .6, v)
A = 62
hit(0, A, 108); storm(0, at['b1'] - .05, A, 92, 1); storm(at['b1'] - .05, at['b2'], A, 86, 0, 2); storm(at['b2'], at['a3'], A, 92, 1, 2); hit(K['look2'] + .1, A + 1, 96, 4)
storm(at['a3'], K['laugh'], A + 2, 96, 2, 0); hit(K['look3'] + .1, A + 3, 100, 4); storm(K['laugh'], K['freeze'] - .1, A + 2, 104, 3, 4); hit(K['freeze'] + .02, A + 3, 124)
# caught: nothing but a low tremble, a drum for every newspaper, then the whole choir
t0 = K['pull']; chord('trem', [A - 24 + 1, A - 12 + 1], t0, K['phones'] - t0, 50); [(add('timp', 38, K['papers'] + i * .2, .5, 92 + i * 9), add('bass', 38 - 12, K['papers'] + i * .2, .3, 84 + i * 8)) for i in range(4)]
p = K['phones']; chord('choir', [50, 57, 62, 66, 69, 74], p, K['dog'] - p + .25, 112); chord('strings', [38, 50, 57, 62, 66, 74], p, K['dog'] - p + .2, 96); chord('horns', [50, 57, 62], p, K['dog'] - p, 92); add('timp', 38, p, 1, 118); add('kit', 49, p, 2.4, 92); [add('harp', 62 + q, p + .1 + i * .06, 1.2, 84) for i, q in enumerate((0, 4, 7, 12, 16, 19, 24))]
d = K['dog']; chord('strings', [50, 57, 60, 65], d + .2, K['dread'] - d - .1, 60); [add('harp', q, d + .5 + i * .07, 1, 84) for i, q in enumerate((77, 81, 84, 89))]
d = K['dread']; chord('trem', [49, 52, 58, 61], d, K['twist'] - d, 66); add('cello', 37, d, K['twist'] - d, 78); [add('timp', 37, d + i * .42, .3, 62) for i in range(4)]
# his father's nose: suddenly sincere
d = K['twist']; L2 = K['fold'] - d; B = L2 / 4
for i, c in enumerate([(50, 57, 62, 65), (46, 53, 58, 62), (43, 50, 58, 62), (45, 52, 57, 61)]): chord('strings', c, d + i * B, B * 1.05, 74); add('bass', c[0] - 12, d + i * B, B, 74); [add('harp', c[j % 4] + 12 * (j // 4), d + i * B + j * B / 6, .6, 62) for j in range(6)]
x = d
for m, q in ((69, 1), (74, 1.5), (72, .5), (70, 1), (69, 1), (67, 1), (65, .5), (67, .5), (64, 1)): add('violin', m, x, q * L2 / 8 * 1.05, 96); x += q * L2 / 8
# folding: the strings run down as far as they go
d = K['fold']; D = K['flat'] - d
for i in range(24): u = i / 24; [add(p_, n - i, d + D * u * .92, D / 20, 96) for p_, n in (('violins', 86), ('strings', 74), ('cello', 62))]
hit(K['flat'] - .02, 50, 112); chord('trem', [50, 57], K['peek'] - .1, at['a4'] - K['peek'] + .2, 44); add('violin', 69, K['peek'] + .1, .45, 76); add('violin', 70, K['peek'] + .55, .35, 72)
# and everybody leans in
d = K['lean']; E = K['end'] - d; chord('strings', [45, 52, 57, 61, 64, 67], d, E, 84); chord('choir', [57, 61, 64, 67], d, E, 88); chord('horns', [45, 52, 57], d, E, 78); [add('timp', 45, d + i * E / 22, .1, 44 + i * 3) for i in range(22)]; [add('harp', 57 + [0, 4, 7, 10][i % 4] + 12 * (i // 4), d + i * E / 14, .7, 70 + i * 2) for i in range(14)]; add('violins', 81, d, E, 86)
# ---- finale, in the major
MAJ = [(0, 4, 7), (5, 9, 12), (9, 12, 16), (7, 11, 14)]; ARIA = [[(19, 2), (16, 1), (24, 3)], [(21, 2), (24, 1), (21, 3)], [(28, 2), (26, 1), (24, 3)], [(26, 2), (23, 1), (26, 3)]]
def grand(a, b, key, v):
    n, B = bars(a, b, 1.5)
    for i in range(n):
        c = MAJ[i % 4]; t = a + i * B; e = B / 6; r = key + c[0]; add('bass', r - 24, t, B * .6, v); add('bass', r - 12, t + 4 * e, e * 2, v - 8); [add('timp', 36 + r % 12, t + j * e, .3, v * w) for j, w in ((0, 1), (4, .6), (5, .7))]
        for j, w in ((0, 1), (1, .55), (4/3, .45), (5/3, .5), (2, .8), (3, .55), (4, .85), (5, .7)): add('kit', 38, t + j * e, .06, v * .5 * w)
        chord('strings', [r - 12] + [key + q for q in c], t, B * 1.03, v - 8); chord('choir', [key + q for q in c], t, B * 1.03, v - 8); chord('horns', [key + q - 12 for q in c], t, B, v - 12); chord('tromb', [r - 12], t, B, v - 16); [add('harp', key + c[j % 3] + 12 * (j // 3), t + j * e, .5, v - 22) for j in range(6)]; x = t
        for m, d_ in ARIA[i % 4]: add('violins', key + m, x, d_ * e * 1.04, v + 6); add('violins', key + m - 12, x, d_ * e * 1.04, v - 4); add('trumpet', key + m - 12, x, d_ * e, v - 14); x += d_ * e
e = K['end']; add('kit', 49, e, 3, 104); grand(e, L - 1.5, 62, 98); chord('strings', [38, 50, 57, 62, 66, 74], L - 1.5, 1.4, 104); chord('horns', [50, 57, 62], L - 1.5, 1.4, 96); chord('choir', [62, 66, 69, 74], L - 1.5, 1.4, 100); chord('violins', [86, 90], L - 1.5, 1.4, 96); add('timp', 38, L - 1.5, 1.4, 118); add('kit', 49, L - 1.5, 1.5, 96)

mid = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000))
for p, c in CH.items():
    if p != 'kit': tr.append(mido.Message('program_change', channel=c, program=PROG[p]))
    tr.append(mido.Message('control_change', channel=c, control=91, value=64)); tr.append(mido.Message('control_change', channel=c, control=10, value=dict(violins=44, horns=46, cello=84, tromb=84, bass=74, harp=40, oboe=72, violin=54).get(p, 64)))
last = 0
for t, on, c, n, v in sorted(ev, key=lambda e: (e[0], e[1])): k = round(t * 960); tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=n, velocity=v, time=max(0, k - last))); last = max(last, k)
mid.save(W / 'score.mid'); sf3 = next(p for p in ('/usr/share/sounds/sf3/MuseScore_General.sf3', '/usr/share/sounds/sf2/FluidR3_GM.sf2') if Path(p).exists())
subprocess.run(['fluidsynth', '-ni', '-g', '.6', '-r', str(SR), '-F', str(W / 'score.wav'), sf3, str(W / 'score.mid')], check=True, capture_output=True)
mus = sf.read(W / 'score.wav')[0]; mus = np.vstack([mus, np.zeros((max(0, N - len(mus)), 2))])[:N]
ir = rng.normal(size=(int(1.4 * SR), 2)) * np.exp(-np.arange(int(1.4 * SR)) / SR * 4.6)[:, None]; ir = sosfilt(butter(2, [200, 6000], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
room = lambda x: np.stack([fftconvolve(x[:, i], ir[:, i])[:len(x)] for i in (0, 1)], 1); mus = mus + .18 * room(mus); T = np.arange(N) / SR
mus *= np.interp(T, [0, K['french'] - .1, K['french'] + .1, K['german'] + 1.2, K['freeze'], K['freeze'] + .55, K['freeze'] + .7, K['pull'], K['pull'] + .05, K['flat'] + .5, K['flat'] + .62, K['peek'] - .12, K['peek'] - .1, at['a4'] - .2, at['a4'] - .05, K['lean'] - .03, K['lean']], [1, 1, .45, .45, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, .0, .0, 1])[:, None]      # held breaths

fx = np.zeros((N, 2))
def put(x, t, g=1, pan=0.):
    x = np.atleast_2d(x.T).T; x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x; i = int(t * SR); m = min(len(x), N - i)
    if m > 0 and i >= 0: fx[i:i + m] += x[:m] * g * np.array([min(1, 1 - pan), min(1, 1 + pan)])
band = lambda n, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.normal(size=(n, 2)), axis=0); norm = lambda s: s / np.abs(s).max()
def whoosh(t, d, g, lo=250, hi=2600): n = int(d * SR); put(norm(band(n, lo, hi)) * (np.sin(np.linspace(0, np.pi, n)) ** 1.8)[:, None], t, g)
def thud(t, g, f=70, d=.3): n = int(d * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * f * u * (1 + .8 * np.exp(-u * 30))) * np.exp(-u * 16) + norm(band(n, 200, 2500))[:, 0] * .5 * np.exp(-u * 60), t, g)
def clink(t, g, f=2600):
    n = int(.5 * SR); u = np.arange(n) / SR; put(sum(a * np.sin(2 * np.pi * f * r * u) * np.exp(-u * k) for r, a, k in ((1, 1, 9), (1.53, .6, 14), (2.32, .4, 22))), t, g, rng.uniform(-.4, .4))
def crumple(t, d, g):
    n = int(d * SR); s = norm(band(n, 1200, 9000)); e = np.zeros(n)
    for i in rng.integers(0, n - 900, int(60 * d) + 8): e[i:i + 900] += np.exp(-np.arange(900) / 160) * rng.uniform(.2, 1)
    put(sosfilt(butter(2, 2600, 'low', fs=SR, output='sos'), s * np.clip(e, 0, 1.4)[:, None], axis=0), t, g * .5)
def ding(t, g, fs=(1175, 1760)):                                          # an earphone wakes up
    for i, f in enumerate(fs): n = int(.7 * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * f * u) * np.exp(-u * 7) + .3 * np.sin(4 * np.pi * f * u) * np.exp(-u * 12), t + i * .09, g)
# rolling on rails until everybody has understood
stop = K['german'] + .15; spd = np.clip(1 - (T - stop) / 1.5, 0, 1) ; fx += band(N, 60, 420) * (.020 * spd ** 1.5)[:, None] + band(N, 700, 2500) * (.0035 * spd)[:, None]
for i in range(int(stop / .78)): [thud(.3 + i * .78 + q, .075, 85, .12) for q in (0, .13)]
n = int(1.35 * SR); u = np.arange(n) / n; fq = 2100 - 500 * u + 25 * np.sin(u * 190); put((np.sin(2 * np.pi * np.cumsum(fq) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(fq * 1.503) / SR)) * np.sin(np.pi * u ** .6) ** 1.2 + norm(band(n, 1500, 5000))[:, 0] * .5 * np.sin(np.pi * u), stop + .1, .02); whoosh(stop + 1.5, .5, .16, 1500, 7000)
ding(K['look1'] + .58, .10); ding(K['ear1'] + .12, .12); ding(K['look2'] + .08, .10, (1319, 1976)); ding(K['look3'] + .04, .10, (1480, 2217)); ding(K['dog'] + .5, .12, (1760, 2349)); [ding(K['phones'] + .05 * i, .035, (1175 * 2 ** (i * 2 / 12), 1760)) for i in range(5)]
for q, l in ((K['look1'], 0), (at['b2'] + 1.15, 0), (at['a3'] + .95, 0), (K['fold'], .1), (K['lean'], 0)): whoosh(q - .06 + l, .4, .16)
for i in range(4): crumple(K['papers'] + i * .2, .38, .2); whoosh(K['papers'] + i * .2, .4, .07, 300, 2600)
thud(K['flat'] - .05, .45, 80, .3)
for i in range(8): [(crumple(K['fold'] + o + i * .07 + .14, .10, .22), thud(K['fold'] + o + i * .07 + .28, .14, 190 - 10 * i, .07)) for o in (0, .16)]
crumple(K['peek'], .3, .30); crumple(at['a4'] - .25, .32, .22)
def bark(t, g, f=620):                                                     # a very small dog
    n = int(.11 * SR); u = np.arange(n) / n; q = f * (1 + .9 * np.sin(np.pi * u)); x = np.sin(2 * np.pi * np.cumsum(q) / SR); put((np.tanh(3 * x) * .6 + norm(band(n, 800, 4000))[:, 0] * .5) * np.sin(np.pi * u) ** .7, t, g)
bark(K['look3'] + 1.0, .09, 520); bark(K['look3'] + 1.17, .10, 560); bark(K['dog'] + 1.0, .09, 760)
whoosh(K['end'] - .05, .5, .32, 250, 4000); whoosh(K['end'] + .3, .4, .2, 300, 3000); thud(at['end'] + 2.0, .4, 110, .2); bark(K['end'] + 1.35, .08, 720)

vo = np.zeros((N + 2 * SR, 2)); wet = np.zeros_like(vo); PAN = dict(a=.10, b=-.14, f1=-.2, g1=.2, n1=.12); G = dict(la=.95, lb=.85, f1=1.6, g1=1.1, b4=1.05, p1=1.08, end=1.1, a1=1.08)
for n_, t in at.items():
    x = sf.read(HERE / 'voices/cut' / f'{n_}.wav')[0]; x = x * np.interp(np.arange(len(x)) / SR + t, [K['french'] - .25, K['french'] + .05], [1, .0]) if n_ in ('la', 'lb') else x; p = PAN.get(n_, PAN.get(n_[0], 0)); i = int(t * SR); vo[i:i + len(x)] += x[:, None] * G.get(n_, 1) * np.array([1 - max(0, p), 1 + min(0, p)])
    if n_ != 'end': wet[i:i + len(x)] += x[:, None] * .10
vo = (vo + room(wet))[:N]
e = np.sqrt(np.convolve((vo ** 2).sum(1), np.ones(4800) / 4800, 'same')); k = np.clip(e / .05, 0, 1); k = sosfilt(butter(1, 2.2, fs=SR, output='sos'), k); duck = 1 - .64 * np.clip(k, 0, 1)
act = np.abs(mus).max(1) > 1e-4; mus *= .105 / np.sqrt((mus[act] ** 2).mean()); out = vo + mus * duck[:, None] + fx * .9 * (1 - .35 * np.clip(k, 0, 1))[:, None]; out[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR))[:, None] ** 1.5
sf.write(W / 'pre.wav', out, SR, subtype='FLOAT')
r = subprocess.run(['ffmpeg', '-i', str(W / 'pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(W / 'pre.wav'), '-af', f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.80:attack=4:release=80:level=0", '-ar', str(SR), str(W / 'mix.wav')], check=True); print('mix ready, was', j['input_i'], 'LUFS')

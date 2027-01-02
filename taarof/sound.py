"""Score, shop and paper sounds, and the final mix -> work/mix.wav. Reads work/plan.json, so everything follows voices.py.
An epic minor-key storm of strings, brass, choir and drums that grows with every thing he gives away, held breaths when it sinks in, then the major the moment he says the price (fluidsynth + MuseScore General)."""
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
# ---- the taarof storm: four slow beats, driving low strings and war drums under a long brass theme, one more section with every gift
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
# ---- finale, in the major
MAJ = [(0, 4, 7), (5, 9, 12), (9, 12, 16), (7, 11, 14)]; ARIA = [[(19, 2), (16, 1), (24, 3)], [(21, 2), (24, 1), (21, 3)], [(28, 2), (26, 1), (24, 3)], [(26, 2), (23, 1), (26, 3)]]
def grand(a, b, key, v):
    n, B = bars(a, b, 1.5)
    for i in range(n):
        c = MAJ[i % 4]; t = a + i * B; e = B / 6; r = key + c[0]; add('bass', r - 24, t, B * .6, v); add('bass', r - 12, t + 4 * e, e * 2, v - 8); [add('timp', 36 + r % 12, t + j * e, .3, v * w) for j, w in ((0, 1), (4, .6), (5, .7))]
        for j, w in ((0, 1), (1, .55), (4/3, .45), (5/3, .5), (2, .8), (3, .55), (4, .85), (5, .7)): add('kit', 38, t + j * e, .06, v * .5 * w)
        chord('strings', [r - 12] + [key + q for q in c], t, B * 1.03, v - 8); chord('choir', [key + q for q in c], t, B * 1.03, v - 8); chord('horns', [key + q - 12 for q in c], t, B, v - 12); chord('tromb', [r - 12], t, B, v - 16); [add('harp', key + c[j % 3] + 12 * (j // 3), t + j * e, .5, v - 22) for j in range(6)]; x = t
        for m, d_ in ARIA[i % 4]: add('violins', key + m, x, d_ * e * 1.04, v + 6); add('violins', key + m - 12, x, d_ * e * 1.04, v - 4); add('trumpet', key + m - 12, x, d_ * e, v - 14); x += d_ * e
def noble(a, b, key, v):                                                   # four broad beats in the major: choir, brass and drums, nothing that skips
    n, B = bars(a, b, 2.2)
    for i in range(n):
        c = [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)][i % 4]; t = a + i * B; r = key + c[0]; add('bass', r - 24 + (12 if r - 24 < 28 else 0), t, B, v); [add('timp', 36 + r % 12, t + j * B / 4, .8, v * w) for j, w in ((0, 1), (2, .7), (3.5, .6))]; add('kit', 35, t, .3, v)
        chord('strings', [r - 12] + [key + q for q in c] + [key + 12 + q for q in c], t, B * 1.04, v - 6); chord('choir', [key + q for q in c] + [key + 12 + c[0]], t, B * 1.04, v); chord('tromb', [r - 12, r - 5], t, B, v - 14); x = t
        for m, d in ([(7, 2), (12, 2)], [(16, 3), (14, 1)], [(12, 2), (9, 2)], [(11, 2), (14, 2)])[i % 4]: add('horns', key + m - 12, x, d * B / 4 * 1.04, v + 4); add('violins', key + m, x, d * B / 4 * 1.04, v); x += d * B / 4
A = 62
# ---- the hook: a proud major welcome that turns to stone
hit(0, A, 108, 4); noble(0, at['g2'] + .1, A, 92); t0 = at['g2'] + .1; chord('strings', [50, 57, 62, 66], t0, K['froze'] - t0, 84); chord('horns', [50, 57, 62], t0, K['froze'] - t0, 76)
hit(K['froze'], A - 1, 116); chord('trem', [A - 24, A - 12, A - 9], K['froze'] + .5, K['spain'] - K['froze'] - .5, 58); [add('timp', 38, K['froze'] + .75 + i * .55, .4, 70 + 6 * i) for i in range(4)]
storm(K['spain'], K['parade'], A, 84, 0); hit(at['a3'] + .05, A, 90)
storm(K['parade'], at['a6'] - .05, A - 2, 102, 3, 0); hit(at['a6'] + .5, A + 1, 112); storm(at['a6'] + .5, K['street'], A, 100, 3, 4); storm(K['street'], K['italy'], A + 2, 106, 3, 0)
# the carpet
storm(K['italy'], K['roll'], A + 2, 88, 1, 4); d = K['roll']; D = K['jump'] - d
for i in range(16): u = i / 16; [add(p_, n + i, d + D * u, D / 12, 92 + i) for p_, n in (('violins', 70), ('strings', 58), ('cello', 46))]
chord('trem', [62, 65, 68, 71, 74], K['jump'], K['land'] - K['jump'] - .05, 108); hit(K['land'], A - 5, 124)
# an empty shop: one cello
d = K['empty']; E = K['hug'] - d
x = d + .05
for m, q in ((57, .9), (58, .45), (57, .45), (53, .9), (52, .9)): add('cello', m, x, q * 1.05, 98); add('violin', m + 12, x, q * 1.05, 52); x += q
chord('strings', [38, 45, 50], d, E, 48)
# the word he cannot say: everything trembles and climbs
d = K['hug']; E = K['phone'] - d; hit(d, A + 1, 92); [chord('trem', [50 + i, 53 + i, 56 + i, 59 + i], d + .1 + i * E / 6, E / 6, 62 + i * 8) for i in range(6)]; [add('timp', 38, d + .15 + i * E / 18, .1, 46 + i * 4) for i in range(18)]
# Zaboonak: the light comes on
p = K['phone']; E = at['a8y'] - p; chord('choir', [57, 62, 66, 69, 74], p, E + .1, 104); chord('strings', [38, 50, 57, 62, 66], p, E + .1, 86); [add('harp', 62 + q, p + .05 + i * .06, 1.2, 88) for i, q in enumerate((0, 4, 7, 12, 16, 19, 24))]
p = at['a8y']; noble(p, K['oh'], A, 78); hit(K['oh'], A, 112, 4); chord('choir', [62, 66, 69, 74, 78], K['oh'], K['pay'] - K['oh'], 104); chord('horns', [50, 57, 62, 66], K['oh'], K['pay'] - K['oh'], 92); [add('timp', 45, K['oh'] + .3 + i * (K['pay'] - K['oh'] - .3) / 20, .1, 50 + i * 3) for i in range(20)]
noble(K['pay'], K['night'] - .1, A, 110)
# that night: warm strings, then the same words come back at him
d = K['night']; E = K['shock'] - d; B = E / 3
for i, c in enumerate([(50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 59, 62)]): chord('strings', c, d + i * B, B * 1.05, 70); add('bass', c[0] - 12, d + i * B, B, 70); [add('harp', c[j % 4] + 12 * (j // 4), d + i * B + j * B / 6, .6, 62) for j in range(6)]
x = d
for m, q in ((69, 1), (74, 1.5), (73, .5), (71, 1), (69, 1), (67, 1)): add('violin', m, x, q * E / 6 * 1.05, 92); x += q * E / 6
hit(K['shock'], A + 1, 124); chord('trem', [51, 54, 57, 60], K['shock'] + .4, at['a11'] - K['shock'] - .4, 70); storm(at['a11'], K['end'], A, 108, 3, 4)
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
def hole(a, b): return [(a - .02, 1), (a, 0), (b - .02, 0), (b, 1)]
pts = [(0, 1)] + hole(K['froze'] - .1, K['froze']) + hole(K['land'] + .5, K['empty']) + hole(K['phone'] - .12, K['phone']) + hole(K['shock'] - .1, K['shock']) + [(L, 1)]; mus *= np.interp(T, [q[0] for q in pts], [q[1] for q in pts])[:, None]      # held breaths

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
def ding(t, g, fs=(1175, 1760)):                                          # the phone speaks
    for i, f in enumerate(fs): n = int(.7 * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * f * u) * np.exp(-u * 7) + .3 * np.sin(4 * np.pi * f * u) * np.exp(-u * 12), t + i * .09, g)
def coins(t, n, g):
    for i in range(n): clink(t + i * .055 + rng.uniform(0, .03), g, rng.uniform(2200, 4200))
def bell(t, g): [clink(t + o, g, f) for o, f in ((0, 1980), (.11, 2490), (.24, 1980))]                # the shop door
bell(K['leave'] + .25, .09)
crumple(at['g2'] - .1, .3, .2); crumple(at['s2'] + .15, .35, .24); whoosh(K['leave'], .5, .14)
n = int(.5 * SR); u = np.arange(n) / SR; put(np.concatenate([norm(band(900, 1500, 8000))[:, 0] * np.exp(-np.arange(900) / 90) * a for a in (1, .7, .9, .5, .8)]), K['froze'] + .02, .22)      # his smile cracks
# footsteps and every single thing that leaves the shelves
gap = (at['a6'] - .55 - K['parade']) / 6; starts = [K['parade'] + .05 + i * gap for i in range(7)]
for i, s0 in enumerate(starts): [thud(s0 + .35 + j * .285, .06, 80, .12) for j in range(7)]
for j in range(27): r_ = starts[(j * 5 + j // 9 * 2) % 6] + ({0: 85, 1: 620, 2: 985}[j // 3 % 3] + (j % 3 - 1) * 112 + 420) / 1050; whoosh(r_ - .03, .2, .07, 500, 3800); thud(r_ + .02, .10, 110, .10)
c_ = starts[6] + 1040 / 1050; thud(c_, .5, 60, .35); crumple(c_, .3, .25); whoosh(c_, .5, .2, 200, 1800)
for i in range(4): thud(K['street'] + .2 + i * .3, .09, 130, .09)
whoosh(K['street'] + .35, 1.1, .22, 200, 2200)
# carpet: rolled, jumped, landed
n = int(1.2 * SR); put(norm(band(n, 150, 1400)) * (np.linspace(.3, 1, n) * (.6 + .4 * np.sin(np.arange(n) / SR * 60)))[:, None], K['roll'] + .1, .11); whoosh(K['jump'] - .1, .5, .26, 500, 4500); thud(K['land'], .62, 55, .45); crumple(K['land'], .3, .2)
# wind in an empty shop, and the samovar
n = int((K['hug'] - K['empty'] + .2) * SR); u = np.arange(n) / SR; put(norm(band(n, 300, 900)) * (np.sin(np.pi * u / u[-1]) * (.6 + .4 * np.sin(u * 4)))[:, None], K['empty'], .09); [crumple(K['empty'] + .25 + i * .6, .2, .09) for i in range(3)]
n = int((K['phone'] - K['hug']) * SR); u = np.arange(n) / SR; put(norm(band(n, 500, 1800)) * (np.sin(np.pi * u / u[-1]) ** 2)[:, None], K['hug'], .025); [thud(K['hug'] + .1 + o + i * .42, .3, 50, .2) for i in range(4) for o in (0, .14)]
whoosh(K['hug'] - .05, .35, .2); ding(K['phone'] + .12, .15); [ding(at[q] - .16, .07) for q in ('pd', 'ps', 'pi')]; whoosh(K['tell'], .3, .1)
for i in range(46): (i % 2 == 0) and whoosh(K['pay'] + .05 + i * .045, .22, .05, 1200, 6000)
coins(K['pay'] + .3, 30, .025); clink(K['pay'] + .15, .08, 2093)                       # ka-ching
whoosh(K['night'], .5, .16); [clink(K['night'] + .5 + i * .9, .03, 3400) for i in range(3)]; crumple(K['heart'] + .1, .25, .14)
a_ = at['a11']; [(whoosh(a_ + i * .26, .25, .12, 400, 3000), crumple(a_ + i * .26, .22, .16)) for i in range(int((K['end'] - a_) / .26))]
whoosh(K['end'] - .05, .5, .32, 250, 4000); whoosh(K['end'] + .3, .4, .2, 300, 3000); thud(at['end'] + 2.2, .4, 110, .2); clink(at['end'] + 2.3, .08, 2093)

vo = np.zeros((N + 2 * SR, 2)); wet = np.zeros_like(vo); PAN = dict(g1=.16, g2=.18, s1=.16, s2=.16, i1=.14, h1=.14, a=-.06, o1=.05, o2=.3, o3=.45, o4=-.2, g3=.14); G = dict(o2=.8, o3=.75, o4=.85, o1=1.05, end=1.1, a9=1.1, a8x=1.05, a8y=1.15, w1=1.1)
for n_, t in at.items():
    x = sf.read(HERE / 'voices/cut' / f'{n_}.wav')[0]; p = PAN.get(n_, PAN.get(n_[0], 0)); i = int(t * SR); vo[i:i + len(x)] += x[:, None] * G.get(n_, 1) * np.array([1 - max(0, p), 1 + min(0, p)])
    if n_ != 'end': wet[i:i + len(x)] += x[:, None] * .10
vo = (vo + room(wet))[:N]
e = np.sqrt(np.convolve((vo ** 2).sum(1), np.ones(4800) / 4800, 'same')); k = np.clip(e / .05, 0, 1); k = sosfilt(butter(1, 2.2, fs=SR, output='sos'), k); duck = 1 - .64 * np.clip(k, 0, 1)
act = np.abs(mus).max(1) > 1e-4; mus *= .105 / np.sqrt((mus[act] ** 2).mean()); out = vo + mus * duck[:, None] + fx * .9 * (1 - .35 * np.clip(k, 0, 1))[:, None]; out[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR))[:, None] ** 1.5
sf.write(W / 'pre.wav', out, SR, subtype='FLOAT')
r = subprocess.run(['ffmpeg', '-i', str(W / 'pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(W / 'pre.wav'), '-af', f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.80:attack=4:release=80:level=0", '-ar', str(SR), str(W / 'mix.wav')], check=True); print('mix ready, was', j['input_i'], 'LUFS')

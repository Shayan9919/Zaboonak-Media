"""Score, shop and paper sounds, and the final mix -> work/mix.wav. Reads work/plan.json, so everything follows voices.py.
An epic interrogation of strings, brass, choir and war drums that grows with everything in the suitcase, held breaths for the jar, the stamp and the bean, and the major the moment the phone speaks (fluidsynth + MuseScore General)."""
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
# ---- the hook: an interrogation. low strings, drums and a brass stab on every "what is THAT?"
hit(0, A, 112); storm(0, K['ans'], A, 88, 1); hit(at['g1'] + .95, A + 1, 108); storm(K['ans'], K['white'], A, 74, 0, 1)
storm(K['white'], K['jar'], A, 88, 1, 2); storm(K['jar'], K['open'], A + 1, 92, 1, 4)
# the lid: a held tremble, then seven years of pickle
chord('trem', [51, 54, 57, 60], K['open'], K['stink'] - K['open'], 84); hit(K['stink'], A - 1, 124); chord('choir', [61, 64, 67, 70, 73], K['stink'] + .1, K['more'] - K['stink'] - .2, 108); chord('trem', [49, 52, 55, 58], K['stink'] + .1, K['more'] - K['stink'] - .2, 92); [add('timp', 37, K['stink'] + .3 + i * .1, .1, 60 + i * 4) for i in range(10)]
# the bottomless suitcase
storm(K['more'], K['fly'], A, 82, 0, 0); storm(K['fly'], K['pot'], A, 108, 3, 0)
storm(K['pot'], K['slap'], A + 1, 84, 1, 6); hit(K['slap'] + .1, A + 1, 122); chord('trem', [51, 54, 58], K['slap'] + .5, K['conf'] - K['slap'] - .5, 60)
storm(K['conf'], K['stamp'], A - 2, 96, 2, 4); hit(K['stamp'], A - 5, 127)
# everything is lost: one cello
d = K['sad']; E = K['phone'] - d
for i, (m, q) in enumerate(((57, .34), (58, .2), (57, .2), (53, .3))): x = d + E * (0, .34, .54, .74)[i]; add('cello', m, x, E * q * 1.1, 104); add('violin', m + 12, x, E * q * 1.1, 62)
chord('strings', [38, 45, 50, 53], d, E, 54)
# Zaboonak: the light comes on
p = K['phone']; E = at['n6'] - p; chord('choir', [57, 62, 66, 69, 74], p, E + .2, 104); chord('strings', [38, 50, 57, 62, 66], p, E + .2, 86); [add('harp', 62 + q, p + .05 + i * .06, 1.2, 88) for i, q in enumerate((0, 4, 7, 12, 16, 19, 24))]
noble(at['n6'], K['melt'], A, 76)
d = K['melt']; E = K['taste'] - d
for i, c in enumerate([(47, 54, 59, 62), (43, 50, 59, 62), (45, 52, 57, 61)]): chord('strings', c, d + i * E / 3, E / 3 * 1.05, 80); chord('choir', [q + 12 for q in c[1:]], d + i * E / 3, E / 3 * 1.05, 66); add('bass', c[0] - 12 + (12 if c[0] - 12 < 33 else 0), d + i * E / 3, E / 3, 74)
x = d
for m, q in ((74, 1.5), (73, .5), (71, 1), (69, 1), (67, 1), (69, 1)): add('violin', m, x, q * E / 6 * 1.05, 100); add('cello', m - 24, x, q * E / 6 * 1.05, 76); x += q * E / 6
chord('trem', [57, 61, 64, 67, 69], K['taste'], K['float'] - K['taste'], 70); [add('timp', 45, K['taste'] + i * .05, .1, 44 + 6 * i) for i in range(12)]
hit(K['float'], A, 124, 4); noble(K['float'], K['feast'], A + 0, 114); chord('choir', [74, 78, 81], K['float'], K['feast'] - K['float'], 112)
grand(K['feast'], K['kid'] - .05, A + 3, 100)
# the hungry one
noble(K['kid'], K['freeze'] - .3, A, 90); hit(K['freeze'], A + 1, 118); chord('strings', [39, 46, 51, 54], K['freeze'] + .3, K['tip'] - K['freeze'] - .2, 76); chord('choir', [63, 66, 70], K['freeze'] + .3, K['tip'] - K['freeze'] - .2, 78)
[add('timp', 38, K['tip'] + i * .06, .1, 44 + 7 * i) for i in range(int((K['bean'] - K['tip']) / .06))]; chord('trem', [50, 53, 57, 62], K['tip'], K['bean'] - K['tip'], 86)
d = at['n8']; E = K['end'] - d; storm(d, K['end'], A, 80, 1, 4)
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
pts = [(0, 1)] + hole(K['stink'] - .1, K['stink']) + hole(K['stamp'] - .08, K['stamp']) + hole(K['phone'] - .12, K['phone']) + hole(K['float'] - .06, K['float']) + hole(K['freeze'] - .06, K['freeze']) + hole(K['bean'] + .02, at['n8'] - .05) + [(L, 1)]; mus *= np.interp(T, [q[0] for q in pts], [q[1] for q in pts])[:, None]      # held breaths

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
crumple(.05, .35, .2); [crumple(.6 + i * .5, .15, .1) for i in range(2)]; whoosh(K['white'] - .05, .3, .2); crumple(K['white'] + .05, .35, .2); whoosh(K['jar'] - .05, .3, .2); clink(K['jar'] + .2, .07, 1900)
n = int(.4 * SR); u = np.arange(n) / SR; put(norm(band(n, 700, 2600)) * (np.abs(np.sin(u * 34)) * .8)[:, None], K['open'] + .02, .10)                       # unscrewing
clink(K['stink'], .1, 1500); thud(K['stink'], .5, 90, .3); n = int(1.3 * SR); u = np.arange(n) / SR; put(norm(band(n, 300, 2400)) * (np.exp(-u * 2.4) * np.minimum(1, u * 40))[:, None], K['stink'], .26); whoosh(K['stink'] + .05, .9, .16, 500, 3500); thud(K['stink'] + .95, .25, 130, .15)
g_ = (K['full'] - .75 - K['fly'] - .05) / 12
for i in range(13): a_ = K['fly'] + .05 + i * g_; whoosh(a_, .3, .15, 500, 3800); thud(a_ + .5, .24 + .012 * i, 120 - 4 * i, .14); (i % 3 == 1) and clink(a_ + .5, .05, 2400 + 120 * i)
thud(K['full'] + .02, .45, 60, .35); clink(K['full'] + .02, .09, 1300)
thud(K['pot'] + .15, .5, 75, .3); clink(K['pot'] + .15, .1, 900)
n = int((K['phone'] - K['pot']) * SR); u = np.arange(n) / SR; put(norm(band(n, 2500, 7000)) * (.5 + .5 * (np.sin(2 * np.pi * 4.2 * u) > 0))[:, None] * np.minimum(1, (u[-1] - u) * 3)[:, None], K['pot'] + .2, .035)                       # the weight on the lid
whoosh(K['slap'] - .12, .22, .3, 500, 4500); thud(K['slap'] + .1, .6, 210, .12); clink(K['slap'] + .1, .07, 1700)
whoosh(K['stamp'] - .2, .22, .22); thud(K['stamp'], .9, 58, .5); crumple(K['stamp'], .25, .25)
ding(K['phone'] + .15, .15); whoosh(K['phone'] + .05, .7, .14); ding(at['pf'] - .16, .08); crumple(K['melt'] + .3, .2, .1)
clink(K['kind'] + .15, .1, 1100); n = int(1.2 * SR); u = np.arange(n) / SR; put(norm(band(n, 800, 4000)) * np.exp(-u * 3)[:, None], K['kind'] + .15, .12); clink(K['taste'] + .1, .06, 2900)
whoosh(K['float'], .8, .24, 300, 5000); [clink(K['float'] + .1 + i * .09, .03, 2093 * 2 ** ([0, 4, 7, 12, 16, 19][i % 6] / 12)) for i in range(16)]
[(clink(K['feast'] + .15 + i * .23 + rng.uniform(0, .08), .025, rng.uniform(2300, 4000))) for i in range(int((K['kid'] - K['feast']) / .23))]
[thud(K['kid'] + i * .13, .22, 95, .12) for i in range(5)]; whoosh(K['kid'] - .05, .5, .2); clink(K['freeze'] + .02, .03, 1500)
whoosh(K['tip'], .5, .16); [(thud(K['tip'] + .5 + i * .09, .2, 260, .07), clink(K['tip'] + .5 + i * .09, .03, 620)) for i in range(3)]; clink(K['tink'], .10, 1568); clink(K['tink'] + .26, .04, 1568)
whoosh(K['end'] - .05, .5, .32, 250, 4000); whoosh(K['end'] + .3, .4, .2, 300, 3000); thud(at['end'] + 2.2, .4, 110, .2); clink(at['end'] + 2.3, .08, 2093)

vo = np.zeros((N + 2 * SR, 2)); wet = np.zeros_like(vo); PAN = dict(g=.12, n=-.1, c1=.05, c2=.1, c3=.15, k1=-.18, n8=.1); G = dict(end=1.1, c1=1.1, c2=1.1, c3=1.1, k1=1.1, n5=1.15)
for n_, t in at.items():
    x = sf.read(HERE / 'voices/cut' / f'{n_}.wav')[0]; p = PAN.get(n_, PAN.get(n_[0], 0)); i = int(t * SR); vo[i:i + len(x)] += x[:, None] * G.get(n_, 1) * np.array([1 - max(0, p), 1 + min(0, p)])
    if n_ != 'end': wet[i:i + len(x)] += x[:, None] * .10
vo = (vo + room(wet))[:N]
e = np.sqrt(np.convolve((vo ** 2).sum(1), np.ones(4800) / 4800, 'same')); k = np.clip(e / .05, 0, 1); k = sosfilt(butter(1, 2.2, fs=SR, output='sos'), k); duck = 1 - .64 * np.clip(k, 0, 1)
act = np.abs(mus).max(1) > 1e-4; mus *= .105 / np.sqrt((mus[act] ** 2).mean()); out = vo + mus * duck[:, None] + fx * .9 * (1 - .35 * np.clip(k, 0, 1))[:, None]; out[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR))[:, None] ** 1.5
sf.write(W / 'pre.wav', out, SR, subtype='FLOAT')
r = subprocess.run(['ffmpeg', '-i', str(W / 'pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(W / 'pre.wav'), '-af', f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.80:attack=4:release=80:level=0", '-ar', str(SR), str(W / 'mix.wav')], check=True); print('mix ready, was', j['input_i'], 'LUFS')

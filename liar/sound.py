"""Score, room and table sounds, and the final mix -> work/mix.wav. Reads work/plan.json, so everything follows voices.py.
A grand minor-key tarantella that climbs a step with every lie, silence for the truth, then a big major finale (fluidsynth + MuseScore General)."""
import json, subprocess
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
HERE = Path(__file__).resolve().parent; W = HERE / 'work'; SR = 48000; P = json.loads((W / 'plan.json').read_text()); at, K, dur = P['at'], P['K'], P['dur']; L = K['total']; N = int(L * SR); end = lambda n: at[n] + dur[n]
rng = np.random.default_rng(5)
PROG = dict(strings=48, trem=44, pizz=45, timp=47, choir=52, horns=60, tromb=57, trumpet=56, cello=42, guitar=24, mando=25, accord=21, bass=43, violins=49, harp=46, tamb=0); CH = {n: i + (i > 8) for i, n in enumerate(PROG) if n != 'tamb'}; CH['kit'] = 9; ev = []
def add(p, n, t, d, v):
    if t < L: t = max(0, t + rng.normal(0, .004)); v = int(np.clip(v + rng.normal(0, 4), 1, 127)); ev.extend([(t, 1, CH[p], int(n), v), (t + d, 0, CH[p], int(n), 0)])
def chord(p, ns, t, d, v): [add(p, n, t, d, v) for n in ns]
def bars(a, b, beat=.40): n = max(1, round((b - a) / (2 * beat))); return n, (b - a) / n           # one bar of 6/8: two swinging beats
MIN = [(0, 3, 7), (7, 11, 14), (0, 3, 7), (5, 8, 12), (0, 3, 7), (7, 11, 17), (8, 12, 15), (7, 11, 14)]      # i V i iv i V VI V
TUNE = [[12, 14, 15, 14, 12, 11], [11, 12, 14, 19, 17, 14], [15, 14, 12, 19, 15, 12], [17, 15, 14, 12, 14, 15], [19, 18, 19, 24, 19, 15], [17, 15, 14, 11, 12, 14], [20, 19, 17, 15, 14, 12], [14, 12, 11, 7, 11, 14]]
def tarantella(a, b, key, v, full=0, tune=True, start=0):
    n, B = bars(a, b)
    for i in range(n):
        t = a + i * B; c = MIN[(i + start) % 8]; s = B / 6; r = key + c[0]
        add('bass', r - 24 + (12 if r - 24 < 28 else 0), t, s * 2.4, v); add('bass', r - 12 + 7 * (c[0] == 0) - (0 if c[0] < 7 else 12), t + 3 * s, s * 2.2, v - 8); add('timp', 36 + (r % 12), t, .5, v * (.75 + .15 * full))
        for j in (1, 2, 4, 5): chord('guitar', [key + q for q in c], t + j * s, s * .8, v - 14); chord('pizz', [key + q for q in c], t + j * s, s * .7, v - 22)
        chord('accord', [key + q for q in c], t, B * .96, v - 34); chord('strings', [key + q for q in c] + [r - 12], t, B * 1.02, v - 22 + 8 * full)
        for j in range(6): add('kit', 54, t + j * s, .08, v * (.72 if j % 3 == 0 else .40))
        if tune:
            for j, m in enumerate(TUNE[(i + start) % 8]): add('mando', key + 12 + m - 12, t + j * s, s * 1.1, v + 4); add('mando', key + 12 + m - 12, t + j * s + s / 2, s * .5, v - 16); (full > 0) and add('violins', key + m, t + j * s, s * 1.05, v - 6)
        if full > 1: chord('horns', [key + q - 12 for q in c], t, B * .9, v - 14); chord('tromb', [r - 24 + 12, r - 12 + 7], t, B * .5, v - 18)
def hit(t, key, v=112): chord('strings', [key - 12, key, key + 3, key + 7, key + 12], t, .5, v); chord('horns', [key - 12, key], t, .5, v); add('timp', 36 + key % 12, t, 1, v + 8); add('kit', 49, t, 1.2, v - 34); chord('tromb', [key - 24, key - 12], t, .5, v)
def suspense(a, b, key, v=58):                              # he is thinking of a lie
    chord('trem', [key, key + 3, key + 6], a, b - a, v); add('cello', key - 12, a, b - a, v)
    for i in range(int((b - a) / .4)): add('pizz', key - 12 + (i % 4), a + i * .4, .2, v + 14); add('timp', 36 + key % 12, a + i * .4, .2, v - 8)
def lie(t, key): hit(t, key + 1); [add('harp', key + 13 + i * 2, t + .05 + i * .035, .5, 84) for i in range(9)]

A = 57
tarantella(0, K['turn'], A, 92, 1); hit(0, A, 104); hit(K['turn'] + .1, A, 118); chord('trem', [A - 12, A, A + 6], K['turn'] + .1, K['son1'] - K['turn'] - .1, 60); [add('pizz', A + 12 - i, at['i1'] + i * .16, .2, 66) for i in range(6)]
suspense(K['son1'], K['lie1'], A); lie(K['lie1'], A); tarantella(K['more'], K['lazy'] - .02, A + 1, 88, 1); hit(K['pile'] + .1, A + 1, 106)
tarantella(K['lazy'], K['son2'], A + 1, 78, 0, start=4); suspense(K['son2'], K['lie2'], A + 1, 64); lie(K['lie2'], A + 1)
tarantella(K['broom'], K['son3'], A + 3, 90, 1); suspense(K['son3'], K['lie3'], A + 3, 70); lie(K['lie3'], A + 3); hit(K['lie3'] + .42, A + 4, 116)
chord('trem', [A - 9, A + 3, A + 9], K['sus'], at['g1'] - K['sus'], 74); [add('timp', 40, K['sus'] + i * .07, .08, 40 + i * 4) for i in range(int((at['g1'] - K['sus']) / .07))]; hit(K['slam'], A + 4, 124)
chord('bass', [A - 24 + 4], K['slam'], K['freeze'] - K['slam'], 74); chord('cello', [A - 12 + 4], K['phone'], K['freeze'] - K['phone'], 56); chord('trem', [A + 4, A + 11], K['phone'], K['freeze'] - K['phone'], 46); [add('harp', A + 4 + q, K['slam'] + .3 + i * .1, 1.6, 78) for i, q in enumerate((12, 16, 19, 24))]
# the truth: nothing at all, then everything at once, in the major
MAJ = [(0, 4, 7), (5, 9, 12), (0, 4, 7), (7, 11, 14), (9, 12, 16), (5, 9, 12), (7, 11, 14), (0, 4, 7)]; ARIA = [[(16, 2), (19, 1), (24, 3)], [(21, 2), (17, 1), (21, 3)], [(19, 2), (16, 1), (19, 3)], [(17, 1), (16, 1), (14, 1), (19, 3)], [(24, 2), (23, 1), (21, 3)], [(21, 1), (23, 1), (24, 1), (26, 3)], [(26, 2), (24, 1), (23, 3)], [(24, 6)]]
def grand(a, b, key, v, big=1, start=0):
    n, B = bars(a, b, .48)
    for i in range(n):
        last = i == n - 1; c = MAJ[7 if last else (i + start) % 8]; t = a + i * B; s = B / 6; r = key + c[0]; add('bass', r - 24, t, B * .5, v); add('bass', r - 24 + 7 * (c[0] == 0), t + 3 * s, B * .4, v - 6); add('timp', 36 + r % 12, t, .8, v); add('timp', 36 + r % 12, t + 5 * s, .3, v - 24)
        chord('strings', [r - 12] + [key + q for q in c], t, B * 1.03, v - 10); chord('choir', [key + q for q in c], t, B * 1.03, v - 16 + 6 * big); big and chord('horns', [key + q - 12 for q in c], t, B, v - 14); big and chord('tromb', [r - 24 + 12], t, B, v - 16)
        for j in (1, 2, 4, 5): chord('guitar', [key + q for q in c], t + j * s, s * .8, v - 18)
        for j in range(6): add('kit', 54, t + j * s, .08, v * (.66 if j % 3 == 0 else .36))
        x = t
        for m, d in ([(24, 6)] if last else ARIA[(i + start) % 8]):
            add('violins', key + m, x, d * s * 1.04, v + 6); big and add('trumpet', key + m - 12, x, d * s, v - 18)
            for j in range(int(d * 2)): add('mando', key + m, x + j * s / 2, s * .5, v - 8 - 8 * (j % 2))
            x += d * s
g = at['i3']; add('kit', 49, g, 3, 96); [add('harp', 48 + i * 2 + (i > 2), g - .3 + i * .03, .8, 80) for i in range(10)]
grand(g, K['friends'], 60, 92, 1); grand(K['friends'], K['crush'], 60, 84, 0, 4)
t = K['crush']; [add('violins', 84 - i, t + i * (K['ball'] - t) / 22, .09, 92) for i in range(22)]; [add('cello', 60 - i, t + i * (K['ball'] - t) / 22, .09, 88) for i in range(22)]; hit(K['ball'], 57, 112); add('pizz', 45, at['s4'] + .1, .4, 84); add('accord', 57, at['s4'], .9, 62); add('accord', 60, at['s4'], .9, 58)
e = K['end']; grand(e, L - 1.5, 62, 100, 1); add('kit', 49, e, 3, 104); chord('strings', [38, 50, 57, 62, 66, 74], L - 1.5, 1.4, 104); chord('horns', [50, 57, 62], L - 1.5, 1.4, 96); chord('choir', [62, 66, 69], L - 1.5, 1.4, 90); add('timp', 38, L - 1.5, 1.4, 118); add('kit', 49, L - 1.5, 1.5, 96)

mid = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000))
for p, c in CH.items():
    if p != 'kit': tr.append(mido.Message('program_change', channel=c, program=PROG[p]))
    tr.append(mido.Message('control_change', channel=c, control=91, value=64)); tr.append(mido.Message('control_change', channel=c, control=10, value=dict(violins=44, horns=46, cello=84, tromb=84, bass=74, mando=84, guitar=40, accord=54, harp=40).get(p, 64)))
last = 0
for t, on, c, n, v in sorted(ev, key=lambda e: (e[0], e[1])): k = round(t * 960); tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=n, velocity=v, time=max(0, k - last))); last = max(last, k)
mid.save(W / 'score.mid'); sf3 = next(p for p in ('/usr/share/sounds/sf3/MuseScore_General.sf3', '/usr/share/sounds/sf2/FluidR3_GM.sf2') if Path(p).exists())
subprocess.run(['fluidsynth', '-ni', '-g', '.6', '-r', str(SR), '-F', str(W / 'score.wav'), sf3, str(W / 'score.mid')], check=True, capture_output=True)
mus = sf.read(W / 'score.wav')[0]; mus = np.vstack([mus, np.zeros((max(0, N - len(mus)), 2))])[:N]
ir = rng.normal(size=(int(1.4 * SR), 2)) * np.exp(-np.arange(int(1.4 * SR)) / SR * 4.6)[:, None]; ir = sosfilt(butter(2, [200, 6000], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
room = lambda x: np.stack([fftconvolve(x[:, i], ir[:, i])[:len(x)] for i in (0, 1)], 1); mus = mus + .18 * room(mus); T = np.arange(N) / SR
mus *= np.interp(T, [0, K['freeze'] - .02, K['freeze'] + .06, at['i3'] - .32, at['i3'] - .3], [1, 1, 0, 0, 1])[:, None]                                  # total silence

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
    put(s * np.clip(e, 0, 1.4)[:, None], t, g)
def boing(t, d, g, f0=140, f1=620):                                                                   # the nose slides out like stretched paper
    n = int(d * SR); u = np.arange(n) / n; f = f0 + (f1 - f0) * u ** .6 + 40 * np.sin(u * 60) * (1 - u); s = np.sin(2 * np.pi * np.cumsum(f) / SR); put((s + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * u ** .5) ** .6, t, g); crumple(t, d, g * 1.6)
amb = band(N, 200, 1500) * .0045; fx += amb
for k in ('son1', 'son2', 'son3', 'pile', 'broom', 'crush', 'ball'): whoosh(K[k] - .06, .4, .18)
whoosh(K['turn'] + .08, .26, .34, 400, 5000); clink(.0, .05); clink(.12, .04, 3100)
boing(K['lie1'], .32, .13); boing(K['lie2'], .40, .14, 130, 760); boing(K['lie3'], .50, .16, 120, 980); thud(K['lie3'] + .2, .3, 150, .15)
for k, z in (('lie1', .12), ('lie2', .12), ('lie3', .16)): thud(K[k] + z + .08, .42, 95, .22)
for j in range(4): thud(K['pile'] + .02 + (j + 1) * .17, .34, 120 - j * 8, .2); clink(K['pile'] + .02 + (j + 1) * .17, .03, 2300)
thud(K['slam'], .75, 62, .5); [clink(K['slam'] + .02 + i * .05, .07, 2200 + i * 350) for i in range(5)]
for i, f in enumerate((587, 880, 1175)): n = int(.6 * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * f * u) * np.exp(-u * 7), K['slam'] + .3 + i * .09, .09)
# silence: a clock, one rolling meatball, one unimpressed cat
r = K['roll']; [put(np.sin(2 * np.pi * (2300 if i % 2 else 1900) * np.arange(900) / SR) * np.exp(-np.arange(900) / 130), K['freeze'] + .35 + i * .5, .07) for i in range(int((at['i3'] - K['freeze'] - .6) / .5))]
n = int(1.0 * SR); u = np.arange(n) / n; put(norm(band(n, 90, 420)) * (u * .8 + .2)[:, None] * (.55 + .45 * np.sin(2 * np.pi * (5 * u + 5 * u ** 2)))[:, None], r, .16); n = int(.55 * SR); u = np.arange(n) / n; put(np.sin(2 * np.pi * np.cumsum(1250 - 800 * u) / SR) * np.sin(np.pi * u) ** .5, r + 1.0, .05)
thud(r + 1.556, .40, 105, .25); thud(r + 1.856, .2, 120, .2)
for i in range(2): n = int(.09 * SR); put(norm(band(n, 1500, 6000)) * np.hanning(n)[:, None], K['cat'] + .62 + i * .16, .06)
whoosh(K['cat'] + 1.06, .22, .10, 600, 4000); crumple(K['crush'], K['ball'] - K['crush'], .42); thud(K['ball'], .4, 90, .25); thud(K['ball'] + .52, .16, 100, .15)
thud(at['a2'] + 1.3, .3, 180, .15); whoosh(K['end'] - .05, .5, .35, 250, 4000); whoosh(K['end'] + .35, .4, .2, 300, 3000); [clink(K['end'] + .72 + i * .06, .05, 2000 + i * 500) for i in range(3)]

vo = np.zeros((N + 2 * SR, 2)); wet = np.zeros_like(vo); PAN = dict(m=.12, i=-.15, d1=-.1, g1=.2); G = dict(i3=1.05, l1=.8, s4=.95, a1=1.05, a2=1.05, end=1.1, s1=1.05, s2=1.05, s3=1.05)
for n_, t in at.items():
    x = sf.read(HERE / 'voices/cut' / f'{n_}.wav')[0]; p = PAN.get(n_, PAN.get(n_[0], 0)); i = int(t * SR); vo[i:i + len(x)] += x[:, None] * G.get(n_, 1) * np.array([1 - max(0, p), 1 + min(0, p)])
    if n_ != 'end': wet[i:i + len(x)] += x[:, None] * .10
lx = sf.read(HERE / 'voices/cut/l1.wav')[0]
for r_, t, g_, p in ((1.12, .55, .45, -.4), (.93, .85, .4, -.2)): x = resample_poly(lx, 100, int(100 * r_)); i = int((at['l1'] + t) * SR); wet[i:i + len(x)] += x[:, None] * g_ * .3; vo[i:i + len(x)] += x[:, None] * g_ * np.array([1, 1 + p])        # the others laugh along
vo = (vo + room(wet))[:N]
e = np.sqrt(np.convolve((vo ** 2).sum(1), np.ones(4800) / 4800, 'same')); k = np.clip(e / .05, 0, 1); k = sosfilt(butter(1, 2.2, fs=SR, output='sos'), k); duck = 1 - .64 * np.clip(k, 0, 1)
act = np.abs(mus).max(1) > 1e-4; mus *= .105 / np.sqrt((mus[act] ** 2).mean()); out = vo + mus * duck[:, None] + fx * .9 * (1 - .35 * np.clip(k, 0, 1))[:, None]; out[-int(.7 * SR):] *= np.linspace(1, 0, int(.7 * SR))[:, None] ** 1.5
sf.write(W / 'pre.wav', out, SR, subtype='FLOAT')
r = subprocess.run(['ffmpeg', '-i', str(W / 'pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(W / 'pre.wav'), '-af', f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.80:attack=4:release=80:level=0", '-ar', str(SR), str(W / 'mix.wav')], check=True); print('mix ready, was', j['input_i'], 'LUFS')

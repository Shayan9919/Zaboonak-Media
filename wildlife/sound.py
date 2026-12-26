"""Score, forest sounds and the final mix -> work/mix.wav. Reads work/plan.json, so everything follows voices.py.
Drums and strings of a nature documentary, played by a sampled orchestra (fluidsynth + MuseScore General)."""
import json, subprocess
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
HERE = Path(__file__).resolve().parent; W = HERE / 'work'; SR = 48000; P = json.loads((W / 'plan.json').read_text()); at, K, dur = P['at'], P['K'], P['dur']; L = K['total']; N = int(L * SR)
rng = np.random.default_rng(7); PC = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
num = lambda s: s if isinstance(s, int) else 12 * (int(s[-1]) + 1) + PC[s[0]] + s.count('#') - s[1:].count('b')
PROG = dict(strings=48, trem=44, pizz=45, timp=47, choir=52, horns=60, tromb=57, cello=42, pan=75, kalimba=108, marimba=12, taiko=116, bass=43, violins=49, harp=46); CH = {n: i + (i > 8) for i, n in enumerate(PROG)}; CH['kit'] = 9; ev = []
def add(p, n, t, d, v):
    if t < L: t = max(0, t + rng.normal(0, .005)); v = int(np.clip(v + rng.normal(0, 4), 1, 127)); ev.extend([(t, 1, CH[p], num(n), v), (t + d, 0, CH[p], num(n), 0)])
def chord(p, ns, t, d, v):
    for n in ns.split(): add(p, n, t, d, v)
def bars(a, b, beat=.6): n = max(1, round((b - a) / (4 * beat))); return n, (b - a) / n
def groove(t, B, v, full=1):                                       # hand drums and shaker
    s = B / 16
    for i, w in {0: 1, 3: .55, 6: .8, 8: .5, 10: .75, 11: .45, 14: .6}.items(): add('taiko', 'd2' if i in (0, 6) else 'a2', t + i * s, .3, v * w)
    if full:
        for i in range(16): add('kit', 70, t + i * s, .05, v * (.62 if i % 4 == 0 else .38))
        for i in (2, 5, 7, 12, 13, 15): add('kit', 63 if i % 2 else 64, t + i * s, .1, v * .55)

# 1. the forest opens: one deep hit, then drums, low strings and a pan flute
add('taiko', 'd1', 0, 2, 122); add('timp', 'd2', 0, 2, 105); chord('strings', 'd2 a2 d3', 0, 4, 74); add('kit', 49, 0, 2, 64)
n, B = bars(0, K['herd'])
for i in range(n): groove(i * B, B, 74 + 6 * i); chord('strings', ['d2 a2 d3 f3', 'bb1 f2 d3', 'c2 g2 e3', 'd2 a2 f3'][i % 4], i * B, B + .2, 62 + i * 4); chord('cello', ['d3', 'bb2', 'c3', 'a2'][i % 4], i * B, B, 78)
for q, m, d in [('d5', .5, 1), ('f5', 1.5, .5), ('e5', 2, .5), ('d5', 2.5, .5), ('a4', 3, 1.8), ('c5', 5, .7), ('d5', 5.7, 1.2)]: add('pan', q, m * K['herd'] / 7.2, d, 82)
# 2. the species: kalimba and plucked strings
n, B = bars(K['herd'], K['lion']); a = K['herd']
for i in range(n):
    c = [('d3', 'f4 a4 d5 a4 e5 d5 a4 f4'), ('bb2', 'f4 bb4 d5 bb4 f5 d5 bb4 f4'), ('g2', 'g4 bb4 d5 bb4 e5 d5 bb4 g4'), ('a2', 'e4 a4 c#5 a4 e5 c#5 a4 g4')][i % 4]; t = a + i * B; groove(t, B, 70); add('pizz', c[0], t, .5, 92); add('pizz', c[0], t + B * 3 / 8, .4, 74); add('bass', num(c[0]) - 12, t, B * .9, 62)
    for j, m in enumerate(c[1].split()): add('kalimba', m, t + j * B / 8, .5, 78); add('pizz', num(m) - 12, t + j * B / 8, .2, 48)
    chord('strings', ['f3 a3 d4', 'f3 bb3 d4', 'g3 bb3 d4', 'g3 a3 c#4'][i % 4], t, B + .1, 46)
# 3. the lion: low brass
n, B = bars(K['lion'], K['nod']); a = K['lion']
for i in range(n):
    t = a + i * B; groove(t, B, 92); chord('tromb', ['d2 a2', 'eb2 bb2', 'd2 a2'][i % 3], t, B * .9, 66 + i * 4); chord('horns', ['d3 f3', 'eb3 g3', 'd3 f#3'][i % 3], t, B * .9, 76 + i * 8); add('timp', 'd2', t, 1, 100); add('timp', 'a1', t + B * .75, .6, 84)
    for j in range(8): add('strings', ['d3', 'eb3', 'd3'][i % 3], t + j * B / 8, .16, 74 + (14 if j % 4 == 0 else 0))
# 4. he nods: almost nothing, tiptoeing
n, B = bars(K['nod'], K['laugh']); a = K['nod']
for i in range(n):
    for j, m in enumerate('d3 a3 f3 a3 d3 bb3 e3 c#4'.split()): add('pizz', m, a + i * B + j * B / 8, .2, 78 if j % 2 == 0 else 60)
    add('bass', 'd2', a + i * B, B * .5, 60); chord('trem', 'a4 d5', a + i * B, B, 34)
for t in (at['n4b'] + .35, at['n4b'] + 1.25): add('marimba', 'd4', t + .1, .3, 96); add('marimba', 'a3', t + .3, .3, 90)
# 5. everybody laughs; then the music stops and he laughs alone
n, B = bars(K['laugh'], K['late'] + .1)
groove(K['laugh'], B, 92); chord('marimba', 'd4 f#4 a4', K['laugh'], .4, 88); chord('pizz', 'd3 a3 f#4', K['laugh'] + B / 2, .3, 90); chord('pizz', 'd3 a3 d4', K['late'] + .1, .3, 96)
# 6. danger
t = K['danger']; add('taiko', 'd1', t, 2, 127); add('timp', 'd2', t, 2, 124); add('kit', 49, t, 2, 84); chord('trem', 'd3 ab3 d4', t, 1.1, 92); chord('horns', 'ab3 d4', t, .5, 84)
f, h, e = K['freeze'], K['hide'], K['ear']; chord('trem', 'eb5 d5 a4', f, e - f - .2, 58); chord('bass', 'd2', f, e - f, 70)
for i in range(int((e - f) / .8)): add('taiko', 'd1', f + i * .8, .3, 92); add('taiko', 'd1', f + i * .8 + .2, .3, 66)
for i in range(6): add('pizz', num('d5') - i * 2, h + .1 + i * .06, .1, 80)
# 7. the earphone: warm light
chord('strings', 'd3 a3 e4', e, 1.4, 50); chord('choir', 'a3 d4 e4', e + .5, 2.2, 48)
for i, m in enumerate('d4 a4 d5 e5 f#5 a5 d6'.split()): add('harp', m, e + .8 + i * .09, 1.5, 76)
n, B = bars(K['app'], K['lost']); a = K['app']
prog = [('d2', 'f#3 a3 d4', 'd4 f#4 a4 d5'), ('g2', 'g3 b3 d4', 'd4 g4 b4 d5'), ('b1', 'f#3 b3 d4', 'd4 f#4 b4 d5'), ('a1', 'e3 a3 c#4', 'c#4 e4 a4 c#5')]
def warm(t, B, c, v, dr=0):
    add('bass', c[0], t, B, v); chord('strings', c[1], t, B + .15, v)
    for j in range(8): add('harp', c[2].split()[j % 4], t + j * B / 8, .8, v + 8); add('pizz', c[2].split()[j % 4], t + j * B / 8, .2, v)
    if dr: groove(t, B, dr)
for i in range(n): warm(a + i * B, B, prog[i % 4], 58)
n, B = bars(K['lost'], K['hand']); a = K['lost']
for i in range(n): warm(a + i * B, B, prog[(i + 2) % 4], 66 + i * 6, 62 + i * 14)
# 8. he raises his hand: held breath, then the whole orchestra
g, E = K['gold'] + .45, K['end']; chord('trem', 'a4 e5 a5', K['hand'], g - K['hand'], 66)
for i in range(14): add('timp', 'a1', g - .75 + i * .053, .06, 40 + i * 6); add('kit', 49 if i == 13 else 59, g - .75 + i * .053, .3, 24 + i * 5)
n, B = bars(g, E + .1)
FULL = [('d2', 'd3 a3', 'f#4 a4 d5'), ('g2', 'g3 d4', 'g4 b4 d5'), ('a2', 'a3 e4', 'a4 c#5 e5')]
def tutti(t, B, c, v):
    add('timp', num(c[0]), t, 1.4, v + 6); add('taiko', 'd1', t, 1, v + 8); add('bass', num(c[0]), t, B, v); chord('tromb', c[1], t, B, v - 8); chord('horns', c[1], t, B, v); chord('strings', c[1] + ' ' + c[2], t, B + .1, v); chord('choir', c[2], t, B + .1, v - 6); groove(t, B, v - 6)
for i in range(n): tutti(g + i * B, B, FULL[i % 3 if i < n - 1 else 2], 104)
for m, o, d in [('a5', 0, .75), ('f#5', .75, .25), ('d6', 1, 1), ('b5', 2, .5), ('a5', 2.5, .5), ('e6', 3, 1)]: add('violins', m, g + o * (E + .1 - g) / 4, d * (E + .1 - g) / 4 + .1, 116); add('violins', num(m) - 12, g + o * (E + .1 - g) / 4, d * (E + .1 - g) / 4 + .1, 104)
add('kit', 49, g, 3, 100)
# 9. the last page
a = E + .1; tutti(a, 2.3, ('d2', 'd3 a3', 'f#4 a4 d5'), 94); add('kit', 49, a, 3, 84); tail = (L - .2 - a - 2.3) / 2
warm(a + 2.3, tail, prog[1], 66, 58); chord('horns', 'g3 b3 d4', a + 2.3, tail, 66); chord('strings', 'd2 a2 d3 f#3 a3 d4', a + 2.3 + tail, tail, 84); chord('horns', 'd3 a3 f#4', a + 2.3 + tail, tail, 74); chord('choir', 'a3 d4 f#4', a + 2.3 + tail, tail, 66); add('timp', 'd2', a + 2.3 + tail, 2, 100); add('taiko', 'd1', a + 2.3 + tail, 2, 112)
for m, o, d in [('d5', .2, .9), ('f#5', 1.1, .5), ('a5', 1.6, .8), ('b5', 2.3, .7), ('a5', 2.3 + tail * .6, .6), ('f#5', 2.3 + tail, tail)]: add('violins', m, a + o, d + .1, 88)

mid = mido.MidiFile(ticks_per_beat=480); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000))
for p, c in CH.items():
    if p != 'kit': tr.append(mido.Message('program_change', channel=c, program=PROG[p]))
    tr.append(mido.Message('control_change', channel=c, control=91, value=70)); tr.append(mido.Message('control_change', channel=c, control=10, value=dict(violins=44, horns=46, cello=84, tromb=84, bass=80, kalimba=50, marimba=78, harp=40).get(p, 64)))
last = 0
for t, on, c, n, v in sorted(ev, key=lambda e: (e[0], e[1])): k = round(t * 960); tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=n, velocity=v, time=max(0, k - last))); last = max(last, k)
mid.save(W / 'score.mid'); sf3 = next(p for p in ('/usr/share/sounds/sf3/MuseScore_General.sf3', '/usr/share/sounds/sf2/FluidR3_GM.sf2') if Path(p).exists())
subprocess.run(['fluidsynth', '-ni', '-g', '.6', '-r', str(SR), '-F', str(W / 'score.wav'), sf3, str(W / 'score.mid')], check=True, capture_output=True)
mus = sf.read(W / 'score.wav')[0]; mus = np.vstack([mus, np.zeros((max(0, N - len(mus)), 2))])[:N]
ir = rng.normal(size=(int(1.9 * SR), 2)) * np.exp(-np.arange(int(1.9 * SR)) / SR * 3.6)[:, None]; ir = sosfilt(butter(2, [200, 6000], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
room = lambda x: np.stack([fftconvolve(x[:, i], ir[:, i])[:len(x)] for i in (0, 1)], 1)
mus = mus + .22 * room(mus)

fx = np.zeros((N, 2)); T = np.arange(N) / SR
def put(x, t, g=1, pan=0.):
    x = np.atleast_2d(x.T).T; x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x; i = int(t * SR); m = min(len(x), N - i)
    if m > 0 and i >= 0: fx[i:i + m] += x[:m] * g * np.array([min(1, 1 - pan), min(1, 1 + pan)])
band = lambda n, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.normal(size=(n, 2)), axis=0)
# the forest: air, crickets, birds
amb = band(N, 300, 1800) * .010 * (1 + .4 * np.sin(T * .7))[:, None]
for f0, r, p in ((4300, 13, .35), (5100, 9.5, .7)): c = np.sin(2 * np.pi * f0 * T) * np.clip(np.sin(2 * np.pi * r * T), 0, 1) ** 2 * (np.sin(2 * np.pi * T / 2.7 + p * 9) > -.2); amb += np.stack([c * p, c * (1 - p)], 1) * .010
stop = lambda t: np.interp(t, [0, K['freeze'] - .05, K['freeze'], K['ear'], K['ear'] + 1, K['end'], K['end'] + 1], [1, 1, .15, .15, 1, 1, .3]); fx += amb * stop(T)[:, None]
def chirp(t, f, k, g, pan):
    for j in range(k): n = int(.09 * SR); u = np.arange(n) / n; put(np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(u * 5 + j)) / SR)) * np.sin(np.pi * u) ** 2, t + j * .13, g, pan)
for i in range(26):
    t = rng.uniform(0, L - 4)
    if not K['freeze'] < t < K['ear'] + 1: chirp(t, rng.uniform(1900, 3600), rng.integers(2, 5), .022, rng.uniform(-.9, .9))
# he laughs alone: only a cricket answers
for j in range(3): n = int(.05 * SR); [put(np.sin(2 * np.pi * 4600 * np.arange(n) / SR) * np.hanning(n), K['danger'] - .55 + j * .07, .05) for _ in (0,)]
def whoosh(t, d, g, lo=250, hi=2600): n = int(d * SR); s = band(n, lo, hi); put(s / np.abs(s).max() * (np.sin(np.linspace(0, np.pi, n)) ** 1.8)[:, None], t, g)
for k in ('meet', 'parrot', 'fox', 'panda', 'lion', 'late', 'hide', 'lost', 'hand'): whoosh(K[k] - .1, .6, .20); whoosh(K[k], .5, .06, 2500, 9000)
whoosh(0, 2.6, .22, 180, 1700); whoosh(K['end'] - .05, 1.2, .5, 250, 3000); whoosh(K['end'] + .05, .9, .22, 2000, 9000); whoosh(at['n8c'], 2.4, .16, 500, 4200)
def rustle(t, g=.10): n = int(.24 * SR); s = band(n, 1100, 7500); g_ = np.interp(np.arange(n), np.linspace(0, n, 14), rng.random(14)); put(s / np.abs(s).max() * (np.hanning(n) * g_)[:, None], t, g)
for n_ in at: rustle(at[n_] - .06, .07 if n_[0] == 'n' else .14)
for t in (at['n1d'] + .35, at['n3a'] + .5, K['app'] + .15): rustle(t, .22)
n = int(.10 * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * 900 * u) * np.exp(-u * 60), K['ear'] + 1.25, .22)
for i, f in enumerate((587, 880, 1175)): n = int(.6 * SR); u = np.arange(n) / SR; put(np.sin(2 * np.pi * f * u) * np.exp(-u * 7), K['ear'] + 1.4 + i * .10, .10)
# a growl under the lion's voice
for n_ in ('de1', 'de2', 'de3'): n = int((dur[n_] + .25) * SR); u = np.arange(n) / SR; f = 62 + 14 * np.sin(u * 4); s = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 27 * u)) + band(n, 90, 600)[:, 0] * .5; s = sosfilt(butter(2, 360, 'low', fs=SR, output='sos'), s); put(s * np.hanning(n) ** .5, at[n_] - .1, .06 if n_ != 'de2' else .08)

vo = np.zeros((N + 2 * SR, 2)); rd = lambda n: sf.read(HERE / 'voices/cut' / f'{n}.wav')[0]
def say(x, t, g, pan=0.): i = int(t * SR); vo[i:i + len(x)] += x[:, None] * g * np.array([1 - max(0, pan), 1 + min(0, pan)])
G = dict(de1=1.15, de2=1.55, de3=1.15, laugha=.9, ich=1.1); PAN = dict(es=-.35, zh=-.35, fr=.35, de1=.15, de2=.1, de3=.1); wet = np.zeros_like(vo)
for n_, t in at.items():
    x = rd(n_); say(x, t, G.get(n_, 1.), PAN.get(n_, 0))
    if n_[0] != 'n' and n_[0] != 'a': i = int(t * SR); wet[i:i + len(x)] += x[:, None] * (.20 if n_[:2] != 'de' else .32)
h = rd('herd')
for r, t, g, p in ((1, .0, .75, -.4), (.8, .12, .6, .4), (.66, .2, .7, -.3), (.9, .75, .5, .3), (.72, .85, .5, -.2)): say(resample_poly(h, 100, int(100 * r)), K['laugh'] + t, g, p)        # one giggle, sung by the whole class
for r, t, g, p in ((1, .0, .35, -.4), (.72, .1, .35, .3)): say(resample_poly(h, 100, int(100 * r)), at['n8c'] + dur['n8c'] + t, g, p)
vo = (vo + room(wet))[:N]

e = np.sqrt(np.convolve((vo ** 2).sum(1), np.ones(4800) / 4800, 'same')); k = np.clip(e / .05, 0, 1); k = sosfilt(butter(1, 2.2, fs=SR, output='sos'), k); duck = 1 - .60 * np.clip(k, 0, 1)
solo = np.interp(T, [0, at['laugha'] - .5, at['laugha'] - .3, K['danger'] - .02, K['danger']], [1, 1, .0, .0, 1])         # silence around his late laugh
mus *= .115 / np.sqrt((mus ** 2).mean()); out = vo * 1.0 + (mus * solo[:, None] + fx * .9) * duck[:, None]; out[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None] ** 1.5
sf.write(W / 'pre.wav', out, SR, subtype='FLOAT')
r = subprocess.run(['ffmpeg', '-i', str(W / 'pre.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(W / 'pre.wav'), '-af', f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.80:attack=4:release=80:level=0", '-ar', str(SR), str(W / 'mix.wav')], check=True); print('mix ready, was', j['input_i'], 'LUFS')

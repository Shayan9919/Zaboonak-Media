"""Game-style score that speeds up with every yes, sound effects and mix, all made here (fluidsynth + MuseScore General, and numpy). Writes out/yes/mix.wav at -14 LUFS."""
import json, subprocess, tempfile
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
HERE = Path(__file__).resolve().parent; OUT = HERE.parent / 'out/yes'; OUT.mkdir(parents=True, exist_ok=True)
T = json.loads(subprocess.check_output(['node', '-e', f"console.log(JSON.stringify(require('{HERE}/timeline.js').T))"])); S = T['say']; D = {k: v['d'] for k, v in json.loads((HERE / 'voices/voices.js').read_text().split('VOICES=')[1]).items()}
SR, N = 48000, int(T['total'] * 48000); SF = '/usr/share/sounds/sf3/MuseScore_General.sf3'; rng = np.random.default_rng(11); parts = {}
PC = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11); num = lambda s: s if isinstance(s, (int, np.integer)) else 12 * (int(s[-1]) + 1) + PC[s[0]] + s.count('#') - s[1:].count('b')
def add(p, n, t, d, v): parts.setdefault(p, []).append((int(num(n)), max(0, t + rng.normal(0, .004)), d, int(np.clip(v + rng.normal(0, 3), 1, 127))))
def tune(p, t0, b, seq, v, up=0):   # "note:beats note:beats", r = rest
    t = t0
    for q in seq.split():
        n, d = q.split(':'); d = float(d)
        if n != 'r': add(p, num(n) + up, t, d * b * .92, v)
        t += d * b
# ---------- the tune: one cheerful melody. Every yes lifts the key, speeds it up and adds players, until it falls over itself
CH = dict(I=(0, (4, 7, 12)), vi=(-3, (0, 4, 9)), IV=(5, (5, 9, 12)), V=(-5, (2, 7, 11)))   # bass, chord, in semitones above the key
MEL = [('I', '7:.5 4:.5 7:.5 12:.5 11:.5 9:.5 7:1'), ('vi', '9:.5 9:.5 12:.5 9:.5 7:.5 4:.5 0:1'), ('IV', '9:.5 5:.5 9:.5 12:.5 14:.5 12:.5 9:1'), ('V', '11:.5 11:.5 14:.5 11:.5 7:.5 11:.5 14:1')]
def seq(p, t0, b, s, key, v, up=0, end=99):
    t = t0
    for q in s.split():
        n, d = q.split(':'); d = float(d) * b
        if n != 'r' and t < end - .03: add(p, key + int(n) + up, t, d * .86, v)
        t += d
def level(t0, t1, b, key, lv, v=88):
    t, i = t0, 0
    while t < t1 - .05:
        ch, mel = MEL[i % 4]; bass, tri = CH[ch]; seq('square', t, b, mel, key, v - 4, 12, t1)
        if lv >= 1: seq('accordion', t, b, mel, key, v - 8, 0, t1); seq('xylo', t, b, mel, key, v - 6, 24, t1)
        if lv >= 2: seq('clarinet', t, b, mel, key, v - 4, 12, t1); seq('trumpet', t, b, mel, key, v - 14, 0, t1)
        for k in range(8):   # eighth notes
            u = t + k * b / 2
            if u > t1 - .03: break
            if k % 2 == 0: add('chipbass', key - 24 + bass + (0 if k % 4 == 0 else 7), u, b * .42, v + 8); lv >= 2 and add('tuba', key - 24 + bass + (0 if k % 4 == 0 else 7), u, b * .4, v); add('kit', 36 if k % 4 == 0 else 38, u, .1, v - 4 if lv else v - 26)
            else: [add('pizz', key + x, u, b * .3, v - 4) for x in tri]; lv >= 1 and [add('accordion', key + x, u, b * .25, v - 22) for x in tri]
            add('kit', 42, u, .05, v - 36 + 8 * lv)
            if lv >= 3: add('kit', 42, u + b / 4, .05, v - 26); add('snare', 38, u + b / 4, .05, v - 30); add('spiccato', key + tri[k % 3] + 12, u, b * .2, v - 4); add('spiccato', key + tri[(k + 1) % 3] + 12, u + b / 4, b * .2, v - 8)
        if lv >= 3: seq('piccolo', t, b, ' '.join(f'{tri[j % 3] + (12 if j % 6 > 2 else 0)}:.25' for j in range(16)), key, v - 8, 24, t1); [add('horns', key - 12 + x, t, b * 3.6, v - 12) for x in tri]
        t += 4 * b; i += 1
level(.02, 3.8, .475, 60, 0); level(5.0, S['pizza'], .43, 60, 0)
level(S['pizza'] + .02, T['boxes'], .4437, 62, 1); level(11.0, S['dogs'], .35, 62, 1)
level(S['dogs'] + .02, T['burst'], .369, 64, 2); level(T['burst'] + .5, 18.3, .35, 66, 3, 96)
[add('piccolo', 78 + i, T['burst'] + i * .055, .06, 80 + i * 2) for i in range(9)]; [add('snare', 38, T['burst'] + i * .055, .05, 60 + i * 6) for i in range(9)]
for i in range(12): add('xylo', 74 + [0, 2, 4, 5, 7, 9, 11, 12, 14, 16, 17, 19][i], T['boxes'] + i * T['boxStep'], .1, 88 + i * 2); add('pizz', 50 + i, T['boxes'] + i * T['boxStep'], .1, 84)
for i in range(8): add('pizz', 57 + [0, 1, 0, 1, 3, 1, 0, -1][i], T['cloud'][0] + .1 + i * .11, .1, 84); add('xylo', 81 + i, T['cloud'][0] + .1 + i * .11, .1, 70)
# the official's question: everyone holds their breath
for i in range(4): add('strem', 57, 18.4 + i * .5, .5, 58 + i * 9); add('strem', 63, 18.4 + i * .5, .5, 54 + i * 9); add('timpani', 45, 18.45 + i * .5, .2, 74 + i * 9); add('pizz', 57 + i, 18.7 + i * .5, .1, 78)
# paused: quiet, warm
t = T['phone'] + .15
for i, (n, tr) in enumerate(((53, (57, 60, 64)), (55, (59, 62, 67)))): add('cello', n - 12, t + i * 1.6, 1.7, 64); [add('strings', x, t + i * 1.6, 1.7, 58) for x in tr]; [add('celesta', tr[k % 3] + 12 * (1 + k // 3), t + i * 1.6 + k * .2, .9, 62) for k in range(6)]
for i in range(12): add('strem', 60 + i, T['resume'] - .25 + i * .045, .06, 60 + i * 5); add('timpani', 43, T['resume'] - .25 + i * .045, .05, 50 + i * 6)
# NO!
for n in (36, 43, 48, 55, 60, 64, 67, 72): add('horns', n, S['no'], 1.5, 118); add('strings', n + 12, S['no'], 1.6, 112); add('choir', n + 12, S['no'], 1.6, 108)
for n in (48, 55, 60, 64, 67): add('trumpet', n, S['no'], 1.3, 110)
add('timpani', 36, S['no'], 1.5, 125); add('kit', 49, S['no'], 2, 122); add('kit', 36, S['no'], .3, 125)
[add('timpani', 43, S['no'] + 1.5 + i * .0625, .06, 60 + i * 5) for i in range(12)]
# level complete
e = T['end']; b = .46; FIN = [('I', '12:.75 7:.25 12:.5 16:.5 14:1 12:1'), ('IV', '17:.75 16:.25 14:.5 12:.5 9:1 12:1'), ('V', '14:.75 14:.25 16:.5 14:.5 11:1 14:1')]
for i, (ch, mel) in enumerate(FIN):
    t = e + i * 4 * b; bass, tri = CH[ch]; seq('trumpet', t, b, mel, 60, 92); seq('violins', t, b, mel, 60, 92, 12); seq('square', t, b, mel, 60, 74, 12); [add('strings', 60 + x, t, 3.9 * b, 80) for x in tri]; [add('horns', 48 + x, t, 3.8 * b, 78) for x in tri]
    for k in range(8): u = t + k * b / 2; add('chipbass', 36 + bass + (0 if k % 4 == 0 else 7), u, b * .4, 90); k % 2 and [add('pizz', 60 + x, u, .1, 80) for x in tri]; add('kit', 42, u, .05, 58); k % 2 == 0 and add('kit', 36 if k % 4 == 0 else 38, u, .1, 80); add('xylo', 72 + tri[k % 3], u, .1, 64)
z = e + 12 * b
for n in (36, 48, 55, 60, 64, 67, 72, 76): add('strings', n, z, 1.3, 96); add('trumpet' if n > 54 else 'horns', n, z, .9, 88)
[add('celesta', 72 + x, z + i * .06, 1, 88) for i, x in enumerate((0, 4, 7, 12, 16, 19, 24))]; add('timpani', 36, z, .9, 112); add('kit', 49, z, 1, 90)
GM = dict(square=80, chipbass=38, pizz=45, accordion=21, xylo=13, clarinet=71, trumpet=56, tuba=58, spiccato=48, piccolo=72, horns=60, strem=44, timpani=47, cello=42, strings=48, celesta=8, choir=52, violins=48, kit=-1, snare=-1)
GAIN = dict(square=.42, chipbass=.75, pizz=1.35, accordion=.6, xylo=.75, clarinet=.6, trumpet=.5, tuba=.7, spiccato=.6, piccolo=.42, horns=.5, strem=.8, timpani=.9, cello=.8, strings=.75, celesta=.7, choir=.6, violins=.7, kit=.75, snare=.35)
WET = dict(choir=.55, strings=.35, violins=.35, horns=.4, square=.12, chipbass=.05, kit=.12)
PAN = dict(pizz=.2, square=-.12, accordion=.3, xylo=-.3, clarinet=-.25, trumpet=.25, tuba=.1, piccolo=-.35, spiccato=.3, violins=-.3, cello=.25)
def play(name, notes, tmp):
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); dr = GM[name] < 0; ch = 9 if dr else 0; tr.append(mido.Message('program_change', channel=ch, program=48 if dr else GM[name]))
    ev = sorted([(t, 1, n, v) for n, t, d, v in notes] + [(t + d, 0, n, 0) for n, t, d, v in notes]); last = 0
    for t, o, n, v in ev: k = round(t * 1920); tr.append(mido.Message('note_on' if o else 'note_off', channel=ch, note=n, velocity=v, time=k - last)); last = k
    mf.save(tmp / f'{name}.mid'); return subprocess.Popen(['fluidsynth', '-ni', '-q', '-g', '.6', '-R', '0', '-C', '0', '-r', str(SR), '-F', str(tmp / f'{name}.wav'), SF, str(tmp / f'{name}.mid')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
filt = lambda x, f, k='low', o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x, axis=0); tt = lambda d: np.arange(int(d * SR)) / SR; noise = lambda d: rng.normal(size=int(d * SR))
dry, wet = np.zeros((N, 2)), np.zeros((N, 2))
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    for j in [play(n, x, tmp) for n, x in parts.items()]: assert j.wait() == 0
    for n in parts: x = sf.read(tmp / f'{n}.wav')[0]; x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]; p = PAN.get(n, 0); x = x * [min(1, 1 - p), min(1, 1 + p)] * GAIN[n]; dry += x; wet += x * WET.get(n, .22)
ir = rng.normal(size=(int(1.7 * SR), 2)) * np.exp(-np.arange(int(1.7 * SR)) / SR * 4)[:, None]; ir = filt(ir, [200, 6000], 'band'); ir /= np.sqrt((ir ** 2).sum(0)); music = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
fx, vox = np.zeros((N, 2)), np.zeros((N, 2))
def put(bus, x, t, g=1., pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)]; bus[i:i + len(x), 0] += x * g * min(1, 1 - pan); bus[i:i + len(x), 1] += x * g * min(1, 1 + pan)
sweep = lambda f0, f1, d, c=1.: np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** ((tt(d) / d) ** c)) / SR)
def pop(t, g=.3, f=420): x = sweep(f, f * 2.3, .09); put(fx, x * np.sin(np.pi * tt(.09) / .09), t, g)
def whoosh(t, d=.4, g=.35): x = noise(d); k = tt(d) / d; y = filt(x, [400, 2600], 'band') * (1 - k) + filt(x, [1500, 7000], 'band') * k; put(fx, y * np.sin(np.pi * k) ** 2, t, g)
def stamp(t, g=.4): y = np.sin(2 * np.pi * 150 * tt(.12)) * np.exp(-tt(.12) * 45) + filt(noise(.12), 2500, 'high') * np.exp(-tt(.12) * 90) * .5; put(fx, y, t, g)
env = lambda d, a=.01, r=.05: np.minimum(1, tt(d) / a) * np.minimum(1, (d - tt(d)) / r)
def coin(t, k=0, g=.13):   # the "yes" sound
    for i, (f, d) in enumerate(((988 * 2 ** (k / 12), .07), (1319 * 2 ** (k / 12), .32))): q = tt(d); put(fx, np.sign(np.sin(2 * np.pi * f * q)) * np.exp(-q * (4 if i == 0 else 9)), t + i * .07, g)
def step(t, g=.10): d = .07; put(fx, filt(noise(d), [300, 1800], 'band') * np.exp(-tt(d) * 60), t, g)
def bark(t, f=300, g=.4, d=.15):
    q = tt(d); p = f * (1 + .9 * np.sin(np.pi * np.minimum(1, q / d * 1.15))); y = 2 * ((np.cumsum(p) / SR) % 1) - 1 + .5 * noise(d); y = filt(y, [f * 1.6, f * 5], 'band') * np.sin(np.pi * (q / d) ** .6) ** 1.5; put(fx, np.tanh(y * 3), t, g, rng.uniform(-.1, .5))
def screech(t, d, g): q = tt(d); f = 1500 - 700 * q / d + 60 * np.sin(q * 190); y = np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 1.52) / SR) + filt(noise(d), [900, 4000], 'band') * .8; put(fx, y * env(d, .03, .25), t, g)
def blip(t, fs, g=.12, d=.07):
    for i, f in enumerate(fs): put(fx, np.sign(np.sin(2 * np.pi * f * tt(d))) * np.exp(-tt(d) * 14), t + i * d, g)
def sparkle(t, g=.07):
    for i, x in enumerate((0, 4, 7, 12, 16, 24)): q = tt(.7); put(fx, np.sin(2 * np.pi * 1568 * 2 ** (x / 12) * q) * np.exp(-q * 7), t + i * .045, g, .4 * (-1) ** i)
for i, t in enumerate(T['yes']): coin(t + .03, i)
for a, b, n in ((0, .45, 3), (5.3, 6.3, 7), (11.1, 12.05, 7)): [step(a + (b - a) * i / n) for i in range(n)]
[step(15.7 + i * .115, .13) for i in range(20)]
c0, c1 = T['cloud']; q = tt(c1 - c0); put(fx, filt(2 * ((q * (118 + 14 * np.sin(q * 21))) % 1) - 1, [200, 3500], 'band') * env(c1 - c0, .06, .1), c0, .2)
[stamp(c0 + .06 + i * .14, .2) for i in range(6)]; whoosh(c0 - .1, .3, .5); whoosh(c1 - .1, .4, .5); sparkle(c1 + .1, .1)
[(stamp(T['boxes'] + i * T['boxStep'], .3)) for i in range(12)]; pop(T['phone'], .3, 300)
whoosh(T['burst'] - .1, .4, .6); FB = (210, 620, 150, 340, 800)
[bark(T['burst'] + .05 + i * .17 + rng.uniform(0, .05), FB[i % 5], .33) for i in range(19)]
whoosh(15.5, .6, .7); screech(17.85, .55, .10); [bark(18.55 + i * .75, FB[(i * 3) % 5], .10) for i in range(2)]
blip(T['freeze'], (1047, 784, 1047, 1568), .13, .085); whoosh(T['phone'], .4, .4); [stamp(T['phone'] + .3 + i * .05, .08) for i in range(11)]
for i in range(18): q = tt(.06); put(fx, np.sin(2 * np.pi * 440 * 2 ** (i / 9) * q) * env(.06), S['app'] + .15 + i * .095, .05)
sparkle(S['app'] + 1.88, .08); blip(T['resume'] - .22, (1568, 1047), .12, .08)
q = tt(1.4); put(fx, np.sin(2 * np.pi * np.cumsum(120 * np.exp(-q * 5) + 34) / SR) * np.exp(-q * 3.2), S['no'], .9); put(fx, filt(noise(1.4), 1800) * np.exp(-q * 4), S['no'], .5); whoosh(S['no'], .9, .6)
[bark(S['no'] + 1.35 + i * .16, FB[1 if i % 2 else 4], .13) for i in range(2)]
for i in range(14): blip(T['end'] - .28 + i * .04, (300 + 60 * i,), .05, .04)
for a in (.15, .3): pop(T['end'] + a, .25, 360)
for a, k in ((0, 0), (1.15, 4), (2.35, 7), (2.6, 9), (3.0, 12)): pop(S['end'] + a, .3, 330 * 2 ** (k / 12))
bark(z + .55, 620, .2); bark(z + .75, 620, .2)
for k, t in S.items():
    if k == 'ye': x = sf.read(HERE / 'voices/cut/yes1.wav')[0][:int(.33 * SR)] * env(.33, .003, .02)   # "Ye-", cut off by the pause
    else: x, _ = sf.read(HERE / f'voices/cut/{k}.wav')
    if k == 'no': y = np.pad(x, (0, int(.4 * SR))); y[int(.17 * SR):] += .35 * y[:-int(.17 * SR)]; y[int(.34 * SR):] += .16 * y[:-int(.34 * SR)]; x = np.tanh(y * 1.7) * .95
    put(vox, x, t)
vox += .10 * np.stack([fftconvolve(vox[:, c], ir[:int(.45 * SR), c])[:N] for c in (0, 1)], 1)
v = np.convolve(np.abs(vox).mean(1), np.ones(4800) / 4800, 'same'); duck = 1 - .52 * np.clip(v * 14, 0, 1); duck = np.convolve(duck, np.ones(3600) / 3600, 'same')[:, None]
music *= .16 / np.sqrt((music ** 2).mean()); music *= np.interp(np.arange(N) / SR, [0, S['end'] - .2, S['end'], S['end'] + D['end'], S['end'] + D['end'] + .4], [1, 1, .62, .62, 1])[:, None]; mix = music * duck + fx * .62 * (.45 + .55 * duck) + vox * 1.55; mix[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]; mix = np.tanh(mix * .9) * .85
sf.write(OUT / 'raw.wav', mix, SR); L = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(OUT / 'raw.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; q = json.loads(L[L.rindex('{'):])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(OUT / 'raw.wav'), '-af', f"volume={-14 - float(q['input_i']):.2f}dB,alimiter=limit=0.8:level=false", '-ar', '48000', str(OUT / 'mix.wav')], check=True)
D['ye'] = .33
print('in', q['input_i']); print({k: round(20 * np.log10(np.sqrt((vox[int(t * SR):int((t + D[k]) * SR)] ** 2).mean()) * 1.55 / np.sqrt(((music * duck + fx * .62 * (.45 + .55 * duck))[int(t * SR):int((t + D[k]) * SR)] ** 2).mean())), 1) for k, t in S.items()}); print([round(20 * np.log10(np.sqrt((mix[a * SR:(a + 1) * SR] ** 2).mean()) + 1e-9)) for a in range(33)])

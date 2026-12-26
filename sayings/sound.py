"""Playful comic score, sound effects and mix, all made here (fluidsynth + MuseScore General, and numpy). Writes out/sayings/mix.wav at -14 LUFS."""
import json, subprocess, tempfile
from pathlib import Path
import mido, numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
HERE = Path(__file__).resolve().parent; OUT = HERE.parent / 'out/sayings'; OUT.mkdir(parents=True, exist_ok=True)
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
CH = dict(F=('f2', 'f3 a3 c4'), C=('c2', 'e3 g3 c4'), Dm=('d2', 'f3 a3 d4'), Gm=('g2', 'g3 bb3 d4'), Bb=('bb1', 'f3 bb3 d4'), A=('a1', 'e3 g3 c#4'), C7=('c2', 'e3 bb3 c4'))
def oompah(t0, b, chords, v=84, perc=True, n=2):
    for i, ch in enumerate(chords):
        bass, tri = CH[ch]
        for k in range(n):
            t = t0 + (i * n + k) * b; add('pizzbass', num(bass) + (12 if k % 2 == 0 else 7 + 12), t, b * .5, v + 12); [add('pizz', x, t + b / 2, b * .4, v) for x in tri.split()]
            if perc: add('tom', 45 if k % 2 == 0 else 48, t, .2, v - 4); add('shaker', 70, t + b / 2, .1, v - 14); add('shaker', 70, t + b * .75, .1, v - 34)
g = T['garden']; b = .45   # cheeky garden
oompah(g, b, ['F', 'C7'], 88); tune('clarinet', g, b, 'c5:.5 f5:.5 a5:.5 f5:.5 g5:.5 e5:.5 c5:1', 88); tune('bassoon', g, b, 'r:3 c3:.5 e3:.5', 86)
for i in range(6): add('pizz', ['f3', 'c4', 'a3', 'c4', 'g3', 'bb3'][i], S['lit1'] + i * .225, .15, 62 + i * 3); add('pizzbass', 'f2' if i % 2 == 0 else 'c3', S['lit1'] + i * .225, .15, 64)
for i, n in enumerate(('a3', 'g#3', 'g3', 'f#3', 'f3', 'e3', 'eb3')): add('pizz', n, S['lit1'] + 1.42 + i * .13, .12, 84 - i * 4); add('bassoon', num(n) - 12, S['lit1'] + 1.42 + i * .13, .13, 84)
add('bassoon', 'd2', S['liver'] - .12, 1.6, 96); add('strem', 'd4', S['liver'], 1.8, 60); add('strem', 'g#4', S['liver'] + .3, 1.5, 66); add('strem', 'b4', S['liver'] + .7, 1.1, 76)
d = T['dinner']   # haunted dinner
for n in ('d2', 'd3', 'a3', 'd4', 'f4', 'd5'): add('organ', n, d + .28, 1.25, 104)
for n in ('c#2', 'c#3', 'a3', 'e4', 'g4', 'c#5'): add('organ', n, d + 1.55, .62, 100)
for n in ('d2', 'd3', 'a3', 'd4', 'f4', 'a4'): add('organ', n, d + 2.18, .8, 108)
for n in ('d4', 'a4', 'f5'): add('choir', n, d + .3, 2.7, 96)
for n in ('d3', 'g#3', 'd4'): add('strem', n, d + .3, 2.7, 84)
[add('timpani', 'd2' if i % 2 == 0 else 'a2', d + .3 + i * .4, .4, 112 - i * 3) for i in range(7)]
a = T['airport']; b = .5   # tender arrival, then the drop
for i, ch in enumerate(('F', 'Dm', 'Bb', 'C')):
    bass, tri = CH[ch]; t = a + .05 + i * b
    if i > 3: break
    add('cello', num(bass) + 12, t, b * 1.1, 76); [add('strings', x, t, b * 1.15, 78) for x in tri.split()]; [add('harp', num(x) + 12, t + k * b / 3, .8, 74) for k, x in enumerate(tri.split())]
tune('violins', a + .05, b, 'a5:.75 g5:.25 f5:1 d5:.5 f5:.5 g5:1', 96)
for i in range(4): add('pizz', ['c4', 'g4', 'e4', 'bb4'][i], S['lit2'] + i * .3, .15, 72); add('pizzbass', 'c3', S['lit2'] + i * .3, .15, 66)
for i, n in enumerate(('bb4', 'a4', 'ab4', 'g4', 'gb4', 'f4')): add('pizz', n, S['lit2'] + 1.3 + i * .11, .1, 90); add('xylo', num(n) + 12, S['lit2'] + 1.3 + i * .11, .1, 80)
m = T['ambulance']; b = .1875   # chase
run = 'd5 f5 a5 f5 d5 c#5 d5 e5 f5 a5 d6 a5 f5 e5 d5 c#5'.split()
for i in range(16):
    t = m + .05 + i * b; add('xylo', run[i], t, b * .7, 96); add('spiccato', num(run[i]) - 12, t, b * .6, 92); i % 2 == 0 and add('spiccato', num(['d3', 'd3', 'a2', 'a2', 'bb2', 'bb2', 'a2', 'a2'][i // 2]), t, b, 100); add('tom', 41 if i % 4 == 0 else 48, t, .1, 100 if i % 2 == 0 else 70); i % 4 == 2 and add('snare', 38, t, .1, 84)
[add('trombone', n, m + .05 + k * 4 * b, b * 1.4, 96) for k in range(4) for n in (('d3', 'a3'), ('c#3', 'a3'), ('d3', 'bb3'), ('e3', 'a3'))[k]]
o = T['door']; b = .42   # a Persian welcome: dulcimer and frame drum
oompah(o + .05, b, ['Dm', 'A'], 78, perc=False); tune('dulcimer', o + .05, b, 'd5:.25 e5:.25 f5:.5 a5:.5 g5:.25 f5:.25 e5:.5 f5:.25 e5:.25 d5:.5 c#5:.5', 104); tune('clarinet', o + .05, b, 'd5:1 a4:1 c#5:.5 e5:.5 d5:1', 74)
for i in range(6): add('pizz', ['d4', 'a4', 'f4', 'a4', 'e4', 'g4'][i], S['lit3'] + i * .23, .15, 72); add('pizzbass', 'd3', S['lit3'] + i * .23, .15, 64)
for i, n in enumerate(('a4', 'g#4', 'g4', 'f#4', 'f4', 'e4')): add('pizz', n, S['lit3'] + 1.35 + i * .11, .1, 90); add('bassoon', num(n) - 24, S['lit3'] + 1.35 + i * .11, .11, 92)
h = T['shoe']   # the wobble: tuba and bassoon see-saw while strings climb
for i in range(9): add('tuba', 'd2' if i % 2 == 0 else 'g#2', h + .3 + i * .27, .22, 108); add('bassoon', 'd3' if i % 2 == 0 else 'g#3', h + .3 + i * .27, .2, 98); add('xylo', 72 + i, h + .435 + i * .27, .1, 84); add('strem', 62 + i, h + .3 + i * .27, .3, 66 + i * 5); add('tom', 41, h + .3 + i * .27, .1, 88)
r = T['again']; b = .52   # warm: the theme on harp and violin
TH = [('F', 'c5:.5 f5:.5 a5:1'), ('C', 'g5:.75 f5:.25 g5:1'), ('Dm', 'a5:.5 f5:.5 d5:1'), ('Bb', 'd5:.5 f5:.5 bb5:1'), ('C', 'a5:1 g5:1')]
for i, (ch, mel) in enumerate(TH):
    t = r + .1 + i * 2 * b; bass, tri = CH[ch]; tri = tri.split(); tune('violin', t, b, mel, 74 + i * 5); add('cello', num(bass) + 12, t, 2.1 * b, 62 + i * 6); [add('strings', x, t, 2.15 * b, 50 + i * 8) for x in tri]
    for k in range(8): add('harp', num(tri[k % 3]) + 12 * (k // 3 % 2), t + k * b / 4, .7, 58 + i * 4)
for i in range(8): add('timpani', 'c3', T['hug'] - .5 + i * .0625, .07, 46 + i * 8)
u = T['hug']; b = .4   # the hug, then the end card
BIG = [('F', 'a5:1 c6:1'), ('Dm', 'bb5:.5 a5:.5 f5:1'), ('Bb', 'd5:.5 f5:.5 bb5:1'), ('C', 'a5:.5 g5:.5 e5:.65')]
def grand(t0, b, seq, v):
    for i, (ch, mel) in enumerate(seq):
        t = t0 + i * 2 * b; bass, tri = CH[ch]; tune('violins', t, b, mel, v); tune('violins', t, b, mel, v - 6, -12); tune('clarinet', t, b, mel, v - 18, -12); add('bass', bass, t, 2 * b, v); [add('strings', x, t, 2.1 * b, v - 8) for x in tri.split()]; [add('horns', x, t, 2 * b, v - 16) for x in tri.split()[:2]]; [add('choir', num(x) + 12, t, 2.1 * b, v - 24) for x in tri.split()]
        for k in range(4): add('pizz', num(tri.split()[k % 3]) + 12, t + (k + .5) * b / 2, .1, v - 24); add('tom', 41 if k == 0 else 48, t + k * b / 2, .1, v - 12 if k % 2 == 0 else v - 36); add('shaker', 70, t + k * b / 2 + b / 4, .05, v - 50)
grand(u, .3625, BIG, 104)
e = T['end']; b = .5; grand(e, b, [('F', 'c6:.75 a5:.25 f5:1'), ('Bb', 'd5:.5 f5:.5 bb5:1'), ('C', 'a5:.5 g5:.5 e5:.5 g5:.5')], 92)
for n in ('f2', 'f3', 'a3', 'c4', 'f4', 'a4', 'c5', 'f5'): add('strings', n, e + 3, 1.9, 92)
add('timpani', 'f2', e, .8, 112); add('timpani', 'f2', e + 3, 1, 108); [add('celesta', n, e + 3 + i * .09, 1.4, 84) for i, n in enumerate(('f5', 'a5', 'c6', 'f6', 'a6'))]; add('pizz', 'f4', e + 4.3, .2, 100); add('pizzbass', 'f2', e + 4.3, .2, 110); add('pizz', 'a4', e + 4.3, .2, 100)
GM = dict(pizz=45, pizzbass=45, clarinet=71, bassoon=70, strem=44, organ=19, choir=52, timpani=47, cello=42, strings=48, harp=46, violins=48, xylo=13, spiccato=48, trombone=57, dulcimer=15, tuba=58, violin=40, bass=43, horns=60, celesta=8, tom=-1, shaker=-1, snare=-1)
GAIN = dict(pizz=1.5, pizzbass=1.5, clarinet=.95, bassoon=1.0, strem=.8, organ=.62, choir=.6, timpani=.9, cello=.8, strings=.75, harp=1.1, violins=.7, xylo=.75, spiccato=.7, trombone=.5, dulcimer=1.15, tuba=.85, violin=.95, bass=.7, horns=.5, celesta=.5, tom=.55, shaker=.4, snare=.35)
WET = dict(organ=.5, choir=.55, strings=.35, violins=.35, violin=.4, horns=.4)
PAN = dict(pizz=.2, clarinet=-.3, bassoon=.3, xylo=-.25, harp=-.3, dulcimer=.2, violins=-.3, cello=.25, shaker=.35, trombone=.3, snare=-.1)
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
def thunder(t, g=1.): d = 2.6; q = tt(d); y = filt(noise(d), 260) * np.exp(-q * 1.5) * 5 * (.7 + .3 * np.sin(q * 23)) + filt(noise(d), [900, 6000], 'band') * np.exp(-q * 9) * 1.1; put(fx, np.tanh(y * 1.2), t, g)
def slide(t, a, b, d, g=.075): q = tt(d); f = a * (b / a) ** (q / d) * (1 + .012 * np.sin(q * 38)); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, q / .02) * np.minimum(1, (d - q) / .05); put(fx, y + .25 * filt(noise(d), [a, a * 3], 'band') * .3, t, g)
def boing(t, g=.28): q = tt(.7); put(fx, np.sin(2 * np.pi * np.cumsum(150 + 70 * np.sin(q * 62) * np.exp(-q * 5) + 60 * q) / SR) * np.exp(-q * 5), t, g)
def squeak(t, f=900, d=.17, g=.05): q = tt(d); y = 2 * ((np.cumsum(f * (1 + .5 * np.sin(np.pi * q / d))) / SR) % 1) - 1; put(fx, filt(y, [700, 4500], 'band') * np.sin(np.pi * q / d), t, g)
for n in ('dinner', 'airport', 'ambulance', 'door', 'shoe', 'again', 'end'): whoosh(T[n] - .06, .42, .3)
for k in ('grandma', 'sara', 'reza', 'meaning'): pop(S[k] - .06)
for k, n in (('lit1', 4), ('lit2', 7), ('lit3', 5)): [stamp(S[k] + .02 + D[k] * .86 * i / n + .07, .34) for i in range(n)]; whoosh(S[k] - .12, .2, .22)
boing(S['liver'] - .06, .4); thunder(T['dinner'] + .22, .85); thunder(T['dinner'] + 1.85, .45)
for i in range(4): q = tt(.36); put(fx, (sum(np.sin(2 * np.pi * f * q + i) for f in (3100, 4270, 5630)) * .2 + filt(noise(.36), [3000, 9000], 'band') * .6) * np.sin(np.pi * q / .36) ** 2, T['dinner'] + .75 + i * .4, .12, .4 * (-1) ** i)
q = tt(3.1); f = np.where((q * 1.9) % 1 < .5, 740, 560); y = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)); put(fx, filt(y, [500, 2600], 'band') * np.minimum(1, q / .2) * np.minimum(1, (3.1 - q) / .4), T['ambulance'] + .02, .13)
for i in range(5): squeak(T['shoe'] + .4 + i * .46, 700 + 130 * i)
slide(T['shoe'] + .15, 420, 1500, 1.0); slide(T['shoe'] + 1.45, 1500, 620, .9)
for i in range(9): q = tt(1.); f = 1047 * 2 ** ((0, 4, 7, 12, 16, 19, 24, 28, 31)[i] / 12) * .667; put(fx, np.sin(2 * np.pi * f * q) * np.exp(-q * 5), T['hug'] - .1 + i * .06, .07, .5 * (-1) ** i)
pop(T['hug'] + .43, .3, 330); pop(S['end'] + 1.88, .3, 380)
for k, t in S.items(): x, _ = sf.read(HERE / f'voices/cut/{k}.wav'); put(vox, x, t, .82 if k.startswith('lit') else 1.)
vox += .10 * np.stack([fftconvolve(vox[:, c], ir[:int(.45 * SR), c])[:N] for c in (0, 1)], 1)
v = np.convolve(np.abs(vox).mean(1), np.ones(4800) / 4800, 'same'); duck = 1 - .52 * np.clip(v * 14, 0, 1); duck = np.convolve(duck, np.ones(3600) / 3600, 'same')[:, None]
music *= .16 / np.sqrt((music ** 2).mean()); music *= np.interp(np.arange(N) / SR, [0, S['lit1'] - .1, S['lit1'], S['end'] - .3, S['end'], S['end'] + D['end'], S['end'] + D['end'] + .3], [.72, .72, 1, 1, .5, .5, .95])[:, None]; mix = music * duck + fx * .62 * (.45 + .55 * duck) + vox * 1.55; mix[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]; mix = np.tanh(mix * .9) * .85
sf.write(OUT / 'raw.wav', mix, SR); L = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(OUT / 'raw.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; q = json.loads(L[L.rindex('{'):])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(OUT / 'raw.wav'), '-af', f"volume={-14 - float(q['input_i']):.2f}dB,alimiter=limit=0.8:level=false", '-ar', '48000', str(OUT / 'mix.wav')], check=True)
db = lambda x, a, b: 20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
print('in', q['input_i']); print({k: round(db(vox * 1.55, t, t + D[k]) - db(music * duck + fx * .62 * duck, t, t + D[k]), 1) for k, t in S.items()}); print([round(db(mix, a, a + 1)) for a in range(36)])

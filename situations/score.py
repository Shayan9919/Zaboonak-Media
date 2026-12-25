"""New score for the everyday situations reel: felt piano and solo cello that grow into a full orchestra.
F sharp minor to A major, 75 beats a minute; one bar = 3.2 s, and the rooms change on bar lines (see timeline.json).
Played by a sampled orchestra (fluidsynth + MuseScore General).   python3 situations/score.py work/music.wav"""
import subprocess, sys, tempfile
from pathlib import Path
import mido, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt
SR, HB, LEN = 48000, 1.6, 60.0          # HB: half a bar
SF = '/usr/share/sounds/sf3/MuseScore_General.sf3'
rng = np.random.default_rng(11)
PC = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
num = lambda s: 12 * (int(s[-1]) + 1) + PC[s[0]] + s.count('#')
parts = {}


def add(part, note, t, d, v):
    parts.setdefault(part, []).append((num(note) if isinstance(note, str) else note, max(0, t + rng.normal(0, .006)), d, int(np.clip(v + rng.normal(0, 3), 1, 127))))


FSM, D, A, E, BM = 'f#', 'd', 'a', 'e', 'b'
bass = {FSM: 'f#2', D: 'd2', A: 'a1', E: 'e2', BM: 'b1'}
arp = {FSM: 'f#3 c#4 f#4 a4 c#5 a4 f#4 c#4', D: 'd3 a3 d4 f#4 a4 f#4 d4 a3', A: 'e3 a3 c#4 e4 a4 e4 c#4 a3', E: 'e3 b3 e4 g#4 b4 g#4 e4 b3', BM: 'b2 f#3 b3 d4 f#4 d4 b3 f#3'}
pad = {FSM: 'f#3 a3 c#4', D: 'f#3 a3 d4', A: 'e3 a3 c#4', E: 'e3 g#3 b3', BM: 'f#3 b3 d4'}
high = {FSM: 'a4 c#5 f#5', D: 'a4 d5 f#5', A: 'a4 c#5 e5', E: 'g#4 b4 e5', BM: 'b4 d5 f#5'}
ch = [FSM, FSM, D, D, A, A, E, E, D, E,  FSM, FSM, D, D, A, E, E,  D, D, A, FSM, BM, E,  FSM, D, A, BM, D, E,  A, E, FSM, D,  A, D, A]
at = lambda h: h * HB
for h, c in enumerate(ch):                                         # piano all the way, never the same weight twice
    full = 29 <= h < 34; soft = 17 <= h < 21
    for i, n in enumerate(arp[c].split()):
        if soft and i % 2 or h >= 34 and i > 5: continue
        add('piano', n, at(h) + i * .2, .9 if not soft else 1.4, (54 if h < 10 else 60 if h < 17 else 46 if soft else 58 if h < 26 else 78 if full else 44) + (9 if i == 0 else 0))
    if h % 2 == 0 or ch[h - 1] != c: add('piano', num(bass[c]), at(h), 2.6, 66 if h < 29 else 88 if full else 56)
    # strings: one breath at the first translation, wide by the end
    v = 0 if h < 2 else 50 if h < 10 else 66 if h < 17 else 40 if h < 21 else 56 + (h - 21) * 5 if h < 29 else 104 if full else 58
    if v:
        for n in pad[c].split(): add('strings', n, at(h) - .06, HB + .25, v)
        add('bass', num(bass[c]), at(h) - .04, HB + .15, v + 4)
        if h >= 10 and not 17 <= h < 25:
            for n in high[c].split(): add('violins', n, at(h) - .08, HB + .25, v - 12)
    if full or h in (27, 28):
        for n in pad[c].split(): add('choir', num(n) + (12 if full else 0), at(h) - .1, HB + .3, 84 if full else 58)
        for n in pad[c].split()[:2] + [bass[c]]: add('horns', n, at(h) - .03, HB + .1, 96 if full else 66)
    if 11 <= h < 17 or 26 <= h < 33:                               # a driving pulse in the low strings
        for i in range(8): add('spiccato', num(arp[c].split()[i % 4]) - (0 if i % 4 else 12), at(h) + i * .2, .14, (64 if h < 17 else 74 + (h - 26) * 4) + (14 if i % 4 == 0 else 0))
for k in range(12, 34):                                            # the heart in the lecture: lub-dub on every beat
    t = 16 + (k - 12) * .8 + .08
    if t < 27: add('timpani', 'f#2' if k < 22 else 'd2', t, .5, 74); add('timpani', 'f#2' if k < 22 else 'd2', t + .19, .4, 52)
for h, v in ((26.5, 74), (29, 112), (30, 90), (31, 98), (32, 96), (33, 116)): add('timpani', {26.5: 'b2', 29: 'a2', 30: 'e2', 31: 'f#2', 32: 'd2', 33: 'a2'}[h], at(h), 1.4, v)
for i in range(16): add('timpani', 'e2', at(28) + i * .1, .12, 34 + i * 5)
# melodies: (note, half-bar, beats of 0.8 s)
cello = [('c#4', 0, 1.5), ('a3', .75, .5), ('f#3', 1, 2), ('f#4', 2, 1.5), ('e4', 2.75, .5), ('d4', 3, 2), ('e4', 4, 1), ('c#4', 4.5, 1), ('a3', 5, 2), ('b3', 6, 1.5), ('g#3', 6.75, .5), ('e4', 7, 2), ('f#4', 8, 1), ('d4', 8.5, 1), ('e4', 9, 2)]
for n, h, d in cello: add('cello', n, at(h) + .02, d * .8 + .08, 92)
for n, h, d in [('f#4', 10, 2), ('a4', 11, 2), ('f#4', 12, 1), ('a4', 12.5, 1), ('d5', 13, 2), ('c#5', 14, 2), ('b4', 15, 2), ('g#4', 16, 2)]: add('cello', num(n) - 12, at(h), d * .8 + .08, 96)
for n, h, d in [('a4', 17, 1), ('f#5', 17.5, 1), ('e5', 18, 1.5), ('d5', 18.75, .5), ('c#5', 19, 2), ('a4', 20, 1), ('c#5', 20.5, 1), ('d5', 21, 1), ('f#5', 21.5, 1), ('e5', 22, 2)]: add('violin', n, at(h) + .02, d * .8 + .1, 84)   # the old film
for n, h, d in [('c#4', 23, 2), ('d4', 24, 1), ('f#4', 24.5, 1), ('e4', 25, 2), ('f#4', 26, 1)]: add('cello', n, at(h), d * .8 + .08, 90)
theme = [('d5', 26.5, 1), ('f#5', 27, 1), ('a5', 27.5, 1), ('g#5', 28, 1), ('b5', 28.5, 1), ('c#6', 29, 1.5), ('b5', 29.75, .5), ('b5', 30, 1), ('g#5', 30.5, 1), ('a5', 31, 1.5), ('c#6', 31.75, .5), ('f#5', 32, 1), ('b5', 32.5, .5), ('g#5', 32.75, .5), ('a5', 33, 3)]
for n, h, d in theme:
    v = 84 if h < 29 else 112
    add('violins', n, at(h) - .03, d * .8 + .12, v); add('violins', num(n) - 12, at(h) - .03, d * .8 + .12, v)
    if h >= 29: add('horns', num(n) - 24, at(h), d * .8 + .05, 104); add('trumpets', num(n) - 12, at(h), d * .8, 74)
for n, h in [('e5', 34), ('c#5', 34.5), ('a4', 35), ('e5', 35.25), ('a5', 35.5)]: add('piano', n, at(h), 2.4, 60)
for t0 in (3.1, 18.0, 29.5, 42.45): # a shimmer each time the colour arrives
    for i, n in enumerate('c#6 e6 f#6 a6 c#7 e7'.split() if t0 != 42.45 else 'd6 f#6 a6 b6 d7 f#7'.split()): add('celesta', n, t0 + i * .085, 1.2, 50 + i * 3)

PROG = dict(piano=0, strings=48, violins=48, bass=43, cello=42, violin=40, choir=52, horns=60, trumpets=56, spiccato=48, timpani=47, celesta=8)
GAIN = dict(piano=1.0, strings=.80, violins=.62, bass=.75, cello=1.0, violin=.85, choir=.62, horns=.62, trumpets=.28, spiccato=.55, timpani=.95, celesta=.42)
PAN = dict(piano=0, strings=.1, violins=-.35, bass=.4, cello=.25, violin=-.2, choir=0, horns=-.3, trumpets=.3, spiccato=-.15, timpani=.05, celesta=.3)
WET = dict(piano=.30, strings=.42, violins=.45, bass=.25, cello=.36, violin=.42, choir=.6, horns=.5, trumpets=.5, spiccato=.3, timpani=.4, celesta=.55)
N = int(LEN * SR); dry = np.zeros((N, 2)); wet = np.zeros((N, 2))


def play(name, notes, tmp):
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000)); tr.append(mido.Message('program_change', program=PROG[name]))
    ev = sorted([(t, 1, n, v) for n, t, d, v in notes] + [(t + d, 0, n, 0) for n, t, d, v in notes]); last = 0
    for t, on, n, v in ev:
        k = round(t * 1920); tr.append(mido.Message('note_on' if on else 'note_off', note=n, velocity=v, time=k - last)); last = k
    mf.save(tmp / f'{name}.mid')
    return subprocess.Popen(['fluidsynth', '-ni', '-q', '-g', '.6', '-R', '0', '-C', '0', '-r', str(SR), '-F', str(tmp / f'{name}.wav'), SF, str(tmp / f'{name}.mid')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp); jobs = [play(n, x, tmp) for n, x in parts.items()]
    for j in jobs: assert j.wait() == 0
    for n in parts:
        x = wavfile.read(tmp / f'{n}.wav')[1].astype(float) / 32768; x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
        if n == 'piano': x = sosfilt(butter(1, 2600, 'low', fs=SR, output='sos'), x, axis=0) * 1.5      # felt on the strings
        p = PAN[n]; x = x * [min(1, 1 - p), min(1, 1 + p)] * GAIN[n]; dry += x; wet += x * WET[n]
t = np.arange(int(3.2 * SR)) / SR                                      # a generated hall
ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 2.3)[:, None]; ir = sosfilt(butter(2, [180, 5200], 'band', fs=SR, output='sos'), ir, axis=0); ir[:int(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
out = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .9
for t0, t1, g in ((44.6, 46.45, .10), (51.2, 52.85, .08), (41.4, 42.45, .035)):   # breaths of air before the big arrivals
    n = int((t1 - t0) * SR); s = sosfilt(butter(2, 3500, 'high', fs=SR, output='sos'), rng.normal(size=(n, 2)), axis=0) * (np.linspace(0, 1, n) ** 2.5)[:, None] * g; a = int(t0 * SR); out[a:a + n] += s
    m = int(2.2 * SR); out[a + n:a + n + m] += sosfilt(butter(2, 4500, 'high', fs=SR, output='sos'), rng.normal(size=(m, 2)), axis=0) * np.exp(-np.arange(m) / SR * 2.6)[:, None] * g
out /= np.abs(out).max() / .89; out = np.tanh(out * 1.25) / np.tanh(1.25)
wavfile.write(sys.argv[1], SR, (out * 32000).astype(np.int16))
for i in range(0, 58, 4): print(i, round(20 * np.log10(np.sqrt((out[i * SR:(i + 4) * SR] ** 2).mean())), 1), end=' | ')

"""Score for the earphone reel: a world heard through a wall, that opens the moment the earphone goes in.
D minor to F major, 80 beats a minute, one bar = 3 s. Harp and solo violin, then strings, choir and horns.
Played by a sampled orchestra (fluidsynth + MuseScore General).   python3 earphones/score.py work/music.wav"""
import json, subprocess, sys, tempfile
from pathlib import Path
import mido, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt
T = json.loads((Path(__file__).resolve().parent / 'timeline.json').read_text())
SR, B, LEN = 48000, .75, T['total'] + 1.5            # B: one beat
SF = '/usr/share/sounds/sf3/MuseScore_General.sf3'
rng = np.random.default_rng(23); parts = {}
PC = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)


def num(s): return 12 * (int(s[-1]) + 1) + PC[s[0]] + s.count('#') - s[1:].count('b')


def add(part, note, beat, beats, v, late=0):
    parts.setdefault(part, []).append((num(note) if isinstance(note, str) else note, max(0, beat * B + late + rng.normal(0, .005)), beats * B, int(np.clip(v + rng.normal(0, 3), 1, 127))))


#          bass   harp (8 eighths)                     pad            high
CH = {'Dm': ('d2', 'd3 a3 d4 f4 a4 f4 d4 a3', 'f3 a3 d4', 'a4 d5 f5'), 'Bb': ('bb1', 'bb2 f3 bb3 d4 f4 d4 bb3 f3', 'f3 bb3 d4', 'bb4 d5 f5'),
      'F': ('f2', 'f3 c4 f4 a4 c5 a4 f4 c4', 'f3 a3 c4', 'a4 c5 f5'), 'C': ('c2', 'c3 g3 c4 e4 g4 e4 c4 g3', 'e3 g3 c4', 'g4 c5 e5'),
      'Gm': ('g2', 'g2 d3 g3 bb3 d4 bb3 g3 d3', 'g3 bb3 d4', 'g4 bb4 d5'), 'Am': ('a1', 'a2 e3 a3 c4 e4 c4 a3 e3', 'e3 a3 c4', 'a4 c5 e5')}
#   beat: chord.  bar 1 muffled | the earphone at beat 5 | cafe | muffled class 16-20 | earphone at beat 20 | end at beat 32
PROG = [(0, 'Dm', 3), (3, 'C', 2), (5, 'Bb', 3), (8, 'F', 4), (12, 'C', 4), (16, 'Dm', 2), (18, 'Gm', 2), (20, 'Bb', 4), (24, 'F', 2), (26, 'C', 2), (28, 'Dm', 2), (30, 'C', 2),
        (32, 'F', 2), (34, 'C', 2), (36, 'Dm', 1), (37, 'Bb', 1), (38, 'F', 3)]
for b, c, n in PROG:
    bass, harp, pad, high = CH[c]; opened = 5 <= b < 16; sky = 20 <= b < 32; full = 32 <= b < 38; last = b == 38; dim = b < 5 or 16 <= b < 20
    h = harp.split()
    for i in range(int(n * 2)):
        if last and i > 3: break
        add('harp', h[i % 8], b + i / 2, 1.6, (72 if dim else 60 if opened else 68 if sky else 88) + (10 if i == 0 else 0))
        if full or sky and b >= 24: add('harp', num(h[i % 8]) + 12, b + i / 2 + .25, 1.2, 56 if sky else 74)
    add('bass', bass, b, n + .1, 62 if dim else 58 if opened else 70 if sky else 104 if full else 66); add('cello', num(bass) + 12, b, n + .1, 70 if dim else 64 if opened else 76 if sky else 104 if full else 66)
    for x in pad.split(): add('strings', x, b, n + .25, 66 if dim else 56 if opened else 68 if sky else 108 if full else 62, -.05)
    if sky or full or last:
        for x in high.split(): add('violins', x, b, n + .25, (50 + (b - 20) * 3) if sky else 100 if full else 52, -.06)
        for x in pad.split(): add('choir', num(x) + (12 if full else 0), b, n + .3, (46 + (b - 20) * 3) if sky else 92 if full else 58, -.08)
    if full or b >= 28 and sky:
        for x in pad.split()[:2] + [bass]: add('horns', x, b, n, 100 if full else 76)
    if sky and b >= 24 or full:
        for i in range(int(n * 4)): add('spiccato', num(h[(i // 2) % 4]) - (12 if i % 4 == 0 else 0), b + i / 4, .2, (60 if sky else 84) + (16 if i % 4 == 0 else 0))
# melody
for n, b, d in [('a4', 0, 1.5), ('d5', 1.5, .5), ('f5', 2, 1), ('e5', 3, 1), ('c5', 4, 1)]: add('violin', n, b, d + .1, 92)
for n, b, d in [('d5', 5, 1.5), ('f5', 6.5, .5), ('bb5', 7, 1), ('a5', 8, 1.5), ('f5', 9.5, .5), ('c5', 10, 2), ('e5', 12, 1), ('g5', 13, 1), ('f5', 14, .5), ('e5', 14.5, .5), ('c5', 15, 1)]: add('violin', n, b, d + .12, 80)
for n, b, d in [('a4', 16, 1), ('d5', 17, 1), ('bb4', 18, 1), ('a4', 19, 1)]: add('violin', n, b, d + .1, 90)
for n, b, d in [('d5', 20, 1.5), ('f5', 21.5, .5), ('bb5', 22, 2), ('a5', 24, 1), ('c6', 25, 1), ('g5', 26, 1), ('c6', 27, 1), ('d6', 28, 1), ('a5', 29, 1), ('g5', 30, 1), ('c6', 31, .5), ('e6', 31.5, .5)]:
    add('violin', n, b, d + .12, 84 + (b - 20) * 1.5)
    if b >= 24: add('violins', num(n) - 12, b, d + .12, 70 + (b - 24) * 3)
for n, b, d in [('f6', 32, 1.5), ('e6', 33.5, .5), ('e6', 34, 1), ('c6', 35, 1), ('d6', 36, .75), ('c6', 36.75, .25), ('bb5', 37, .5), ('c6', 37.5, .5), ('a5', 38, 2.5)]:
    v = 114 if b < 38 else 74
    add('violins', n, b, d + .12, v); add('violins', num(n) - 12, b, d + .12, v)
    if b < 38: add('horns', num(n) - 24, b, d + .05, 104); add('trumpets', num(n) - 12, b, d, 78)
for b, n, v in [(5, 'bb2', 84), (20, 'bb2', 96), (28, 'd2', 80), (30, 'c2', 84), (32, 'f2', 118), (33, 'f2', 80), (34, 'c2', 104), (36, 'd2', 104), (37, 'bb2', 104), (38, 'f2', 100)]: add('timpani', n, b, 1.6, v)
for i in range(12): add('timpani', 'c2', 30.5 + i / 8, .14, 40 + i * 6)
for b0, ns in ((5, 'f5 bb5 d6 f6 bb6 d7'), (20, 'f5 bb5 d6 f6 bb6 d7 f7'), (32, 'f5 a5 c6 f6 a6 c7 f7')):   # the world opening
    for i, n in enumerate(ns.split()): add('celesta', n, b0 + i * .11, 1.6, 66 + i * 3); add('harp', n, b0 + i * .11, 1.6, 74)

GM = dict(harp=46, strings=48, violins=48, bass=43, cello=42, violin=40, choir=52, horns=60, trumpets=56, spiccato=48, timpani=47, celesta=8)
GAIN = dict(harp=1.25, strings=.80, violins=.62, bass=.75, cello=.8, violin=.95, choir=.66, horns=.62, trumpets=.26, spiccato=.5, timpani=.95, celesta=.45)
PAN = dict(harp=-.2, strings=.1, violins=-.35, bass=.4, cello=.25, violin=-.1, choir=0, horns=-.3, trumpets=.3, spiccato=.15, timpani=.05, celesta=.3)
WET = dict(harp=.38, strings=.42, violins=.45, bass=.25, cello=.36, violin=.46, choir=.6, horns=.5, trumpets=.5, spiccato=.3, timpani=.4, celesta=.55)
N = int(LEN * SR); dry = np.zeros((N, 2)); wet = np.zeros((N, 2))


def play(name, notes, tmp):
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=500000)); tr.append(mido.Message('program_change', program=GM[name]))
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
        p = PAN[n]; x = x * [min(1, 1 - p), min(1, 1 + p)] * GAIN[n]; dry += x; wet += x * WET[n]
t = np.arange(int(3.2 * SR)) / SR                                      # a generated hall
ir = rng.normal(size=(len(t), 2)) * np.exp(-t * 2.3)[:, None]; ir = sosfilt(butter(2, [180, 5200], 'band', fs=SR, output='sos'), ir, axis=0); ir[:int(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
out = dry + np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .9
# through a wall until each earphone goes in: dull, narrow, but still clearly there
dull = sosfilt(butter(2, 520, 'low', fs=SR, output='sos'), out, axis=0); dull = dull.mean(1, keepdims=True) * 1.7
k = np.interp(np.arange(N) / SR, [0, T['bud1'] - .02, T['bud1'] + .12, T['cuts']['class'] - .1, T['cuts']['class'] + .4, T['bud2'] - .02, T['bud2'] + .12, LEN], [0, 0, 1, 1, 0, 0, 1, 1])[:, None]
out = out * k + dull * (1 - k)
out *= np.interp(np.arange(N) / SR, [0, T['cuts']['end'] - 1, T['cuts']['end'] + .3], [1, 1, .55])[:, None]      # the orchestra is large by then
out /= np.abs(out).max() / .89; out = np.tanh(out * 1.35) / np.tanh(1.35)
wavfile.write(sys.argv[1], SR, (out * 32000).astype(np.int16))
for i in range(0, 30, 3): print(i, round(20 * np.log10(np.sqrt((out[i * SR:(i + 3) * SR] ** 2).mean())), 1), end=' | ')

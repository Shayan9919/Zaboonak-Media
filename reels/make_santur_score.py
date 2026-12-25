"""Scores for the 3D reels (studio/): a Persian colour, in 6/8. Santur, daf (frame drum), ney, strings, choir.
Emotional and epic, never playful; audible from 0 s. Scene changes sit on the bar lines.

  python3 make_santur_score.py offer audio/offer/score.wav     30.0 s, bar 1.5 s
  python3 make_santur_score.py flip  audio/flip/score.wav      18.8 s, bar 1.6 s
"""
import sys
import wave

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
REEL = sys.argv[1]
BAR, LEN = {'offer': (1.5, 30.0), 'flip': (1.6, 18.8)}[REEL]
E = BAR / 6                                   # one eighth note
N = int(LEN * SR)
rng = np.random.default_rng(11)
DRY = np.zeros((N, 2))
WET = np.zeros((N, 2))


def tt(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i < 0:
        return
    sig = sig[: N - i] * gain
    buf[i:i + len(sig), 0] += sig * np.sqrt(0.5 * (1 - pan))
    buf[i:i + len(sig), 1] += sig * np.sqrt(0.5 * (1 + pan))


def at(bar, eighth=0.0):
    return bar * BAR + eighth * E


# ---------- instruments ----------
def santur(m, d=1.8, vel=1.0):
    """Hammered strings: each note is a course of four, slightly apart in pitch."""
    t = tt(d)
    out = np.zeros(len(t))
    for det in (-0.0011, -0.0003, 0.0005, 0.0013):
        f = hz(m) * (1 + det)
        for k in range(1, 12):
            fk = k * f * np.sqrt(1 + 0.00045 * k * k)
            if fk > 13000:
                break
            strike = abs(np.sin(np.pi * k * 0.13)) + 0.08
            out += np.sin(2 * np.pi * fk * t + rng.random() * 6.28) * strike / k ** 0.85 * np.exp(-t * (1.5 + 0.55 * k))
    wood = filt(rng.standard_normal(len(t)), 'bandpass', [1800, 6500]) * np.exp(-t * 130) * 0.5
    env = np.minimum(t / 0.0015, 1) * np.minimum((d - t) / 0.1, 1)
    return (out / 4 * (0.6 + 0.4 * vel) + wood * vel) * env * 0.42 * vel


def riz(m, d, vel=0.7):
    """The santur's long note: a fast tremolo that swells."""
    out = np.zeros(int((d + 1.4) * SR))
    n = max(2, int(d / 0.062))
    for k in range(n):
        i = int(k * d / n * SR)
        s = santur(m, 1.1, vel * (0.45 + 0.4 * k / n + 0.08 * (k % 2)))
        out[i:i + len(s)] += s[: len(out) - i] * 0.55
    return out


def strings(m, d, att=0.3, rel=0.5, bright=2600, voices=5):
    t = tt(d + rel)
    vib = 1 + 0.0035 * np.sin(2 * np.pi * 5.3 * t + rng.random() * 6) * np.minimum(t / 0.5, 1)
    out = np.zeros(len(t))
    for v in range(voices):
        ph = np.cumsum(hz(m) * (1 + (v - voices // 2) * 0.0027) * vib) / SR + rng.random()
        out += 2 * (ph % 1.0) - 1
    out = filt(filt(out / voices, 'lowpass', bright), 'highpass', 90)
    return out * np.minimum(t / att, 1) * np.clip((d + rel - t) / rel, 0, 1) * 0.2


def choir(m, d, att=0.4):
    """Voices on an open 'ah'."""
    raw = strings(m, d, att, 0.8, 5200, 6)
    y = sum(filt(raw, 'bandpass', [f * 0.86, f * 1.16]) * g for f, g in ((720, 1.0), (1150, 0.7), (2700, 0.25)))
    return y * 2.6


def ney(notes, vel=1.0):
    """A breathy flute line that slides from note to note: [(midi, seconds), ...]."""
    total = sum(d for _, d in notes)
    t = tt(total + 0.35)
    pitch, i = np.zeros(len(t)), 0
    for m, d in notes:
        j = min(len(t), i + int(d * SR))
        pitch[i:j] = m
        i = j
    pitch[i:] = notes[-1][0]
    glide = np.exp(-tt(0.12) * 45)
    pitch = fftconvolve(np.concatenate([np.full(len(glide), pitch[0]), pitch]), glide / glide.sum())[len(glide):len(glide) + len(t)]
    pitch += 0.16 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.25) / 0.5, 0, 1)
    ph = 2 * np.pi * np.cumsum(hz(pitch)) / SR
    tone = np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph) + 0.06 * np.sin(4 * ph)
    breath = filt(rng.standard_normal(len(t)), 'bandpass', [900, 5200]) * 0.22
    env = np.minimum(t / 0.09, 1) * np.clip((total + 0.35 - t) / 0.35, 0, 1)
    return (tone + breath) * env * 0.2 * vel


def daf(kind, vel=1.0):
    t = tt(1.0)
    rings = filt(rng.standard_normal(len(t)), 'highpass', 6000) * (np.exp(-t * 22) + 0.35 * np.exp(-t * 7)) * 0.16
    if kind == 'dum':
        f = 72 + 46 * np.exp(-t * 28)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
        skin = filt(rng.standard_normal(len(t)), 'bandpass', [120, 900]) * np.exp(-t * 32) * 0.4
        return (body + skin + rings * 0.6) * 0.62 * vel
    f = 235 + 90 * np.exp(-t * 60)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * 0.4
    slap = filt(rng.standard_normal(len(t)), 'bandpass', [700, 4200]) * np.exp(-t * 48) * 0.7
    return (body + slap + rings) * 0.42 * vel


def boom(size=1.0):
    t = tt(3.0)
    f = 36 + 72 * np.exp(-t * 14)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.7)
    skin = filt(rng.standard_normal(len(t)), 'lowpass', 900) * np.exp(-t * 18) * 0.5
    return np.tanh((body + skin) * 1.6) * 0.75 * size


def cymbal(d=3.0):
    t = tt(d)
    return filt(rng.standard_normal(len(t)), 'highpass', 3800) * np.exp(-t * 1.5) * 0.15


def drone(m, d):
    t = tt(d)
    x = np.sin(2 * np.pi * hz(m) * t) + 0.35 * np.sin(4 * np.pi * hz(m) * t) + 0.12 * np.sin(6 * np.pi * hz(m) * t)
    return x * np.minimum(t / 0.12, 1) * np.clip((d - t) / 0.4, 0, 1) * 0.2


def whoosh(d=0.6):
    t = tt(d)
    return filt(rng.standard_normal(len(t)), 'bandpass', [350, 2600]) * np.sin(np.pi * t / d) ** 3 * 0.3


def thud(size=1.0):
    t = tt(0.35)
    f = 70 + 90 * np.exp(-t * 40)
    knock = filt(rng.standard_normal(len(t)), 'bandpass', [200, 1400]) * np.exp(-t * 70) * 0.5
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) + knock) * 0.5 * size


# ---------- one bar of accompaniment ----------
CHORD = {'Dm': (50, 57, 62, 65), 'Bb': (46, 53, 62, 65), 'F': (53, 60, 65, 69), 'C': (48, 55, 64, 67),
         'Gm': (55, 62, 67, 70), 'A': (45, 57, 61, 64), 'D': (50, 57, 62, 66)}
ROOT = {'Dm': 38, 'Bb': 34, 'F': 41, 'C': 36, 'Gm': 31, 'A': 33, 'D': 38}


def bar_of(bar, name, power, hit=False):
    """power 1: intimate … 4: everything."""
    ch = CHORD[name]
    # santur figure, running under everything
    run = (ch[0], ch[1], ch[2], ch[3], ch[2], ch[1])
    for k, m in enumerate(run):
        add(WET, santur(m + 12, 1.4, (0.62, 0.42, 0.5, 0.58, 0.44, 0.48)[k] * (0.9 + 0.06 * power)), at(bar, k), 0.8, -0.35 + 0.12 * (k % 3))
        if power >= 3:
            add(WET, santur(m + 24, 0.8, 0.26), at(bar, k + 0.5), 0.7, 0.4)
    add(DRY, drone(ROOT[name], BAR + 0.3), at(bar), 0.75 + 0.12 * power)
    for i, m in enumerate(ch):
        add(WET, strings(m, BAR, att=0.35 if power < 3 else 0.1, bright=1500 + 550 * power), at(bar), 0.4 + 0.17 * power, (i - 1.5) * 0.4)
    if power >= 2:
        for e, kind, v in ((0, 'dum', 0.9), (2, 'tak', 0.35), (3, 'tak', 0.7), (5, 'tak', 0.45)):
            add(DRY, daf(kind, v * (0.55 + 0.12 * power)), at(bar, e), 1.0, 0.15 if kind == 'tak' else 0)
    if power >= 3:
        for e, kind, v in ((1.5, 'tak', 0.25), (2.5, 'dum', 0.5), (4, 'dum', 0.6), (4.5, 'tak', 0.35), (5.5, 'tak', 0.4)):
            add(DRY, daf(kind, v), at(bar, e), 0.9, -0.2)
        for i, m in enumerate(ch[1:]):
            add(WET, choir(m, BAR), at(bar), 0.55 if power == 3 else 0.8, (i - 1) * 0.5)
    if power >= 4:
        add(WET, strings(ROOT[name] + 12, BAR, att=0.05, bright=3200), at(bar), 1.0)
    if hit:
        add(DRY, boom(0.9 if power < 4 else 1.1), at(bar))
        add(WET, cymbal(), at(bar), 0.9)


def roll(bar, eighths=6):
    n = eighths * 3
    for k in range(n):
        add(DRY, daf('dum' if k % 3 == 0 else 'tak', 0.15 + 0.75 * (k / (n - 1)) ** 2), at(bar, 6 - eighths) + k * eighths * E / n, 0.9, (-0.2, 0.2)[k % 2])
    rev = cymbal(1.3)[::-1]
    add(WET, rev, at(bar + 1) - len(rev) / SR, 1.2)


def tune(notes, bar, who='santur', vel=0.9):
    """notes: (midi, eighths) in a row from the start of `bar`."""
    if who == 'ney':
        add(WET, ney([(m, e * E) for m, e in notes], vel), at(bar), 1.0, 0.1)
        return
    x = 0.0
    for m, e in notes:
        add(WET, santur(m, 2.2, vel), at(bar, x), 1.0, 0.2)
        if e >= 3:
            add(WET, riz(m, (e - 1) * E, vel * 0.5), at(bar, x + 1), 0.8, 0.25)
        if who == 'all':
            add(WET, strings(m, e * E, att=0.07, bright=4300, voices=6), at(bar, x), 1.05, -0.05)
        x += e


def finale(bar):
    add(DRY, boom(1.2), at(bar))
    add(WET, cymbal(3.5), at(bar), 1.2)
    for i, m in enumerate((38, 50, 57, 62, 66, 69, 74, 78)):
        add(WET, strings(m, 1.9, att=0.04, rel=1.4, bright=3400), at(bar), 0.85, (i - 3.5) * 0.2)
    for i, m in enumerate((62, 66, 69, 74)):
        add(WET, choir(m, 2.2, 0.08), at(bar), 0.9, (i - 1.5) * 0.4)
    for k, m in enumerate((62, 69, 74, 78, 81, 86)):
        add(WET, santur(m, 2.6, 0.85), at(bar) + k * 0.045, 0.9, -0.3 + 0.12 * k)
    # and a quiet answer under the end card
    for k, m in enumerate((74, 78, 81, 86, 81, 78, 74, 69, 74, 78, 81, 90)):
        t0 = at(bar + 1, 2 + k)
        if t0 < LEN - 0.9:
            add(WET, santur(m, 2.4, 0.5), t0, 0.9, 0.3 * (-1) ** k)
    for i, m in enumerate((50, 57, 62, 66)):
        add(WET, strings(m, max(0.5, LEN - at(bar + 1) - 1.6), att=0.7, rel=1.3, bright=1900), at(bar + 1), 0.7, (i - 1.5) * 0.4)
    add(DRY, drone(38, LEN - at(bar) - 0.2), at(bar), 0.8)


A1 = [(69, 3), (65, 1), (67, 1), (69, 1), (70, 3), (69, 1), (67, 1), (65, 1)]

if REEL == 'offer':
    # the box lands and waits (0-1), and opens on bar 1
    bar_of(0, 'Dm', 1, hit=True)
    tune([(74, 2), (76, 1), (77, 2), (81, 1)], 0, vel=0.95)
    bar_of(1, 'Bb', 2, hit=True)
    tune([(82, 3), (81, 1), (79, 1), (77, 1)], 1, vel=0.95)
    roll(1, 3)
    # free every week (2-4): the theme
    for b, c in ((2, 'Dm'), (3, 'Bb'), (4, 'C')):
        bar_of(b, c, 3, hit=b == 2)
    tune([(m + 12, e) for m, e in A1] + [(79, 4), (84, 2)], 2, 'all')
    # conversation (5-7): two voices, ney and santur
    for b, c in ((5, 'F'), (6, 'C'), (7, 'Gm')):
        bar_of(b, c, 2, hit=b == 5)
    tune([(84, 3), (81, 1), (82, 1), (84, 1)], 5, 'ney', 1.1)
    tune([(76, 2), (79, 2), (84, 2)], 6, vel=0.9)
    tune([(82, 2), (81, 2), (79, 2)], 7, 'ney', 1.1)
    roll(7, 3)
    # films (8-11): wide and rising
    for b, c in ((8, 'Dm'), (9, 'Bb'), (10, 'F'), (11, 'C')):
        bar_of(b, c, 3 if b < 10 else 4, hit=b in (8, 10))
    tune([(81, 2), (86, 2), (89, 2), (89, 3), (88, 1), (86, 2)], 8, 'all')
    tune([(84, 3), (89, 3), (88, 3), (91, 3)], 10, 'all')
    # the lecture (12-13): holds back
    bar_of(12, 'Gm', 2, hit=True)
    bar_of(13, 'A', 2)
    tune([(86, 2), (82, 2), (86, 2), (85, 3), (88, 3)], 12, 'ney', 1.1)
    roll(13, 5)
    # seven free days (14-16): everything, climbing to the logo
    for b, c in ((14, 'Bb'), (15, 'C'), (16, 'A')):
        bar_of(b, c, 4, hit=b == 14)
    tune([(89, 3), (86, 3), (91, 3), (88, 3), (93, 6)], 14, 'all', 1.0)
    roll(16, 6)
    finale(17)
    effects = [(1.15, 1.3), (2.6, 1.1), (7.0, 1.0), (8.7, 0.6), (9.6, 0.6), (10.6, 0.6), (11.75, 1.2), (13.1, 0.7), (14.8, 1.2),
               (16.1, 0.6), (17.7, 1.1), (18.75, 0.6), (19.25, 0.6), (19.75, 0.6), (20.75, 1.1), (24.95, 1.3)]
    thuds = [(0.25, 1.3), (0.52, 0.4)] + [(21.95 + i * 0.17, 0.45) for i in range(7)]
else:
    bar_of(0, 'Dm', 1, hit=True)
    bar_of(1, 'Bb', 2)
    tune([(74, 2), (76, 1), (77, 2), (81, 1), (82, 3), (81, 1), (79, 1), (77, 1)], 0, vel=0.95)
    roll(1, 4)
    for b, c in ((2, 'F'), (3, 'C'), (4, 'Dm'), (5, 'Bb')):
        bar_of(b, c, 3 if b < 4 else 4, hit=b in (2, 4))
    tune([(84, 3), (81, 1), (82, 1), (84, 1), (86, 3), (84, 1), (82, 1), (79, 1)], 2, 'all')
    tune([(m + 12, e) for m, e in A1], 4, 'all')
    bar_of(6, 'Gm', 2, hit=True)
    bar_of(7, 'Bb', 2)
    bar_of(8, 'A', 3)
    tune([(82, 2), (81, 2), (79, 2)], 6, 'ney', 1.1)
    tune([(77, 2), (81, 2), (86, 2)], 7, vel=0.9)
    tune([(85, 3), (88, 3)], 8, 'all')
    roll(8, 6)
    finale(9)
    effects = [(3.05, 1.2), (3.5, 0.8), (3.8, 0.7), (6.15, 1.2), (7.1, 0.7), (7.9, 0.7), (8.7, 0.7), (9.45, 1.1), (10.65, 0.7),
               (11.65, 0.7), (12.8, 0.7), (13.85, 1.3)]
    thuds = [(0.12 + i * 0.3, 0.7) for i in range(6)]

for s, g in effects:
    add(WET, whoosh(), s, g, rng.uniform(-0.4, 0.4))
for s, g in thuds:
    add(DRY, thud(g), s)

# ---------- hall and master ----------
irt = tt(2.6)
ir = np.stack([filt(rng.standard_normal(len(irt)), 'lowpass', 6500) * np.exp(-irt * 2.5) for _ in range(2)], 1)
ir[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
ir /= np.sqrt((ir ** 2).sum(0))
hall = np.stack([fftconvolve(WET[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = DRY * 0.85 + WET * 0.8 + hall * 0.42
mix = np.stack([filt(mix[:, c], 'highpass', 30) for c in range(2)], 1)
mix /= np.sqrt(np.mean(mix ** 2)) / 0.2
mix = np.tanh(mix * 1.15) / np.tanh(1.15)
fade = int(1.3 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
mix /= np.abs(mix).max() / 0.89

with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[2])

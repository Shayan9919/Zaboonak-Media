"""Cinematic scores for the 'who it's for' and 'highlights' reels (same sound as make_score.py:
piano, strings, brass, booms, generated hall). Emotional and epic, never playful; audible from 0 s.
Scene changes in who.html / highlights.html sit on these bar lines.

  python3 make_reel_scores.py who out.wav          26.3 s, bar 1.6 s from 0
  python3 make_reel_scores.py highlights out.wav   26.9 s, bar 2.0 s from 1.0
  python3 make_reel_scores.py why out.wav          23.1 s, bar 1.6 s from 0
  python3 make_reel_scores.py flip out.wav         18.8 s, bar 1.6 s from 0 (the 3D reel, studio/src/flip.cpp)
"""
import sys
import wave

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
REEL = sys.argv[1]
LEN = {'who': 26.6, 'highlights': 27.2, 'why': 23.4, 'flip': 18.8}[REEL]
BAR, OFF = {'who': (1.6, 0.0), 'highlights': (2.0, 1.0), 'why': (1.6, 0.0), 'flip': (1.6, 0.0)}[REEL]
N = int(LEN * SR)
rng = np.random.default_rng(7)
DRY = np.zeros((N, 2))
WET = np.zeros((N, 2))


def bt(bar, beat=0.0):
    return OFF + bar * BAR + beat * BAR / 4


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)


def tt(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i < 0:
        return
    sig = sig[: N - i] * gain
    buf[i:i + len(sig), 0] += sig * np.sqrt(0.5 * (1 - pan))
    buf[i:i + len(sig), 1] += sig * np.sqrt(0.5 * (1 + pan))


# ---------- instruments (as make_score.py) ----------
def piano(m, d=2.5, vel=1.0):
    t = tt(d)
    f = hz(m)
    out = np.zeros(len(t))
    for k in range(1, 10):
        fk = k * f * np.sqrt(1 + 0.0003 * k * k)
        if fk > 12000:
            break
        out += np.sin(2 * np.pi * fk * t + k) * (1 / k ** 1.4) * np.exp(-t * (0.9 + 0.55 * k) * (1 + (m - 60) / 60))
    hammer = filt(rng.standard_normal(len(t)), 'lowpass', 2500) * np.exp(-t * 60) * 0.08
    env = np.minimum(t / 0.004, 1) * np.minimum((d - t) / 0.15, 1)
    return (out + hammer) * env * 0.35 * vel


def strings(m, d, att=0.35, rel=0.5, bright=2600, voices=5):
    t = tt(d + rel)
    f = hz(m)
    vib = 1 + 0.0035 * np.sin(2 * np.pi * 5.2 * t + rng.random() * 6) * np.minimum(t / 0.6, 1)
    out = np.zeros(len(t))
    for v in range(voices):
        det = 1 + (v - voices // 2) * 0.0028
        ph = np.cumsum(f * det * vib) / SR + rng.random()
        out += 2 * (ph % 1.0) - 1
    out = filt(out / voices, 'lowpass', min(bright, 0.45 * SR))
    out = filt(out, 'highpass', 90)
    env = np.minimum(t / att, 1) * np.clip((d + rel - t) / rel, 0, 1)
    return out * env * 0.2


def stacc(m, d=0.2):
    t = tt(d)
    return strings(m, d * 0.6, att=0.015, rel=d * 0.4, bright=3200, voices=4)[: len(t)] * 1.3


def brass(m, d, bright=1800):
    t = tt(d + 0.6)
    f = hz(m)
    out = sum(2 * ((t * f * (1 + dv) + rng.random()) % 1.0) - 1 for dv in (-0.003, 0, 0.004)) / 3
    cut = 300 + bright * np.minimum(t / 0.25, 1) * np.exp(-t * 0.4)
    y = np.zeros(len(t))
    blk = int(0.02 * SR)
    for s in range(0, len(t), blk):
        y[s:s + blk] = filt(out[max(0, s - blk):s + blk], 'lowpass', float(cut[s]))[-len(y[s:s + blk]):]
    env = np.minimum(t / 0.07, 1) * np.clip((d + 0.6 - t) / 0.6, 0, 1)
    return y * env * 0.22


def boom(size=1.0):
    t = tt(3.0)
    f = 38 + 70 * np.exp(-t * 14)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    skin = filt(rng.standard_normal(len(t)), 'lowpass', 900) * np.exp(-t * 18) * 0.5
    return np.tanh((body + skin) * 1.6) * 0.75 * size


def drum(pitch=90, d=0.8):
    t = tt(d)
    f = pitch * 0.6 + pitch * 0.6 * np.exp(-t * 25)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6)
    skin = filt(rng.standard_normal(len(t)), 'bandpass', [150, 1200]) * np.exp(-t * 30) * 0.35
    return (body + skin) * 0.5


def timp(m, d=1.2):
    t = tt(d)
    f = hz(m)
    out = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 4)
    out += filt(rng.standard_normal(len(t)), 'lowpass', 600) * np.exp(-t * 40) * 0.4
    return out * np.exp(-t * 3.2) * 0.35


def cymbal(d=3.0):
    t = tt(d)
    return filt(rng.standard_normal(len(t)), 'highpass', 3500) * np.exp(-t * 1.4) * 0.16


def drone(m, d):
    t = tt(d)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(t / 0.25, 1) * np.clip((d - t) / 0.6, 0, 1)
    return x * env * 0.22


def whoosh(d=0.6):
    t = tt(d)
    return filt(rng.standard_normal(len(t)), 'bandpass', [350, 2600]) * np.sin(np.pi * t / d) ** 3 * 0.3


def thud(size=1.0):
    t = tt(0.35)
    f = 70 + 90 * np.exp(-t * 40)
    knock = filt(rng.standard_normal(len(t)), 'bandpass', [200, 1400]) * np.exp(-t * 70) * 0.5
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) + knock) * 0.45 * size


# ---------- building blocks, one bar each ----------
A, F, G, C = (45, 52, 57, 60, 64), (41, 48, 53, 57, 60), (43, 50, 55, 59, 62), (48, 55, 60, 64, 67)
ROOT = {A: 33, F: 29, G: 31, C: 36}


def bed(ch, bar, level=0.8, bright=1800, bars=1):
    for i, m in enumerate(ch[2:]):
        add(WET, strings(m, BAR * bars + 0.2, att=0.3, bright=bright), bt(bar), level, (i - 1) * 0.4)
    add(DRY, drone(ROOT[ch], BAR * bars + 0.3), bt(bar), 0.9)


def arp(ch, bar, vel=0.55):
    for k, m in enumerate((ch[0], ch[1], ch[2], ch[3], ch[4], ch[3], ch[2], ch[1])):
        add(WET, piano(m, 1.6, vel), bt(bar, k * 0.5), 1.0, -0.25)


def ost(ch, bar, v0=0.75, v1=None):
    v1 = v0 if v1 is None else v1
    for k in range(16):
        v = v0 + (v1 - v0) * k / 15
        add(WET, stacc(ch[2] if k % 4 != 2 else ch[3], BAR / 10), bt(bar, k * 0.25), v, -0.3)
        add(WET, stacc(ch[0] + 12, BAR / 10), bt(bar, k * 0.25), v * 0.75, 0.3)


def full(ch, bar, size=1.0, brightness=3000, hit=True, cym=False):
    if hit:
        add(DRY, boom(size), bt(bar), 1.0)
    if cym:
        add(WET, cymbal(3.0), bt(bar), 1.2)
    for i, m in enumerate(ch[1:]):
        add(WET, strings(m, BAR * 0.95, att=0.08, bright=brightness), bt(bar), 1.0, (i - 1.5) * 0.35)
    add(WET, brass(ch[0] + 12, BAR * 0.8, 2000), bt(bar), 0.9 * size, -0.2)
    add(WET, brass(ch[2], BAR * 0.8, 2000), bt(bar), 0.8 * size, 0.2)
    add(DRY, drone(ROOT[ch], BAR + 0.2), bt(bar), 1.1)


def drums(bar, level=1.0, busy=False):
    hits = ((0.5, 0.5), (1.5, 0.7), (2.0, 0.9), (2.5, 0.5), (3.0, 0.7), (3.25, 0.6), (3.5, 0.85), (3.75, 0.95)) if busy \
        else ((1.5, 0.6), (2.0, 0.9), (3.0, 0.6), (3.5, 0.75))
    for b, s in hits:
        add(DRY, drum(85 if b < 3 else 112), bt(bar, b), s * level)


def roll(bar, beats=4, m=43):
    n = int(beats * 6)
    for k in range(n):
        add(DRY, timp(m), bt(bar, 4 - beats) + k * (beats * BAR / 4) / n, 0.2 + 0.8 * (k / (n - 1)) ** 2)
    rev = cymbal(1.6)[::-1]
    add(WET, rev, bt(bar + 1) - len(rev) / SR, 1.3)


def lead(notes, level=1.2):
    for m, bar, beat, beats in notes:
        add(WET, strings(m, beats * BAR / 4 + 0.1, att=0.12, bright=4400, voices=6), bt(bar, beat), level, 0.1)


def finale(bar):
    add(DRY, boom(1.2), bt(bar), 1.0)
    add(WET, cymbal(3.0), bt(bar), 1.2)
    for i, m in enumerate((48, 55, 60, 64, 67, 72, 76, 84)):
        add(WET, strings(m, 1.6, att=0.05, rel=1.0, bright=3800), bt(bar), 0.9, (i - 3.5) * 0.15)
    add(WET, brass(60, 1.2, 2400), bt(bar), 1.1)
    add(WET, piano(72, 3.0, 0.9), bt(bar), 0.8)
    add(WET, piano(48, 3.0, 0.8), bt(bar), 0.8)


# ---------- the two scores ----------
if REEL == 'who':
    # hook (bars 0-1): piano alone with a strings bed, A minor
    for bar, ch in ((0, A), (1, F)):
        bed(ch, bar, 0.7)
        arp(ch, bar, 0.5)
    add(WET, piano(57, 3, 0.9), 0.0, 0.9)
    lead_p = [(76, 0.0, 0.9), (81, bt(0, 1), 1.0), (79, bt(0, 3), 0.85), (77, bt(1, 0), 1.0), (76, bt(1, 2), 0.9), (72, bt(1, 3), 0.8)]
    for m, at, v in lead_p:
        add(WET, piano(m, 2.4, v), at, 0.85, 0.2)
    # people 1-2 (bars 2-5): warmer, a soft pulse comes in
    for bar, ch in ((2, C), (3, G), (4, A), (5, F)):
        bed(ch, bar, 0.85, 2200)
        arp(ch, bar, 0.45)
        add(DRY, drum(70), bt(bar), 0.45)
        if bar >= 4:
            ost(ch, bar, 0.35 + 0.1 * (bar - 4), 0.5 + 0.1 * (bar - 4))
    roll(5, beats=2)
    # grandparents (bars 6-7): the emotional peak, a long string melody
    full(A, 6, 0.9, cym=True)
    full(F, 7, 0.75)
    for bar, ch in ((6, A), (7, F)):
        ost(ch, bar, 0.6)
        drums(bar, 0.7)
    lead([(81, 6, 0, 2), (79, 6, 2, 1), (76, 6, 3, 1), (77, 7, 0, 2), (76, 7, 2, 1), (72, 7, 3, 1)])
    # travellers + film lovers (bars 8-11): driving, epic
    for bar, ch in ((8, C), (9, G), (10, A), (11, F)):
        full(ch, bar, 0.8 if bar % 2 else 1.0, hit=bar % 2 == 0)
        ost(ch, bar, 0.75)
        drums(bar, 1.0, busy=bar >= 10)
    lead([(76, 8, 0, 1), (79, 8, 1, 1), (84, 8, 2, 2), (83, 9, 0, 2), (79, 9, 2, 2),
          (81, 10, 0, 2), (84, 10, 2, 2), (88, 11, 0, 2), (86, 11, 2, 2)], 1.1)
    roll(11, beats=2)
    # closing line (bars 12-13): lift to C major
    full(C, 12, 1.15, 3600, cym=True)
    full(G, 13, 0.85, 3600)
    for bar, ch in ((12, C), (13, G)):
        ost(ch, bar, 0.8)
        drums(bar, 1.0, busy=True)
    lead([(84, 12, 0, 2), (88, 12, 2, 2), (86, 13, 0, 2), (83, 13, 2, 2)], 1.25)
    finale(14)
    shape_t, shape_v = [0, 3.2, 9.6, 12.8, LEN], [0.8, 0.85, 0.95, 1.0, 1.0]
elif REEL == 'why':
    # hook (bars 0-1): piano and strings, A minor, from the first second
    for bar, ch in ((0, A), (1, F)):
        bed(ch, bar, 0.75)
        arp(ch, bar, 0.5)
    for m, at, v in [(76, 0.0, 0.9), (81, bt(0, 1), 1.0), (79, bt(0, 3), 0.85), (84, bt(1, 0), 1.0), (83, bt(1, 2), 0.9), (79, bt(1, 3), 0.8)]:
        add(WET, piano(m, 2.4, v), at, 0.85, 0.2)
    # made for Farsi speakers (bars 2-3): warm, a soft pulse
    for bar, ch in ((2, C), (3, G)):
        bed(ch, bar, 0.85, 2200)
        arp(ch, bar, 0.45)
        add(DRY, drum(70), bt(bar), 0.5)
    # 50 languages (bars 4-5): the ostinato builds
    for bar, ch in ((4, A), (5, F)):
        bed(ch, bar, 0.9, 2400)
        ost(ch, bar, 0.4 + 0.2 * (bar - 4), 0.6 + 0.2 * (bar - 4))
        add(DRY, drum(75), bt(bar), 0.55)
    roll(5, beats=2)
    # free (bars 6-7): the drop
    full(C, 6, 1.1, 3400, cym=True)
    full(G, 7, 0.8, 3400)
    # 10 minutes every week (bars 8-9): driving
    full(A, 8, 1.0, 3200)
    full(F, 9, 0.8, 3200, hit=False)
    for bar, ch in ((6, C), (7, G), (8, A), (9, F)):
        ost(ch, bar, 0.75)
        drums(bar, 1.0, busy=bar >= 8)
    lead([(84, 6, 0, 2), (88, 6, 2, 2), (86, 7, 0, 2), (83, 7, 2, 2),
          (81, 8, 0, 2), (84, 8, 2, 2), (88, 9, 0, 2), (86, 9, 2, 2)], 1.15)
    # 7-day trial (bars 10-11): lift to C major into the end card
    full(F, 10, 1.0, 3800, cym=True)
    full(G, 11, 0.9, 3800, hit=False)
    for bar, ch in ((10, F), (11, G)):
        ost(ch, bar, 0.85, 1.0)
        drums(bar, 1.0, busy=True)
    lead([(89, 10, 0, 2), (88, 10, 2, 2), (86, 11, 0, 2), (91, 11, 2, 2)], 1.2)
    roll(11, beats=2)
    finale(12)
    shape_t, shape_v = [0, 3.2, 9.6, LEN], [0.82, 0.88, 1.0, 1.0]
elif REEL == 'flip':
    # other languages rain down (bars 0-1): piano and strings, uneasy, building
    for bar, ch in ((0, A), (1, F)):
        bed(ch, bar, 0.85, 2000)
        arp(ch, bar, 0.55)
        ost(ch, bar, 0.3 + 0.2 * bar, 0.5 + 0.25 * bar)
    add(WET, piano(45, 3, 0.9), 0.0, 1.0)
    for m, at, v in [(76, 0.0, 0.9), (81, bt(0, 1), 1.0), (79, bt(0, 3), 0.85), (84, bt(1, 0), 1.0), (83, bt(1, 2), 0.9), (86, bt(1, 3), 0.9)]:
        add(WET, piano(m, 2.4, v), at, 0.85, 0.2)
    for i in range(6):                              # the last bubbles landing on the heap
        add(DRY, thud(0.8), 0.12 + i * 0.3, 1.0, (-0.4, 0.4)[i % 2])
    roll(1, beats=2)
    # every bubble flips to Farsi (bars 2-3): the drop, C major
    full(C, 2, 1.1, 3400, cym=True)
    full(G, 3, 0.85, 3400, hit=False)
    # said in Farsi, heard in theirs (bars 4-5)
    full(A, 4, 1.0, 3200, cym=True)
    full(F, 5, 0.85, 3200, hit=False)
    for bar, ch in ((2, C), (3, G), (4, A), (5, F)):
        ost(ch, bar, 0.75)
        drums(bar, 0.95, busy=bar >= 4)
    lead([(84, 2, 0, 2), (88, 2, 2, 2), (86, 3, 0, 2), (83, 3, 2, 2),
          (81, 4, 0, 2), (84, 4, 2, 2), (88, 5, 0, 2), (86, 5, 2, 2)], 1.15)
    # the conversation (bars 6-8): back to piano and strings, warm, then a long climb
    for bar, ch in ((6, C), (7, A), (8, F)):
        bed(ch, bar, 0.95, 2400)
        arp(ch, bar, 0.6)
        ost(ch, bar, 0.25 + 0.2 * (bar - 6), 0.4 + 0.25 * (bar - 6))
        add(DRY, drum(70), bt(bar), 0.6)
    lead([(79, 6, 0, 2), (84, 6, 2, 2), (83, 7, 0, 2), (81, 7, 2, 2), (84, 8, 0, 2), (86, 8, 2, 2)], 0.9)
    roll(8, beats=3)
    # the two bubbles meet: the logo (bar 9)
    finale(9)
    full(C, 9, 1.1, 3800, hit=False)
    for i, m in enumerate((48, 60, 64, 67, 72)):     # the last chord rings on under the end card
        add(WET, strings(m, 2.4, att=0.5, rel=1.4, bright=2400), bt(10), 0.75, (i - 2) * 0.25)
    for k, m in enumerate((72, 76, 79, 84)):
        add(WET, piano(m, 2.6, 0.7), bt(10, k * 0.5), 0.8, 0.2)
    for at, g in [(3.05, 1.3), (3.5, 0.9), (3.8, 0.8), (4.1, 0.6), (6.15, 1.3), (7.1, 0.9), (7.9, 0.9), (8.7, 0.9),
                  (9.45, 1.2), (10.65, 0.8), (11.65, 0.8), (12.8, 0.8), (13.85, 1.4)]:
        add(WET, whoosh(), at, g, rng.uniform(-0.4, 0.4))
    shape_t, shape_v = [0, 3.0, 3.2, 9.6, 14.0, 14.4, LEN], [0.85, 0.9, 1.0, 0.92, 1.0, 1.0, 0.95]
else:
    # pickup (0-1 s) and hook (bar 0): piano and a rising pulse, from the first second
    add(DRY, drone(33, 3.2), 0.0, 1.0)
    add(WET, piano(45, 3, 0.9), 0.0, 1.0)
    add(WET, piano(69, 2.5, 0.8), 0.0, 0.8, 0.2)
    for k in range(4):
        add(WET, piano((57, 60, 64, 67)[k], 1.5, 0.55), k * 0.25, 1.0, -0.25)
    bed(A, 0, 0.8, 2000)
    arp(A, 0, 0.55)
    ost(A, 0, 0.3, 0.7)
    roll(0, beats=2)
    # features (bars 1-8): one chord a bar, bigger every feature
    prog = [A, F, C, G, A, F, C, G]
    for i, ch in enumerate(prog):
        bar = 1 + i
        full(ch, bar, 1.0 if bar % 2 else 0.75, 3000 + 150 * i, hit=bar % 2 == 1, cym=bar in (1, 5))
        ost(ch, bar, 0.75)
        drums(bar, 0.85 + 0.03 * i, busy=bar >= 5)
    lead([(81, 1, 0, 2), (79, 1, 2, 1), (76, 1, 3, 1), (77, 2, 0, 2), (76, 2, 2, 1), (72, 2, 3, 1),
          (76, 3, 0, 1), (79, 3, 1, 1), (84, 3, 2, 2), (83, 4, 0, 2), (79, 4, 2, 2),
          (81, 5, 0, 2), (84, 5, 2, 2), (88, 6, 0, 2), (84, 6, 2, 2), (88, 7, 0, 2), (91, 7, 2, 2), (86, 8, 0, 4)], 1.15)
    # languages (bars 9-10): lift through F and G into the final C
    for bar, ch in ((9, F), (10, G)):
        full(ch, bar, 0.9, 3800, hit=bar == 9)
        ost(ch, bar, 0.8, 1.0)
        drums(bar, 1.0, busy=True)
    lead([(84, 9, 0, 2), (88, 9, 2, 2), (86, 10, 0, 2), (91, 10, 2, 2)], 1.2)
    roll(10, beats=2, m=43)
    finale(11)
    shape_t, shape_v = [0, 1.0, 3.0, LEN], [0.85, 0.85, 1.0, 1.0]

# ---------- reverb and master ----------
irt = tt(2.8)
ir = np.stack([filt(rng.standard_normal(len(irt)), 'lowpass', 6000) * np.exp(-irt * 2.3) for _ in range(2)], 1)
ir[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
ir /= np.sqrt((ir ** 2).sum(0))
verb = np.stack([fftconvolve(WET[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = DRY + WET * 0.75 + verb * 0.55
mix = np.stack([filt(mix[:, c], 'highpass', 28) for c in range(2)], 1)
mix *= np.interp(np.arange(N) / SR, shape_t, shape_v)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
fade = int(1.2 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
mix[: int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]
mix /= np.abs(mix).max() / 0.89

with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[2])

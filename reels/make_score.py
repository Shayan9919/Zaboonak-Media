"""Cinematic score for the launch story (15 s), synced to story.html's scenes.

Emotional-to-epic, A minor lifting to C major. Bars of 2 s from 0.5 s (half-time 120 BPM).
  0.0-4.3   piano melody + warm strings + low drone          (the "yes, yes" moment)
  4.5-6.5   string ostinato + timpani roll + reverse cymbal  (so I built an app)
  6.5       boom + full strings + brass; low drums            (colours -> logo)
  10.5      lift to C major, high string melody, bigger hit  (launched!)
  14.5      final hit rings out

  python3 make_score.py out.wav
"""
import sys
import wave

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
LEN = 16.2
N = int(LEN * SR)
rng = np.random.default_rng(3)
DRY = np.zeros((N, 2))     # drums, sub
WET = np.zeros((N, 2))     # piano, strings, brass (sent to reverb)


def bt(bar, beat=0.0):
    return 0.5 + bar * 2.0 + beat * 0.5


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)


def tt(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    buf[i:i + len(sig), 0] += sig * np.sqrt(0.5 * (1 - pan))
    buf[i:i + len(sig), 1] += sig * np.sqrt(0.5 * (1 + pan))


# ---------- instruments ----------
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
    """short bowed string note for the ostinato"""
    t = tt(d)
    return strings(m, d * 0.6, att=0.015, rel=d * 0.4, bright=3200, voices=4)[: len(t)] * 1.3


def brass(m, d, bright=1800):
    t = tt(d + 0.6)
    f = hz(m)
    out = sum(2 * ((t * f * (1 + dv) + rng.random()) % 1.0) - 1 for dv in (-0.003, 0, 0.004)) / 3
    cut = 300 + bright * np.minimum(t / 0.25, 1) * np.exp(-t * 0.4)
    # time-varying low-pass by blocks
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


# ---------- the score ----------
A, F, G, C = (45, 52, 57, 60, 64), (41, 48, 53, 57, 60), (43, 50, 55, 59, 62), (48, 55, 60, 64, 67)

# 0.0-4.5: piano + strings bed, from the first second
add(DRY, drone(33, 4.6), 0.0, 1.0)
for i, m in enumerate((57, 60, 64)):
    add(WET, strings(m, 2.4, att=0.25, bright=1800), 0.0, 0.8, (i - 1) * 0.4)
for i, m in enumerate((53, 57, 60)):
    add(WET, strings(m, 2.1, att=0.4, bright=1800), 2.5, 0.8, (i - 1) * 0.4)
add(WET, piano(45, 3), 0.0, 1.0, -0.2)
add(WET, piano(57, 3), 0.0, 0.7, 0.1)
lh = {0: A, 1: F}
for bar, ch in lh.items():
    r, fi, o, th = ch[0], ch[1], ch[2], ch[3]
    for k, m in enumerate((r, fi, o, th, ch[4], th, o, fi)):
        add(WET, piano(m, 1.6, 0.55), bt(bar, k * 0.5), 1.0, -0.25)
melody = [(64, 0.0, 0.5), (69, bt(0), 1.0), (67, bt(0, 2), 0.9), (64, bt(0, 3), 0.85),
          (65, bt(1), 1.0), (64, bt(1, 2), 0.9), (60, bt(1, 3), 0.8)]
for m, at, v in melody:
    add(WET, piano(m + 12, 3.0, v), at, 0.9, 0.2)

# 4.5-6.5: build on G (tension): ostinato + timpani roll + reverse cymbal
add(WET, piano(59 + 12, 3.0, 0.8), bt(2), 0.8, 0.2)
add(DRY, drone(31, 2.2), bt(2), 1.0)
for k in range(16):
    v = 0.35 + 0.65 * k / 15
    for m, p in ((55, -0.3), (62, 0.3)):
        add(WET, stacc(m if k % 2 == 0 else m + 12 * (k % 4 == 3)), bt(2, k * 0.25), v, p)
for k in range(24):
    at = bt(2, 1) + k * (1.5 / 24)
    add(DRY, timp(43), at, 0.2 + 0.8 * (k / 23) ** 2, 0.0)
rev = cymbal(1.6)[::-1]
add(WET, rev, bt(3) - len(rev) / SR, 1.4)

# 6.5-10.5: the drop in A minor -> F
for bar, ch, root in ((3, A, 33), (4, F, 29)):
    add(DRY, boom(1.0 if bar == 3 else 0.7), bt(bar), 1.0)
    if bar == 3:
        add(WET, cymbal(3.0), bt(bar), 1.2)
    for i, m in enumerate(ch[1:]):
        add(WET, strings(m, 1.9, att=0.08, bright=3000), bt(bar), 1.0, (i - 1.5) * 0.35)
    add(WET, brass(ch[0] + 12, 1.6), bt(bar), 1.0, -0.2)
    add(WET, brass(ch[2], 1.6), bt(bar), 0.9, 0.2)
    add(DRY, drone(root, 2.0), bt(bar), 1.1)
    for k in range(16):                                    # driving ostinato
        add(WET, stacc(ch[2] if k % 4 != 2 else ch[3]), bt(bar, k * 0.25), 0.75, -0.3)
        add(WET, stacc(ch[0] + 12), bt(bar, k * 0.25), 0.55, 0.3)
    for b, s in ((1.5, 0.6), (2.0, 0.9), (3.0, 0.6), (3.5, 0.75)):
        add(DRY, drum(85 if b < 3 else 110), bt(bar, b), s, 0.0)

lead1 = [(81, 3, 0, 1.0), (79, 3, 2, 0.5), (76, 3, 3, 0.5), (77, 4, 0, 1.0), (76, 4, 2, 0.5), (72, 4, 3, 0.5)]
for m, bar, beat, dur in lead1:
    add(WET, strings(m, dur * 2 * 0.5 + 0.1, att=0.12, bright=4200, voices=6), bt(bar, beat), 1.25, 0.1)

# 10.5-14.5: lift to C major -> G, the launch
for bar, ch, root in ((5, C, 36), (6, G, 31)):
    add(DRY, boom(1.15 if bar == 5 else 0.75), bt(bar), 1.0)
    if bar == 5:
        add(WET, cymbal(3.5), bt(bar), 1.4)
    for i, m in enumerate(ch[1:]):
        add(WET, strings(m, 1.9, att=0.06, bright=3400), bt(bar), 1.1, (i - 1.5) * 0.35)
        add(WET, strings(m + 12, 1.9, att=0.1, bright=3800), bt(bar), 0.5, (1.5 - i) * 0.35)
    add(WET, brass(ch[0] + 12, 1.7, 2400), bt(bar), 1.1, -0.2)
    add(WET, brass(ch[2], 1.7, 2400), bt(bar), 1.0, 0.2)
    add(DRY, drone(root, 2.0), bt(bar), 1.1)
    for k in range(16):
        add(WET, stacc(ch[2] if k % 4 != 2 else ch[3]), bt(bar, k * 0.25), 0.8, -0.3)
        add(WET, stacc(ch[0] + 12), bt(bar, k * 0.25), 0.6, 0.3)
    for b, s in ((0.5, 0.5), (1.5, 0.7), (2.0, 0.9), (2.5, 0.5), (3.0, 0.7), (3.25, 0.6), (3.5, 0.85), (3.75, 0.95)):
        add(DRY, drum(85 if b < 3 else 115), bt(bar, b), s, 0.0)

lead2 = [(76, 5, 0, 0.5), (79, 5, 1, 0.5), (84, 5, 2, 1.0), (83, 6, 0, 1.0), (86, 6, 2, 0.5), (83, 6, 3, 0.5)]
for m, bar, beat, dur in lead2:
    add(WET, strings(m, dur * 2 * 0.5 + 0.1, att=0.1, bright=4600, voices=6), bt(bar, beat), 1.3, 0.1)

# 14.5: final C major hit, rings out
add(DRY, boom(1.2), bt(7), 1.0)
add(WET, cymbal(3.0), bt(7), 1.2)
for i, m in enumerate((48, 55, 60, 64, 67, 72, 76, 84)):
    add(WET, strings(m, 1.2, att=0.05, rel=0.6, bright=3800), bt(7), 0.9, (i - 3.5) * 0.15)
add(WET, brass(60, 1.0, 2400), bt(7), 1.1)
add(WET, piano(72, 2.0, 0.9), bt(7), 0.8)

# ---------- reverb (a generated hall) and master ----------
irt = tt(2.8)
ir = np.stack([filt(rng.standard_normal(len(irt)), 'lowpass', 6000) * np.exp(-irt * 2.3) for _ in range(2)], 1)
ir[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
ir /= np.sqrt((ir ** 2).sum(0))
verb = np.stack([fftconvolve(WET[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = DRY + WET * 0.75 + verb * 0.55
mix = np.stack([filt(mix[:, c], 'highpass', 28) for c in range(2)], 1)
# dynamics: soft intro, rising build, full from the drop
shape = np.interp(np.arange(N) / SR, [0, 4.3, 4.6, 6.45, 6.5, LEN], [0.85, 0.85, 0.8, 0.95, 1.0, 1.0])
mix *= shape[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
fade = int(0.9 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
mix[: int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]
mix /= np.abs(mix).max() / 0.89

with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[1])

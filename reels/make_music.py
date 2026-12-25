"""Synthesise the launch-story beat (15 s, 120 BPM), synced to story.html's scenes.

  0.0-4.3   bouncy, light: plucks + soft kick + hats (the awkward "yes, yes")
  4.3-6.5   breakdown: pad + riser + snare roll ("so I built an app")
  6.5-10.5  drop: full beat, bass, plucks, arpeggio (colours -> logo)
  10.5-15   crash + full beat to a final hit (launched!)

  python3 make_music.py out.wav
"""
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
LEN = 15.6
BEAT = 0.5                      # 120 BPM
GRID0 = 0.5                     # first downbeat; bars at 0.5, 2.5, 4.5, 6.5, 8.5, 10.5, 12.5, 14.5
N = int(LEN * SR)
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output='sos'), x)


def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * (1 - max(pan, 0))
    R[i:i + len(sig)] += sig * (1 + min(pan, 0))


def t_(d):
    return np.arange(int(d * SR)) / SR


def kick():
    t = t_(0.4)
    f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + 0.25 * np.exp(-t * 300) * rng.standard_normal(len(t)) * 0.3


def clap():
    t = t_(0.25)
    n = filt(rng.standard_normal(len(t)), 'bandpass', [900, 2600])
    env = np.exp(-t * 22)
    for k in (0.0, 0.011, 0.022):
        env = env + (t >= k) * np.exp(-(t - k).clip(0) * 180) * 0.8
    return n * env * 0.5


def hat(open_=False):
    t = t_(0.25 if open_ else 0.06)
    return filt(rng.standard_normal(len(t)), 'highpass', 7000) * np.exp(-t * (14 if open_ else 70)) * 0.35


def saw(freq, d, detune=(0.0,)):
    t = t_(d)
    out = np.zeros(len(t))
    for dt in detune:
        ph = (t * freq * (1 + dt)) % 1.0
        out += 2 * ph - 1
    return out / len(detune)


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(m, d=0.35, bright=3500):
    x = saw(note(m), d, (-0.006, 0.0, 0.007))
    t = t_(d)
    return filt(x, 'lowpass', bright) * np.exp(-t * 9) * 0.22


def bass(m, d):
    x = saw(note(m), d, (0.0, 0.004))
    t = t_(d)
    env = np.minimum(t / 0.005, 1) * np.exp(-t * 3)
    return filt(x, 'lowpass', 500) * env * 0.45


def pad(ms, d):
    t = t_(d)
    x = sum(saw(note(m), d, (-0.004, 0.005)) for m in ms)
    env = np.minimum(t / 0.6, 1) * np.minimum((d - t) / 0.3, 1)
    return filt(x, 'lowpass', 1400) * env * 0.07


def crash():
    t = t_(2.2)
    return filt(rng.standard_normal(len(t)), 'highpass', 4500) * np.exp(-t * 2.2) * 0.35


def riser(d):
    t = t_(d)
    n = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    seg = int(0.05 * SR)
    for s in range(0, len(t), seg):       # sweep a band-pass upwards in small steps
        f = 400 + 6000 * (s / len(t)) ** 2
        out[s:s + seg] = filt(n[s:s + seg + 0], 'bandpass', [f * 0.7, f * 1.3])[: len(out[s:s + seg])]
    return out * (t / d) ** 2 * 0.5


# C - G - Am - F, one chord per bar (bright and happy)
CHORDS = [(60, 64, 67), (55, 59, 62, 67), (57, 60, 64), (53, 57, 60, 65)]
ROOTS = [36, 43, 45, 41]


def bar_at(b):
    return GRID0 + b * 4 * BEAT


# pickup before the first bar: two plucks
add(pluck(67, 0.3), 0.0, 0.8, 0.2)
add(pluck(72, 0.3), 0.25, 0.8, -0.2)

sections = {0: 'light', 1: 'light', 2: 'break', 3: 'drop', 4: 'drop', 5: 'drop', 6: 'drop', 7: 'end'}
for b in range(8):
    kind = sections[b]
    t0 = bar_at(b)
    ch, root = CHORDS[b % 4], ROOTS[b % 4]
    if kind == 'end':
        add(kick(), t0, 1.0)
        add(crash(), t0, 0.7)
        for i, m in enumerate(ch + (ch[0] + 12,)):
            add(pluck(m + 12, 1.2, 4500), t0 + i * 0.03, 0.9, (i - 2) * 0.2)
        add(bass(root, 1.1), t0, 1.0)
        continue
    if kind == 'break':
        # stop at 4.3 with the whoosh; pad + riser + snare roll into the drop at 6.5
        add(pad(ch, 2.0), t0 - 0.2, 1.0)
        add(riser(1.9), t0 + 0.1, 1.0)
        for i in range(16):
            at = t0 + 1.0 + i * 0.0625
            add(clap(), at, 0.25 + 0.6 * i / 16, 0)
        continue
    for beat in range(4):
        at = t0 + beat * BEAT
        if kind == 'light':
            if beat in (0, 2):
                add(kick(), at, 0.6)
            if beat in (1, 3):
                add(clap(), at, 0.45)
            add(hat(), at + BEAT / 2, 0.6, 0.3)
            # bouncy off-beat chord plucks
            for i, m in enumerate(ch):
                add(pluck(m + 12, 0.2, 2800), at + BEAT / 2, 0.55, (i - 1) * 0.3)
        else:
            add(kick(), at, 1.0)
            if beat in (1, 3):
                add(clap(), at, 0.8)
            add(hat(), at + BEAT / 4, 0.45, -0.3)
            add(hat(True), at + BEAT / 2, 0.5, 0.3)
            add(hat(), at + 3 * BEAT / 4, 0.4, -0.3)
            for e in range(2):        # driving 8th-note bass
                add(bass(root + (12 if e else 0), BEAT / 2 * 0.9), at + e * BEAT / 2, 1.0)
            for i, m in enumerate(ch):
                add(pluck(m + 12, 0.25, 4000), at + BEAT / 2, 0.6, (i - 1) * 0.35)
            arp = [ch[k % len(ch)] + 24 for k in (0, 1, 2, 1)]
            for k, m in enumerate(arp):  # 16th arpeggio sparkle
                add(pluck(m, 0.15, 6000), at + k * BEAT / 4, 0.28, 0.5 if k % 2 else -0.5)
    if b in (3, 5):
        add(crash(), t0, 0.8 if b == 3 else 1.0)

# kick-driven sidechain on everything but the kick feel: duck 0.18 s after each drop/end beat
duck = np.ones(N)
for b in range(3, 8):
    for beat in range(4 if b < 7 else 1):
        i = int((bar_at(b) + beat * BEAT) * SR)
        d = int(0.18 * SR)
        seg = 1 - 0.45 * np.exp(-np.arange(d) / SR * 18)
        duck[i:i + d] = np.minimum(duck[i:i + d], seg[: len(duck[i:i + d])])
L *= duck
R *= duck

# soft clip, fade the tail
mix = np.stack([L, R], 1)
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
fade = int(0.8 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.abs(mix).max() / 0.89

with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[1])

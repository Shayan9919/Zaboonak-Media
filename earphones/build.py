"""Build the earphone read-aloud reel (paper-cut film + app panels + voices, paper sounds and music).

    python3 earphones/build.py [--from 0] [--to 30] [--out out/earphones/zaboonak-earphones-FA.mp4]

Same needs as situations/build.py, whose renderer, props and mixing it uses.
"""
import sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'situations'))
import build                                                                        # noqa: E402

SR = build.SR


def sounds(T, out):
    """Signs dropping in, the earphone clicking into place, paper circles opening."""
    rng = np.random.default_rng(5); L = int(T['total'] * SR); x = np.zeros((L, 2)); c = T['cuts']; v = T['voices']
    def rustle(t, d, lo, hi, g, grain=0):
        n = int(d * SR); s = sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.normal(size=(n, 2)), axis=0); s /= np.abs(s).max()
        e = np.sin(np.linspace(0, np.pi, n)) ** 1.6
        if grain: e = e * (.35 + .65 * np.interp(np.arange(n), np.linspace(0, n, int(d * grain)), rng.random(int(d * grain)) ** 2))
        a = int(t * SR); m = min(n, L - a); x[a:a + m] += (s * e[:, None] * g)[:m]
    def ping(t, f, g, decay):
        n = int(.5 * SR); k = np.arange(n) / SR; a = int(t * SR); x[a:a + n] += (g * np.sin(2 * np.pi * f * k) * np.exp(-k * decay))[:, None]
    for t in (.05, T['bud1'] + .75, c['class'] + .45, T['bud2'] + .75): rustle(t, .34, 900, 7000, .12, 45)
    for t in (T['bud1'], T['bud2']):
        rustle(t - .85, .7, 700, 5000, .05, 30)                                     # the hand comes up
        rustle(t - .02, .05, 1500, 9000, .30); ping(t, 190, .34, 45); ping(t + .015, 2100, .07, 60)      # click
        rustle(t + .05, 1.3, 300, 5200, .16)                                        # colour washes in
    for t in (c['class'], c['end']): rustle(t - .5, 1.2, 250, 2600, .30); rustle(t - .4, .9, 2500, 9000, .10, 60)
    wavfile.write(out, SR, (np.clip(x, -1, 1) * 32000).astype(np.int16))


if __name__ == '__main__':
    build.main(HERE, sounds)

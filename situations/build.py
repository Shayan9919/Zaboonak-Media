"""Build the everyday situations reel (paper-cut film + app panels + voices, paper sounds and music).

    python3 situations/build.py [--from 0] [--to 58.4] [--out out/situations/zaboonak-situations-FA.mp4]

Needs: npm run setup, then apt install g++ libcairo2-dev fluidsynth musescore-general-soundfont, pip install mido
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
ROOT, WORK, FPS, SR = HERE.parent, HERE / 'work', 30, 48000


def run(*a, **k):
    subprocess.run([str(x) for x in a], check=True, **k)


def paper_sounds(T, out):
    """Soft paper movement: rooms sliding past, signs dropping in, the town folding up, the switch being tapped."""
    rng = np.random.default_rng(3); L = int(T['total'] * SR); x = np.zeros((L, 2)); c = T['cuts']; v = T['voices']
    def rustle(t, d, lo, hi, g, grain=0):
        n = int(d * SR); s = sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), rng.normal(size=(n, 2)), axis=0); s /= np.abs(s).max()
        e = np.sin(np.linspace(0, np.pi, n)) ** 1.6
        if grain: e = e * (.35 + .65 * np.interp(np.arange(n), np.linspace(0, n, int(d * grain)), rng.random(int(d * grain)) ** 2))
        a = int(t * SR); m = min(n, L - a); x[a:a + m] += (s * e[:, None] * g)[:m]
    for t in (c['class'], c['living'], c['bedroom']): rustle(t - .55, 1.1, 250, 2600, .30); rustle(t - .4, .8, 2500, 9000, .10, 60)
    rustle(c['house'] - .1, 2.6, 180, 1800, .30); rustle(c['end'] - .3, 2.2, 250, 2200, .22)
    for t in (.05, v['appfa']['at'], v['pat']['at'], c['class'] + .35, v['prof1']['at'] + 1.45, c['living'] + .3, v['lady']['at'] + .3, c['bedroom'] + .4, T['tap'] + .05, c['house'] + 1.7): rustle(t, .34, 900, 7000, .12, 45)
    for i in range(12): rustle(v['guide']['at'] - .7 + i * .07, .22, 1200, 8000, .09, 60)
    n = int(.12 * SR); k = np.arange(n) / SR; a = int(T['tap'] * SR); x[a:a + n] += (.30 * np.sin(2 * np.pi * 1300 * k) * np.exp(-k * 70))[:, None]
    wavfile.write(out, SR, (np.clip(x, -1, 1) * 32000).astype(np.int16))


def mix(T, out):
    st = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo'; L = T['total']; inp, g, vo = [], [], []
    for n, v in T['voices'].items():
        k = len(inp); inp.append(ROOT / 'reels/audio' / v['file']); ms = round(v['at'] * 1000)
        g.append(f"[{k}:a]{v['fx'] + ',' if v.get('fx') else ''}{st},volume={v['gain']:.3f},adelay={ms}:all=1[v{k}]"); vo.append(f'[v{k}]')
    m = len(inp); inp += [WORK / 'music.wav', WORK / 'paper.wav']
    g += [f"[{m}:a]{st},volume={T.get('musicGain', 1.0)},atrim=0:{L},afade=t=out:st={L - 1.6}:d=1.6[mus]",
          f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0:duration=longest,apad=whole_dur={L},asplit[vo][key]",
          '[mus][key]sidechaincompress=threshold=0.02:ratio=4:attack=90:release=650[duck]',
          f'[vo][duck][{m + 1}:a]amix=inputs=3:normalize=0:duration=longest,atrim=0:{L}[pre]']
    raw = WORK / 'pre.wav'; run('ffmpeg', '-y', '-v', 'error', *[x for f in inp for x in ('-i', f)], '-filter_complex', ';'.join(g), '-map', '[pre]', '-c:a', 'pcm_f32le', '-t', L, raw)
    r = subprocess.run(['ffmpeg', '-i', str(raw), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):])                       # two passes keep the quiet and loud parts as composed
    run('ffmpeg', '-y', '-v', 'error', '-i', raw, '-af', f"volume={-14 - float(j['input_i']):.2f}dB,alimiter=limit=0.77:attack=4:release=80:level=0,aresample=48000", '-ar', SR, out)


def main(here=HERE, sounds=paper_sounds):
    """Build the film in folder `here`; other paper films call this too (see earphones/build.py)."""
    global WORK; name, WORK, common = here.name, here / 'work', HERE
    p = argparse.ArgumentParser(); p.add_argument('--from', dest='a', type=float, default=0); p.add_argument('--to', dest='b', type=float)
    p.add_argument('--out', default=str(ROOT / f'out/{name}/zaboonak-{name}-FA.mp4')); p.add_argument('--sound-only', action='store_true'); o = p.parse_args()
    WORK.mkdir(exist_ok=True); run('python3', common / 'prep.py', here); T = json.loads((here / 'timeline.json').read_text()); a, b = o.a, o.b or T['total']
    for v in T['voices'].values():                           # every line equally loud
        w = wavfile.read(ROOT / 'reels/audio' / v['file'])[1].astype(float) / 32768; e = np.abs(w); v['gain'] = .16 / np.sqrt((w[e > .02] ** 2).mean())
    if not (WORK / 'music.wav').exists(): run('python3', here / 'score.py', WORK / 'music.wav')
    sounds(T, WORK / 'paper.wav'); mix(T, WORK / 'mix.wav')
    if o.sound_only: return
    run('node', common / 'captions.cjs', here)
    flags = subprocess.check_output(['pkg-config', '--cflags', '--libs', 'cairo'], text=True).split()
    run('g++', '-O3', '-march=native', '-ffast-math', '-std=c++17', '-I', common, here / 'film.cpp', '-o', WORK / 'film', *flags, '-pthread')
    frames = WORK / 'overlay'; run('rm', '-rf', frames); run('node', common / 'overlay.cjs', frames, a, b, here)
    out = Path(o.out); out.parent.mkdir(parents=True, exist_ok=True)
    film = subprocess.Popen([str(WORK / 'film'), str(WORK / 'data.txt'), str(WORK), str(round(a * FPS)), str(round(b * FPS))], stdout=subprocess.PIPE)
    run('ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', FPS, '-i', '-', '-framerate', FPS, '-i', frames / '%05d.png', '-ss', a, '-t', b - a, '-i', WORK / 'mix.wav',
        '-filter_complex', '[0:v][1:v]overlay=format=rgb,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]', '-map', '[v]', '-map', '2:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', 18, '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', b - a, out, stdin=film.stdout)
    if film.wait(): raise SystemExit('the film stopped early')
    if a <= T['cover'] < b: run('ffmpeg', '-y', '-v', 'error', '-ss', T['cover'] - a, '-i', out, '-frames:v', 1, '-q:v', 2, out.with_name(out.stem + '-cover.jpg'))
    print('wrote', out)


if __name__ == '__main__':
    main()

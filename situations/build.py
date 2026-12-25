"""Build the everyday situations reel: puppet clips + captions and app panels + voices, room sound and music.

    python3 situations/build.py [--from 0] [--to 58] [--out out/situations/reel.mp4]

Clips:  situations/clips/<shot>.mp4       Sound: situations/audio/<voice>.wav, room-<scene>.wav, music.wav
Cuts, voice times and the length are in timeline.json.
"""
import argparse, json, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FPS = 30
ROOMS = {'clinic': ('1a', '2a'), 'hall': ('2a', '3a'), 'film': ('3a', '4a'), 'kitchen': ('4a', '5')}


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


def length(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))


def mix(T, out):
    """Voices on top, music dipping under them, room sound below; -14 LUFS."""
    at = {s['id']: s['at'] for s in T['shots']}
    st = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo'
    inp, g, voices, beds = [], [], [], []
    for n, v in T['voices'].items():
        k = len(inp); inp.append(HERE / 'audio' / f'{n}.wav'); ms = round(v['at'] * 1000)
        g.append(f"[{k}:a]{v['fx'] + ',' if v.get('fx') else ''}{st},loudnorm=I=-17:TP=-2,{st},volume={v.get('gain', 1)},adelay={ms}:all=1[v{k}]"); voices.append(f'[v{k}]')
    for n, (a, b) in ROOMS.items():
        f = HERE / 'audio' / f'room-{n}.wav'
        if not f.exists():
            continue
        k = len(inp); inp.append(f); d = at[b] - at[a]
        g.append(f"[{k}:a]{st},aloop=-1:size=2e9,atrim=0:{d},volume={T.get('roomGain', .25)},afade=t=in:d=0.3,afade=t=out:st={d - 0.4:.3f}:d=0.4,adelay={round(at[a] * 1000)}:all=1[r{k}]"); beds.append(f'[r{k}]')
    m = len(inp); inp.append(HERE / 'audio' / 'music.wav'); L = T['total']
    g.append(f"[{m}:a]atrim=start={T.get('musicFrom', 0)},asetpts=PTS-STARTPTS,{st},volume={T.get('musicGain', .8)},afade=t=out:st={L - 2}:d=2[mus]")
    g.append(f"{''.join(voices)}amix=inputs={len(voices)}:normalize=0:duration=longest,apad=whole_dur={L},asplit[vo][key]")
    g.append('[mus][key]sidechaincompress=threshold=0.03:ratio=3.5:attack=120:release=700[duck]')
    g.append(f"[vo][duck]{''.join(beds)}amix=inputs={2 + len(beds)}:normalize=0:duration=longest,atrim=0:{L},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    run('ffmpeg', '-y', '-v', 'error', *[x for f in inp for x in ('-i', f)], '-filter_complex', ';'.join(g), '-map', '[a]', '-t', L, out)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--from', dest='a', type=float, default=0)
    p.add_argument('--to', dest='b', type=float)
    p.add_argument('--out', default=str(ROOT / 'out/situations/zaboonak-situations-FA.mp4'))
    o = p.parse_args()
    tl = HERE / 'timeline.json'
    T = json.loads(tl.read_text())
    for n, v in T['voices'].items():     # the panels follow the real length of each line
        v['dur'] = round(length(HERE / 'audio' / f'{n}.wav'), 3)
    tl.write_text(json.dumps(T, indent=2, ensure_ascii=False) + '\n')
    a, b = o.a, o.b or T['total']
    out = Path(o.out); out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        over = subprocess.Popen(['node', str(HERE / 'overlay.cjs'), str(tmp / 'o'), str(a), str(b)])
        mix(T, tmp / 'mix.wav')
        if over.wait():
            raise SystemExit('the captions failed to draw')
        inp, g, S = [], [], T['shots']
        for i, s in enumerate(S):
            d = (S[i + 1]['at'] if i + 1 < len(S) else T['total']) - s['at']
            f = HERE / 'clips' / f"{s['id']}.mp4"
            inp += ['-i', f]
            g.append(f"[{i}:v]trim=start={s['from']},setpts=(PTS-STARTPTS)*{s.get('slow', 1)},fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,"
                     f"crop=1080:1920,setsar=1,tpad=stop_mode=clone:stop_duration=20,trim=end_frame={round((s['at'] + d) * FPS) - round(s['at'] * FPS)},setpts=PTS-STARTPTS[c{i}]")
        n = len(S)
        g.append(f"{''.join(f'[c{i}]' for i in range(n))}concat=n={n}:v=1,trim={a}:{b},setpts=PTS-STARTPTS[film]")
        g.append(f'[film][{n}:v]overlay=format=auto,format=yuv420p[v]')
        run('ffmpeg', '-y', '-v', 'error', *inp, '-framerate', FPS, '-i', tmp / 'o/%05d.png', '-ss', a, '-t', b - a, '-i', tmp / 'mix.wav',
            '-filter_complex', ';'.join(g), '-map', '[v]', '-map', f'{n + 1}:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', 17, '-profile:v', 'high',
            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', b - a, out)
    if a <= T['cover'] < b:
        run('ffmpeg', '-y', '-v', 'error', '-ss', T['cover'] - a, '-i', out, '-frames:v', 1, '-q:v', 2, out.with_name(out.stem + '-cover.jpg'))
    print('wrote', out)


main()

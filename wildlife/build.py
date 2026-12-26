"""Makes the whole wildlife video.   python3 wildlife/build.py [out.mp4]
Needs: npm run setup, then apt install g++ libcairo2-dev pkg-config fluidsynth musescore-general-soundfont && pip install mido soundfile scipy"""
import json, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent; W = H / 'work'; out = Path(sys.argv[1] if len(sys.argv) > 1 else H.parent / 'renders/zaboonak-wildlife-FA.mp4'); out.parent.mkdir(parents=True, exist_ok=True)
run = lambda *a, **k: subprocess.run([str(x) for x in a], check=True, **k)
run('python3', H / 'voices.py', stdout=subprocess.DEVNULL); run('python3', H / 'sound.py'); run('node', H / 'text.cjs'); run('sh', H / 'compile.sh')
frames = round(json.loads((W / 'plan.json').read_text())['K']['total'] * 30)
film = subprocess.Popen([str(W / 'film'), str(W), '0', str(frames)], stdout=subprocess.PIPE)
run('ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', 30, '-i', '-', '-i', W / 'mix.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', 19, '-maxrate', '12M', '-bufsize', '24M', '-profile:v', 'high',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', frames / 30, out, stdin=film.stdout)
if film.wait(): raise SystemExit('the film stopped early')
run('ffmpeg', '-y', '-v', 'error', '-ss', 1.6, '-i', out, '-frames:v', 1, '-q:v', 2, out.with_name(out.stem + '-cover.jpg')); print('wrote', out)

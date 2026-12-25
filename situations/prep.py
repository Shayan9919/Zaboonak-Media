"""timeline.json + the recorded voices -> work/data.txt (times and loudness) for film.cpp; also fills in each line's length."""
import json, sys, wave
from pathlib import Path
import numpy as np
HERE = Path(sys.argv[1] if len(sys.argv) > 1 else __file__).resolve(); HERE = HERE if HERE.is_dir() else HERE.parent
T = json.loads((HERE / 'timeline.json').read_text())
out = [f'k {n} {T[n]}' for n in T if isinstance(T[n], (int, float))] + [f'k {n} {v}' for n, v in T['cuts'].items()]
for n, v in T['voices'].items():
    w = wave.open(str(HERE.parent / 'reels/audio' / v['file']))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, w.getnchannels()).mean(1)
    v['dur'] = round(len(x) / w.getframerate(), 3); k = w.getframerate() // 30
    r = np.array([np.sqrt((x[i:i + k] ** 2).mean()) for i in range(0, len(x), k)]); r /= r.max()
    out.append(f'v {n} {v["at"]} {v["dur"]} ' + ' '.join(f'{a:.3f}' for a in r))
(HERE / 'timeline.json').write_text(json.dumps(T, indent=2, ensure_ascii=False) + '\n')
(HERE / 'work').mkdir(exist_ok=True); (HERE / 'work/data.txt').write_text('\n'.join(out) + '\n')

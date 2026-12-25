"""Turn the recorded names (voices/raw/<code>.wav) into tight clips for the cut: trim, level, speed up to fit,
and measure mouth shapes from the sound itself (voices/voices.js: how open and how round, per frame)."""
import json, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
HERE = Path(__file__).parent; SR = 48000
langs = json.loads(subprocess.check_output(['node', '-e', f"console.log(JSON.stringify(require('{HERE}/langs.js').LANGS))"]))
ROOM = {4: .86, 3: .74, 2: .60, 1: .37}   # longest a name may last, by shot length; fast ones overlap the next shot
(HERE / 'voices/cut').mkdir(exist_ok=True); out = {}
for l in langs:
    x, sr = sf.read(HERE / f"voices/raw/{l['code']}.wav"); x = x if x.ndim == 1 else x.mean(1)
    h = sr // 100; e = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); on = np.where(e > e.max() * .07)[0]
    x = x[max(0, on[0] * h - h):(on[-1] + 2) * h]; tempo = min(2.05 if l["n"] == 1 else 1.75, max(1, len(x) / sr / ROOM[l['n']]))
    tmp = f"/tmp/v_{l['code']}.wav"; sf.write(tmp, x, sr)
    y = np.frombuffer(subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', tmp, '-af', f'highpass=f=90,atempo={tempo:.3f},aresample={SR}', '-f', 'f32le', '-ac', '1', '-']), np.float32).astype(float)
    # level by the loud part of the word, then soft-limit
    h = SR // 50; e = np.array([np.sqrt((y[i:i + h] ** 2).mean()) for i in range(0, max(1, len(y) - h), h)]); y = np.tanh(y / np.sort(e)[int(len(e) * .75):].mean() * .2 * 1.3) / 1.1
    n = int(.004 * SR); y[:n] *= np.linspace(0, 1, n); n = int(.03 * SR); y[-n:] *= np.linspace(1, 0, n)
    sf.write(HERE / f"voices/cut/{l['code']}.wav", y, SR, subtype='PCM_16')
    # mouth shapes at 30 fps
    f = SR // 30; op, ro = [], []; w = np.hanning(2 * f); fr = np.fft.rfftfreq(2 * f, 1 / SR); pad = np.concatenate([np.zeros(f // 2), y, np.zeros(3 * f)])
    for i in range(0, len(y) + f, f):
        s = np.abs(np.fft.rfft(pad[i:i + 2 * f] * w)) ** 2; low = s[(fr > 150) & (fr < 1100)].sum(); mid = s[(fr >= 1100) & (fr < 3600)].sum(); hi = s[fr >= 3600].sum()
        op.append(np.sqrt((low + mid * .6) / (1 + hi / (low + mid + 1e-9)))); ro.append(mid / (low + 1e-9))
    op = np.array(op) / (max(op) + 1e-9); op = np.clip(op ** .8 * 1.05 - .04, 0, 1); ro = np.clip(1 - np.array(ro) / .22, 0, 1) * .8
    out[l['code']] = {'dur': round(len(y) / SR, 3), 'open': [round(float(v), 2) for v in op] + [0, 0], 'round': [round(float(v), 2) for v in ro] + [0, 0]}
    print(l['code'], 'x%.2f' % tempo, out[l['code']]['dur'], end=' | ')
(HERE / 'voices/voices.js').write_text('window.VOICES=' + json.dumps(out, separators=(',', ':')) + ';\n')

"""Prepare the painted portraits: python3 people/faces.py <folder of <code>.png, 864x1152, transparent>
Adds a cream cut-out edge (art/<code>.webp) and finds each closed mouth (faces.js), so film.js can open it.
Needs: pip install mediapipe, libegl1 + libgles2, and face_landmarker.task in FACE_MODEL
(https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task)."""
import json, os, sys
from pathlib import Path
import numpy as np, mediapipe as mp
from PIL import Image, ImageFilter
from mediapipe.tasks.python import vision, BaseOptions
HERE = Path(__file__).parent; PAD, EDGE, K = 24, 11, 17
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=os.environ['FACE_MODEL']), min_face_detection_confidence=.2, min_face_presence_confidence=.2))
LINE = [61, 78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 291]; faces = {}; (HERE / 'art').mkdir(exist_ok=True)
for src in sorted(Path(sys.argv[1]).glob('*.png')):
    i = Image.open(src).convert('RGBA'); w, h = i.size; big = Image.new('RGBA', (w + 2 * PAD, h + PAD)); big.paste(i, (PAD, PAD))
    a = big.getchannel('A'); solid = a.point(lambda v: 255 if v > 90 else 0); r = EDGE
    while r > 0: solid = solid.filter(ImageFilter.MaxFilter(2 * min(r, 3) + 1)); r -= 3
    edge = solid.filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, (v - 110) * 8)))
    out = Image.new('RGBA', big.size, (255, 247, 230, 0)); out.putalpha(edge); out.alpha_composite(big); out.save(HERE / f'art/{src.stem}.webp', quality=90, method=6)
    flat = Image.new('RGBA', big.size, (170, 200, 220, 255)); flat.alpha_composite(big); rgb = np.array(flat.convert('RGB'))
    p = [(q.x * big.width, q.y * big.height) for q in det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))).face_landmarks[0]]
    pts = sorted(p[k] for k in LINE); x0, x1 = pts[0][0], pts[-1][0]; xs = np.linspace(x0, x1, K); ys = np.interp(xs, [q[0] for q in pts], [q[1] for q in pts])
    # the painted line between the lips is the darkest thing near the landmarks: follow it with one smooth path
    lum = np.array(flat.convert('L').filter(ImageFilter.GaussianBlur(1.2))).astype(float); s = max(4, int((x1 - x0) * .1)); off = np.arange(-s, s + 1)
    cost = np.array([[lum[int(round(y + o)), int(round(x))] / 40 + (o / s) ** 2 * .5 for o in off] for x, y in zip(xs, ys)]); best = cost.copy(); back = np.zeros(cost.shape, int); jump = (off[:, None] - off[None]) ** 2 * .06
    for k in range(1, K): t = best[k - 1][None] + jump; back[k] = t.argmin(1); best[k] += t.min(1)
    j = [int(best[-1].argmin())]
    for k in range(K - 1, 0, -1): j.append(int(back[k][j[-1]]))
    ys = ys + off[j[::-1]]
    faces[src.stem] = {'x0': round(x0, 1), 'x1': round(x1, 1), 'y': [round(float(v), 1) for v in ys], 'lip': round(max(p[17][1] - p[14][1], (x1 - x0) * .13), 1), 'chin': round(p[152][1], 1)}
(HERE / 'faces.js').write_text('window.FACES = ' + json.dumps(faces, separators=(',', ':')).replace('},', '},\n') + ';\n'); print(len(faces), 'faces')

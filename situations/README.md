# Everyday situations reel (paper-cut style)

Four moments where Zaboonak helps, told by paper people in the four rooms of one paper house: a doctor's visit
(two-way conversation), a lecture (speech mode), grandparents and an old film (live subtitles), and a travel video
that folds up out of a tablet (video dubbing). Each room has no colour until the translation arrives. 58 seconds, 1080×1920.

Everything is drawn in code; no AI images and no credits. The voices are the lines already recorded in `reels/audio/`.

| File | What |
|---|---|
| `paper.h` | The renderer (C++ and cairo): every sheet gets paper fibres, a cut edge, folds, and a shadow that grows with its height |
| `people.h` | The paper people: faces, hair, clothes, arms and hands |
| `film.cpp` | The rooms, the house, the night sky, the camera and the caption signs |
| `captions.html` | Farsi text on the caption signs |
| `overlay.html` | App panels (English), Farsi subtitles and the end card |
| `timeline.json` | When rooms change and lines are spoken. Rooms change on the music's bar lines (3.2 s a bar) |
| `score.py` | The music |
| `build.py` | Makes the whole video |

```
apt install g++ libcairo2-dev pkg-config fluidsynth musescore-general-soundfont && pip install mido
python3 situations/build.py                      # whole video -> out/situations/
python3 situations/build.py --from 28 --to 36 --out out/part.mp4
```

After changing `score.py`, delete `work/music.wav` so it is made again.

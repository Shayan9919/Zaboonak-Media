# The flying carpet reel

Story: every language is a thread. The greetings are pulled onto a loom, woven into the Zaboonak carpet, and the carpet flies through Azadi Tower past Paris and London.

1. `python3 pattern.py` draws the carpet, one pixel per knot; `python3 words.py` writes the yarn lettering paths (needs `Hershey-Fonts` and the npm package `hanzi-writer-data`, path in `HANZI`).
2. `OIDN=<folder> ./build.sh` compiles `film.cpp` (Embree 4 + Open Image Denoise 2).
3. `/tmp/carpet-film 0 870 1 <frames> 6 1` renders. Finished frames are skipped, so it can be resumed. For a quick look: `/tmp/carpet-film 500 501 1 <frames> 4 .5`.
4. `python3 score.py` plays the score with fluidsynth (apt: `fluidsynth musescore-general-soundfont`).
5. `python3 finish.py <frames> <out.mp4>` adds the captions and end card; `finish.py <frames> <out.png> still 12 16.7` shows single moments.

Captions use Noto Nastaliq Urdu (OFL). Its Arabic subset has no full stop, so captions carry none.

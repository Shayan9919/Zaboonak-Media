# «غیبت ممنوع!» · No gossiping!

A 47-second paper-cut comedy. Two Iranian aunties on a tram abroad gossip about everyone around them, sure that nobody
understands Farsi. Everybody has Zaboonak in their ears, the dog included. Caught, they fold up like paper, until one peeks
out to ask the man with the nose whether he is single.
Pictures, animation, music and sounds are made in code. Only the voices are generated.

| File | What |
|---|---|
| `voices/raw/` | Gemini TTS through Renoise: Akhtar Gacrux, Mahin Sulafat, Jonas Achird, the hat Algenib, Madame Aoede, app voice Iapetus |
| `voices.py` | Trims the lines and lays out the whole film: change the gaps here and picture, words and sound all follow |
| `people.h` | The nine passengers and the lady on the poster: clothes, faces, the grand nose, the pot hat, earphones |
| `film.cpp` | The tram and the city going by, bags, dog, newspapers, camera, moods (`mood`), gestures (`arms`), folding up (`pleated`), subtitles, last page |
| `text.html`, `text.cjs` | Every word on screen |
| `sound.py` | The score, tram and paper sounds and the mix |
| `paper.h`, `kit.h` | The paper renderer and small helpers from the lying translator reel |

```
apt install g++ libcairo2-dev pkg-config fluidsynth musescore-general-soundfont && pip install mido soundfile scipy
python3 tram/build.py                          # everything, about six minutes
tram/still.sh out.jpg 2 26.9 38                # moments to look at (after a build)
```

The translations in the app scenes are written by hand; the app's own answers were not checked.

# Wildlife: the Iranian student

A 59-second comedy reel. A hushed Farsi narrator films a lecture as if it were a jungle: a lion teaches in German, a parrot, a fox and a panda
whisper in Spanish, French and Chinese, and the student nods along without understanding a word. Then an earphone goes in, and it turns out
nobody else had understood anything either. Pictures, animation, music and forest sounds are made in code. Only the voices are generated.

| File | What |
|---|---|
| `voices/raw/` | Gemini TTS through Renoise: narrator Enceladus, lion Algenib, parrot and laughter Leda, fox Aoede, panda Umbriel, student Achird, app voice Iapetus |
| `voices.py` | Trims the lines and lays out the whole film: change the gaps here and picture, words and sound all follow |
| `animals.h` | The folded lion, parrot, fox and panda, and the leaves |
| `film.cpp` | The set, camera, light, bubbles, narrator strips and last page |
| `text.html`, `text.cjs` | Every word on screen |
| `sound.py` | Score, forest sounds and the mix |
| `paper.h`, `people.h`, `props.h` | The paper renderer and people, copied from the everyday situations reel (`situations/`) |

```
apt install g++ libcairo2-dev pkg-config fluidsynth musescore-general-soundfont && pip install mido soundfile scipy
python3 wildlife/build.py                          # everything, about four minutes
wildlife/still.sh out.jpg 3.2 22 48                # moments to look at (after a build)
```

The Farsi in the app scene is written by hand; the app's own answer was not checked.

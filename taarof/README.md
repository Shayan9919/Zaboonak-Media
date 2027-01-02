# «قابل نداره!» · Be my guest!

A 55-second paper-cut comedy about taarof. Agha Reza, a Persian shopkeeper in Germany, politely tells every customer «قابل نداره» and
they believe him: the pastries, the pistachios, the shelves, the counter and the carpet under his feet all leave. With Zaboonak he finally
says the price. That night the German says «قابل نداره» to him.
Pictures, animation, music and sounds are made in code. Only the voices are generated.

| File | What |
|---|---|
| `voices/raw/` | Gemini TTS through Renoise: Agha Reza Algenib, German Zubenelgenubi, Spanish Pulcherrima, Italian Puck, the hat Rasalgethi, caller Laomedeia, app voice Iapetus |
| `voices.py` | Trims the lines and lays out the whole film: change the gaps here and picture, words and sound all follow |
| `people.h` | The tram reel's passengers plus Agha Reza, the German (raincoat and apron), the Spanish and the Italian customer |
| `film.cpp` | The shop and its goods, people standing and walking (`stand`), the parade, the carpet, the street queue, the restaurant, camera, moods, subtitles, last page |
| `text.html`, `text.cjs` | Every word on screen |
| `sound.py` | The score, shop and paper sounds and the mix |
| `paper.h`, `kit.h` | The paper renderer and small helpers from the earlier paper reels |

```
apt install g++ libcairo2-dev pkg-config fluidsynth musescore-general-soundfont && pip install mido soundfile scipy
python3 taarof/build.py                          # everything, about five minutes
taarof/sheet.sh out.jpg 2 15.6 24.4              # moments to look at (after a build)
```

The translations in the app scene are written by hand; the app's own answers were not checked.

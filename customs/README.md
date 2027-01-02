# «مامان بزرگ در گمرک» · Grandma at customs

A 56-second paper-cut comedy. A French customs officer pulls a mysterious green bag out of an Iranian grandma's suitcase, then کشک, then
seven-year-old ترشی, and the suitcase never ends. He confiscates everything until Zaboonak tells him, in French, that it is food for her
grandson. The whole airport eats it, and the hungry grandson gets one bean.
Pictures, animation, music and sounds are made in code. Only the voices are generated.

| File | What |
|---|---|
| `voices/raw/` | Gemini TTS through Renoise: grandma Gacrux, officer Alnilam, Italian Puck, Spanish Pulcherrima, German Rasalgethi, grandson Sadachbia, app voice Erinome, last page Iapetus |
| `voices.py` | Trims the lines and lays out the whole film: change the gaps here and picture, words and sound all follow |
| `people.h` | The earlier reels' people plus grandma (`NANA`), the officer (`COP`, his cap comes off) and the grandson (`KID`) |
| `film.cpp` | The airport hall, the belt, the suitcase and its food, the pressure cooker, camera, moods, subtitles, last page |
| `text.html`, `text.cjs` | Every word on screen |
| `sound.py` | The score, sounds and the mix |
| `paper.h`, `kit.h` | The paper renderer and small helpers from the earlier paper reels |

```
apt install g++ libcairo2-dev pkg-config fluidsynth musescore-general-soundfont && pip install mido soundfile scipy
python3 customs/build.py                         # everything, about five minutes
customs/sheet.sh out.jpg 1 10 15.5 35            # moments to look at (after a build)
```

The French in the app scene is written by hand; the app's own answer was not checked.

# «مترجم دروغگو» · The lying translator

A 58-second paper-cut comedy. An Iranian mother meets her son's girlfriend's Italian family, and he is the only one who
speaks both languages. She says the pasta tastes like shoe; he says she loves it. Every lie makes his paper nose longer
and his face more crumpled, until Zaboonak lands on the table and everybody understands everybody.
Pictures, animation, music and sounds are made in code. Only the voices are generated.

| File | What |
|---|---|
| `voices/raw/` | Gemini TTS through Renoise: mother Sulafat, son Achird, Italian mother Gacrux, father Algenib, girlfriend Leda, app voice Iapetus |
| `voices.py` | Trims the lines and lays out the whole film: change the gaps here and picture, words and sound all follow |
| `family.h` | The five people, their faces, the growing nose, scrunched paper (`crease`) and the paper ball |
| `film.cpp` | The room, food, cat, portrait, camera, moods (`mood`), gestures (`arms`), subtitles and last page |
| `text.html`, `text.cjs` | Every word on screen |
| `sound.py` | The tarantella, table sounds and the mix |
| `paper.h`, `kit.h` | The paper renderer and small helpers from the wildlife reel |

```
apt install g++ libcairo2-dev pkg-config fluidsynth musescore-general-soundfont && pip install mido soundfile scipy
python3 liar/build.py                          # everything, about six minutes
liar/still.sh out.jpg 2 23.6 43                # moments to look at (after a build)
```

The translations in the app scenes are written by hand; the app's own answers were not checked.

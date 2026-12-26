# "Yes, yes!"

A 33-second reel: a newcomer says yes to everything he doesn't understand, and everything he agreed to stays with him.
One continuous walk in the style of a side-scrolling game. Pictures, animation, music and effects are made in code. Only the voices are generated.

| File | What |
|---|---|
| `kit.js` | Drawing kit: flat shapes with one hard shade, limbs, text |
| `cast.js` | One rig for all people (the man, barber, pizza chef, neighbour, marathon official) and five dogs |
| `street.js` | Sky from morning to sunset, layers, shops, the bricks underground |
| `film.js`, `index.html` | What happens (`window.renderAt(t)`), score panel, pause screen, end card, cover |
| `timeline.js` | When lines are heard and things happen; the picture and the sound both read it |
| `voices/raw/` | Gemini TTS through Renoise: the man Achird, barber Algenib, chef Laomedeia, neighbour Gacrux, official Puck, app voice Iapetus, closing line Despina |
| `voices.py`, `sound.py` | Trim the voices and measure mouth shapes; score, effects and mix |

```
apt install fluidsynth musescore-general-soundfont && pip install scipy soundfile mido
python3 yes/voices.py && python3 yes/sound.py && node yes/render.cjs     # about two minutes
node yes/still.cjs out/stills 4.3 16.3                                   # moments to look at
```

The app scene's Farsi is written by hand; the app's own answer was not checked. Fonts: Lalezar, Vazirmatn, Manrope, Press Start 2P (all SIL OFL).

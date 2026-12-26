# «جیگرتو بخورم» · "I'll eat your liver"

A 36-second comic: Farsi sayings translated word for word, and what the English speaker pictures. Pictures, animation,
music and effects are made in code. Only the voices are generated.

| File | What |
|---|---|
| `ink.js` | Drawing kit: brush-ink outlines that move like hand-drawn animation, halftone shadows, faces, arms, hands, bubbles |
| `cast.js` | Grandma, the neighbour (Nigel), Sara, Emma, Reza, the guest, the paramedic |
| `film.js`, `index.html` | The nine scenes (`window.renderAt(t)`) |
| `timeline.js` | When scenes change and lines are heard; the picture and the sound both read it |
| `voices/raw/` | Gemini TTS through Renoise: grandma and the closing line Sulafat, Sara Despina, Reza Achird, Emma Leda, neighbour Zubenelgenubi, word-for-word voice Charon, app voice Iapetus |
| `voices.py`, `sound.py` | Trim the voices and measure mouth shapes; score, effects and mix |

```
apt install fluidsynth musescore-general-soundfont && pip install scipy soundfile mido
python3 sayings/voices.py && python3 sayings/sound.py && node sayings/render.cjs     # about two minutes
node sayings/still.cjs out/stills 4.3 7.6                                            # moments to look at
```

The translation in the app scene is a plain sentence («یعنی خیلی دوستت دارم!») chosen because the app's own answer to the
saying itself was not checked. Fonts: Vazirmatn, Manrope, Bangers (all SIL OFL).

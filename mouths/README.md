# One mouth, 50 languages

A 31-second reel. In Farsi «زبان» means both *tongue* and *language*, so one screen-print mouth says all 50 of the
app's languages, faster and faster, and the tongue rolls out with «بیش از ۵۰ زبان».

- `langs.js`: the languages, their order and the length of each shot. Same list as the app's `translation_languages.dart`.
- `draw.js`, `film.js`, `index.html`: the drawing kit and the film (`window.renderAt(t)`).
- `voices/raw/`: each language saying its own name (Gemini TTS through Renoise). `voices.py` trims and speeds them up, and measures the mouth shapes from the sound.
- `sound.py`: the music (synthesised, 150 BPM, every cut on the beat) and the mix.
- `build_fonts.py`: cuts the fonts down to the letters used (Fira Sans Extra Condensed, Noto Sans, Vazirmatn; all SIL OFL).

Make it: `pip install scipy soundfile`, then `python3 mouths/voices.py && python3 mouths/sound.py && node mouths/render.cjs` (about a minute on a cloud machine).
Look at moments: `node mouths/still.cjs out/stills 3.5 24.7`. Preview: `npm run preview`, open `/mouths/`.

# Read aloud through earphones (paper-cut style)

Two people at a cafe, then a classroom. The world has no colour and sounds as if heard through a wall until an earphone
goes in; then colour spreads from the ear, the music opens up and the app reads the sentence aloud in everyday spoken
Farsi. 30 seconds, 1080×1920.

It uses the renderer, people, props and mixing in `situations/`.

| File | What |
|---|---|
| `film.cpp` | Cafe, classroom, end scene, the paper streamers that carry voices, the earphones |
| `captions.html`, `overlay.html` | Farsi signs; app panels (English) and end card |
| `timeline.json` | When earphones go in (`bud1`, `bud2`), scenes change and lines are spoken (3 s a bar) |
| `score.py` | The music |
| `build.py` | Makes the whole video |

```
python3 earphones/build.py            # packages: see situations/README.md
```

Voices are in `reels/audio/earphones/`. English: Kokoro (free, Apache 2.0). Farsi: Gemini TTS through Renoise, voice Iapetus. To use the app's own voice for everything:
`SONIOX_API_KEY=… python3 reels/make_audio.py earphones`, then build again and check the times in `timeline.json`.
After changing `score.py`, delete `work/music.wav` so it is made again.

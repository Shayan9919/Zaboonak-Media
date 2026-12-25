# 50 languages, 50 people

The same cut, voices and music as `mouths/`, with an illustrated person in national dress saying each name and that country's flag at the top left.

- `people.js`: flag, voice and dress for each language, and the full painting prompt (`require('./people/people.js').prompt('ru')`).
- `art/`: the 50 portraits (Seedream 5.5, transparent). `faces.py` adds the cut-out edge and finds each closed mouth (`faces.js`); `film.js` opens that mouth with the voice.
- `flags/`: from flag-icons (MIT).
- `voices/`: names recorded again for this film only. Russian is a woman here, so she has her own recording.

Make it: `python3 mouths/voices.py people && python3 mouths/sound.py people && node mouths/render.cjs people` (about two minutes on a cloud machine).
Look at moments: `FILM=people node mouths/still.cjs out/stills 5.1 24.7`. Preview: `npm run preview`, open `/people/`.

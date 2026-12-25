# Zaboonak media

Code-made videos for the Zaboonak app (Farsi زبونک): Instagram reels, the opening animation and the
sign-in film. Every video is an HTML page that draws any moment through `window.renderAt(t)`;
a render script opens it in headless Chrome, captures every frame at 30 fps and encodes with ffmpeg.
The 3D reels in `studio/` do the same in C++: a film gives a 3D world and flat lettering for any moment.
Nothing is screen-recorded, so the same source always gives the same video.

## Setup

`npm run setup` installs ffmpeg, Chrome, puppeteer-core and the Python packages. On a Claude Code
cloud machine it runs by itself at session start (`.claude/settings.json` → `scripts/cloud-session.sh`,
log in `/tmp/media-setup.log`). Chrome is found by `tools/chrome.cjs` / `tools/chrome.py`
(`CHROME_PATH` overrides).

## Folders

| Folder | What | Make it |
|---|---|---|
| `reels/` | Instagram reels, 1080×1920, one HTML page per reel; `common.css`/`common.js` hold the phone, captions and end card | `npm run reel -- <name>` → `out/reels/zaboonak-<name>-FA.mp4` + cover |
| `reels/audio/` | Voice lines and scores per reel, already recorded | voices: `SONIOX_API_KEY=… python3 reels/make_audio.py <reel>`; scores: `make_reel_scores.py`, `make_score.py`; 3D films: `make_santur_score.py` |
| `studio/` | The bright 3D look: a C++ renderer (path traced with Embree, Open Image Denoise, Bullet physics) and its films: `flip` (bubbles flip into Farsi), `offer` (what people get, 30 s) | `npm run studio -- offer` → `out/studio/` (about 80 min); `-- offer preview` for a quick rough one |
| `opening/` | The app's opening animation | `npm run opening -- out/opening 1-71` → PNG frames |
| `signin-film/` | Painted looping film behind the sign-in buttons | `npm run signin` → `out/signin-film/<layout>/` |
| `brand/` | Logos and app artwork (see below) | |
| `reference/` | Finished videos the owner approved: the look to match and build on | |
| `out/` | Scratch renders (not committed) | |
| `renders/` | Finished videos to keep: commit them here so the owner can download them from GitHub | |

One moment of a 3D film, or a contact sheet of several (after one `npm run studio` has built it):
`studio/build/zstudio flip out/still.png --at 5.6` or `--sheet 1,5.6,8,12 --scale .25`. Scene times and texts are in `studio/src/<film>.cpp`.

Preview any page: `npm run preview`, then open `/reels/<name>.html?t=5` to see one moment.

## Brand and reference

- `brand/logo.png`: the two speech bubbles (turquoise + yellow) with the smiling white face; `logo-mark.png` is the same with a see-through face; `app-icon-1024.png` is the store icon; `wordmark.png` is «زبونک» with the line «ترجمه همزمان، مکالمه آسان».
- Colours: logo turquoise **#12AFBB** (the app's dark-mode accent), the logo yellow, dark navy text, near-black backgrounds with soft turquoise/amber glows (see the reel covers).
- Fonts: Vazirmatn for Farsi, Manrope for English (both in `reels/`).
- `brand/feature-art/`: the app's own feature illustrations (conversation, speech, phone translation, video translation, light and dark).
- `reference/reels/`: the 7 Farsi feature reels + covers (conversation, speech, subtitles, dub, who, why, highlights). Their sources are in `reels/`.
- `reference/story/`: the launch story for Instagram stories (with music).
- `reference/opening/`: the opening animation as it ships in the app.
- `reference/signin-film/`: the painted sign-in film (tall layout) and stills of each scene before and after the colour reveal. The owner approved this painted style after rejecting several others.
- Watch a reference video before starting a new one in the same family: match its pacing, caption style, end card and sound level (-14 LUFS).

## Rules (from the owner)

- **Name:** the app is **Zaboonak** / **زبونک**. Never "Zabanak" / "زبانک" in anything customers see (trademark).
- **Reels:** on-screen info text (captions, titles, end card) in **Farsi**; the app UI inside the phone stays **English**.
- **One file per video, music included.** No extra copies (no "without music" versions).
- **Music:** emotional and epic, audible from the first second. Never playful, poppy or "cartoon".
- **Farsi spacing:** full spaces, never half-spaces (U+200C): «می شود»، «ویدیو ها». Put a no-break space (U+00A0) after «می/نمی» and before «ها/های». Spell «ویدیو» (never «ویدئو»), «گفتگو», «جستجو», «همزمان». Persian digits in Vazirmatn.
- **Other languages** must be grammatically correct (gender, agreement).
- **No technical wording or provider names** on screen: say what the person experiences ("Processing your video"), never "uploading", "server", or a vendor's name.
- **Numbers** (free minutes, trial hours, language count) come from the live app; ask the owner before reusing old figures.
- Each scene only translates what the speaker says; don't add extra beats.
- **Check before showing:** render stills at key moments and look at them (clipping, overlaps, Farsi shaping) before calling a video done.
- **Keys:** never commit API keys. The voice key comes only from the `SONIOX_API_KEY` environment variable.
- The sign-in film's fonts load from Google Fonts. If a cloud machine can't reach it, the frames will use fallback fonts: check stills.
- Drawing people convincingly in code has failed before; for characters, write storyboards/prompts for AI image or video tools and bring the clips in.

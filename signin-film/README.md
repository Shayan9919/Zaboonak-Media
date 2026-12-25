# Sign-in film

The silent painted film behind the sign-in buttons: four scenes (at the doctor, in class, at work,
video translation). In each, someone can't follow what's said until the Zaboonak logo jumps into their
phone, the room floods with colour and the words appear in Farsi.

The app plays rendered MP4s. This folder is the source they're made from.

| File | What it is |
| --- | --- |
| `film.html` | The film itself, drawn in code. Open it in a browser to watch. `?layout=tall` or `?layout=compact` picks the framing; `?clean` leaves out the progress bars and scene title. |
| `render.py` | Renders `film.html` to MP4 and stills into `out/signin-film/` (copy to the app's `assets/signin_film/` to ship). |
| `signin.html` | Mockup of the sign-in screen playing those MP4s on a tall and a small phone. Open it through a local server from the repo root, e.g. `python3 -m http.server` then `/signin-film/signin.html`. |
| `logo.png` | The logo the film draws with. |

## Re-rendering after a change

```sh
cd signin-film
python3 render.py                    # both layouts, about a minute each
python3 render.py --layout compact   # just one
```

Needs Google Chrome and `ffmpeg` (`brew install ffmpeg`). Frames are drawn one by one at exactly
30 fps, not screen-recorded, so a re-render is identical unless `film.html` changed.

## Output (`out/signin-film/<layout>/`, shipped in the app as `assets/signin_film/<layout>/`)

- `film.mp4`: all four scenes, 40.8 s, made to loop. This is what the screen plays. The current
  scene is `floor(position / 10.2 s)`; the app draws the progress bars and scene title itself.
- `scene1.mp4` … `scene4.mp4`: the same scenes as separate clips.
- `sceneN_start.jpg`: first frame after the fade-in (use as the poster while the video loads).
- `sceneN_colour.jpg`: the scene in full colour (use instead of the video when Reduce Motion is on).

Layouts: `tall` (720×880) is for modern phones; `compact` (720×756) is for short screens such as the
iPhone SE, with its own camera framing so nothing important hides under the sign-in panel.

## Not wired into the app yet

`assets/signin_film/` is not listed in `pubspec.yaml`. When the sign-in screen is built, add only
what it plays (each layout's `film.mp4` and `scene1_*.jpg`, about 8 MB together). The per-scene clips
don't need to ship.

## Texts used in the film

- Doctor (English): One tablet, twice a day, after meals. → یک قرص، روزی دو بار، بعد از غذا.
- Class (Chinese): 线粒体是细胞的发电站，为细胞提供能量。 → میتوکندری، نیروگاه سلول است و انرژی‌اش را تأمین می‌کند.
- Work (Spanish): ¡Bienvenida al equipo! ¿Un café después? → به تیم خوش اومدی! بعدش یه قهوه بخوریم؟
- Video (English): I've waited my whole life for this moment! → یه عمر منتظر این لحظه بودم!

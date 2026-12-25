#!/usr/bin/env python3
"""Render the sign-in film to MP4, per layout: film.mp4 (all four scenes, for looping),
one clip per scene, and still images.

Opens film.html in headless Chrome, draws every frame at exactly 30 fps through the page's
window.__film hook, receives each frame as a PNG over a local HTTP server, then encodes with
ffmpeg. Nothing is screen-recorded, so every run gives the same frames.

    python3 render.py                      # both layouts into out/signin-film
                                           # (copy them to the app's assets/signin_film to ship)
    python3 render.py --layout compact     # one layout
    python3 render.py --out /tmp/film      # somewhere else

Needs Chrome and ffmpeg (`npm run setup` installs them on a cloud machine; macOS: brew install ffmpeg).
"""
import argparse
import http.server
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'tools'))
from chrome import CHROME_ARGS, chrome_path  # noqa: E402

FPS = 30
STILLS = {'start': 0.6, 'colour': 7.0}  # seconds into each scene

# Injected into the page: waits for every scene to be painted, then posts each frame.
DRIVER = """
<script>
(async () => {
  while (!window.__film) await new Promise(r => setTimeout(r, 100));
  window.__capture = true;
  const { frame, LOOP, scenes, fps, canvas } = window.__film;
  const n = Math.round(LOOP * fps);
  for (let k = 0; k < scenes; k++) {
    for (let i = 0; i < n; i++) {
      frame(k * LOOP + i / fps);
      const png = await new Promise(r => canvas.toBlob(r, 'image/png'));
      await fetch(`/frame?k=${k}&i=${i}`, { method: 'POST', body: png });
    }
  }
  await fetch('/done', { method: 'POST' });
})();
</script>
"""


def capture(layout, frames_dir):
    done = threading.Event()
    page = (HERE / 'film.html').read_text().replace('</canvas>', '</canvas>' + DRIVER, 1)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(HERE), **kw)

        def log_message(self, *a):
            pass

        def do_GET(self):
            if urlparse(self.path).path == '/render.html':
                body = page.encode()
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                super().do_GET()

        def do_POST(self):
            url = urlparse(self.path)
            body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
            if url.path == '/frame':
                q = parse_qs(url.query)
                out = frames_dir / f"scene{int(q['k'][0]) + 1}" / f"{int(q['i'][0]):04d}.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(body)
            elif url.path == '/done':
                done.set()
            self.send_response(204)
            self.end_headers()

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(('127.0.0.1', 0), Handler) as server:
        port = server.server_address[1]
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as profile:
            chrome = subprocess.Popen([
                chrome_path(), '--headless=new', '--disable-gpu', *CHROME_ARGS,
                f'--user-data-dir={profile}', '--window-size=760,1000',
                f'http://127.0.0.1:{port}/render.html?layout={layout}&clean',
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                if not done.wait(timeout=1800):
                    sys.exit(f'{layout}: timed out waiting for frames')
            finally:
                chrome.terminate()
                chrome.wait(timeout=10)
        server.shutdown()


def encode(frames_dir, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    for scene in sorted(p for p in frames_dir.iterdir() if p.is_dir()):
        mp4 = out_dir / f'{scene.name}.mp4'
        subprocess.run([
            'ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(scene / '%04d.png'),
            '-c:v', 'libx264', '-preset', 'slow', '-crf', '24', '-pix_fmt', 'yuv420p',
            '-profile:v', 'high', '-movflags', '+faststart', '-an', str(mp4),
        ], check=True)
        for name, sec in STILLS.items():
            src = scene / f'{round(sec * FPS):04d}.png'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(src), '-q:v', '3',
                            str(out_dir / f'{scene.name}_{name}.jpg')], check=True)
        print(f'  {mp4.relative_to(out_dir.parent)}  {mp4.stat().st_size / 1e6:.2f} MB')
    # all four scenes in one file: what the sign-in screen loops (scene = time // 10.2 s)
    clips = sorted(out_dir.glob('scene[0-9].mp4'))
    listing = out_dir / 'concat.txt'
    listing.write_text(''.join(f"file '{c.name}'\n" for c in clips))
    film = out_dir / 'film.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(listing),
                    '-c', 'copy', '-movflags', '+faststart', str(film)], check=True)
    listing.unlink()
    print(f'  {film.relative_to(out_dir.parent)}  {film.stat().st_size / 1e6:.2f} MB  (all scenes, loops)')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--layout', choices=['tall', 'compact'], action='append')
    ap.add_argument('--out', type=Path, default=HERE.parent / 'out' / 'signin-film')
    args = ap.parse_args()
    for tool in ('ffmpeg',):
        if not shutil.which(tool):
            sys.exit(f'{tool} not found')
    for layout in args.layout or ['tall', 'compact']:
        print(f'{layout}: capturing frames…')
        with tempfile.TemporaryDirectory() as tmp:
            frames = Path(tmp)
            capture(layout, frames)
            encode(frames, args.out / layout)


if __name__ == '__main__':
    main()

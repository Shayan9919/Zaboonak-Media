"""Finds a Chrome to render with, on a Mac or on a Linux cloud machine (same order as chrome.cjs)."""
import os
import shutil
from pathlib import Path

CHROME_ARGS = ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars', '--mute-audio']


def chrome_path():
    tries = [os.environ.get('CHROME_PATH'), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']
    cache = Path.home() / '.cache' / 'puppeteer' / 'chrome'
    if cache.is_dir():
        for v in sorted(cache.iterdir(), reverse=True):
            tries += [v / 'chrome-linux64' / 'chrome',
                      v / 'chrome-mac-arm64' / 'Google Chrome for Testing.app' / 'Contents' / 'MacOS' / 'Google Chrome for Testing']
    tries += [shutil.which(n) for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser')]
    for p in tries:
        if p and Path(p).exists():
            return str(p)
    raise SystemExit('No Chrome found. Run `npm run setup`, or set CHROME_PATH.')

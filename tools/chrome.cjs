// Finds a Chrome to render with, on a Mac or on a Linux cloud machine.
// Order: $CHROME_PATH, the Mac app, the Chrome that `npm run setup` downloads, then chrome/chromium on the PATH.
const fs = require('fs'), os = require('os'), path = require('path');
const { execFileSync } = require('child_process');

function chromePath() {
  const tries = [process.env.CHROME_PATH, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'];
  const cache = path.join(os.homedir(), '.cache', 'puppeteer', 'chrome');
  if (fs.existsSync(cache)) {
    for (const v of fs.readdirSync(cache).sort().reverse()) {
      tries.push(path.join(cache, v, 'chrome-linux64', 'chrome'),
        path.join(cache, v, 'chrome-mac-arm64', 'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing'));
    }
  }
  for (const name of ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser']) {
    try { tries.push(execFileSync('which', [name]).toString().trim()); } catch { /* not installed */ }
  }
  const found = tries.find(p => p && fs.existsSync(p));
  if (!found) throw new Error('No Chrome found. Run `npm run setup`, or set CHROME_PATH.');
  return found;
}

// Flags a cloud container needs (no sandbox as root, small /dev/shm); harmless on a Mac.
const CHROME_ARGS = ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars', '--mute-audio'];

module.exports = { chromePath, CHROME_ARGS };

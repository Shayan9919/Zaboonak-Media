#!/usr/bin/env bash
# Installs everything rendering needs: ffmpeg, Chrome, the Node and Python packages.
# Safe to run again. Runs by itself at the start of every Claude Code cloud session.
set -euo pipefail
cd "$(dirname "$0")/.."

SUDO=""; [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null && SUDO="sudo -n"

if ! command -v ffmpeg >/dev/null; then
  if command -v apt-get >/dev/null; then
    $SUDO apt-get update -qq && $SUDO apt-get install -y -qq ffmpeg >/dev/null
  elif command -v brew >/dev/null; then
    brew install ffmpeg
  else
    echo "Install ffmpeg yourself, then run this again." >&2; exit 1
  fi
fi

npm install --no-audit --no-fund --silent
python3 -m pip install -q -r requirements.txt 2>/dev/null \
  || python3 -m pip install -q --break-system-packages -r requirements.txt

if ! node -e "require('./tools/chrome.cjs').chromePath()" 2>/dev/null; then
  if [ "$(uname)" = "Linux" ]; then
    $SUDO npx --yes @puppeteer/browsers install chrome@stable --path "$HOME/.cache/puppeteer" --install-deps >/dev/null \
      || npx --yes @puppeteer/browsers install chrome@stable --path "$HOME/.cache/puppeteer" >/dev/null
  else
    npx --yes @puppeteer/browsers install chrome@stable --path "$HOME/.cache/puppeteer" >/dev/null
  fi
fi

echo "Ready: ffmpeg $(ffmpeg -version | head -1 | cut -d' ' -f3), Chrome at $(node -e "console.log(require('./tools/chrome.cjs').chromePath())")"

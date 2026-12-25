#!/usr/bin/env bash
# Installs what the C++ renderer in studio/ needs (Linux): a compiler, Embree, Bullet, HarfBuzz, FreeType
# and Open Image Denoise. `npm run studio` runs it when something is missing. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")/.."
[ "$(uname)" = "Linux" ] && [ "$(uname -m)" = "x86_64" ] || { echo "The C++ studio is set up for 64-bit Linux, such as a Claude Code cloud machine." >&2; exit 1; }

SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
PACKAGES=(g++ cmake pkg-config ffmpeg libembree-dev libbullet-dev libharfbuzz-dev libfreetype-dev)
if ! dpkg -s "${PACKAGES[@]}" >/dev/null 2>&1; then
  $SUDO apt-get update -qq
  $SUDO apt-get install -y -qq "${PACKAGES[@]}" >/dev/null
fi

OIDN=2.3.3
OIDN_SHA=3c385230d9e6f63527ba72f2229594dbac5051674219d72e0044b5d0b841796f
DIR=studio/third_party/oidn-$OIDN.x86_64.linux
if [ ! -d "$DIR" ]; then
  mkdir -p studio/third_party
  curl -sSfL -o studio/third_party/oidn.tgz "https://github.com/RenderKit/oidn/releases/download/v$OIDN/oidn-$OIDN.x86_64.linux.tar.gz"
  echo "$OIDN_SHA  studio/third_party/oidn.tgz" | sha256sum -c --quiet
  tar xzf studio/third_party/oidn.tgz -C studio/third_party
  rm studio/third_party/oidn.tgz
fi

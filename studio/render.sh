#!/usr/bin/env bash
# Builds the C++ renderer and makes a finished reel with its music and cover:
#   npm run studio -- offer             → out/studio/zaboonak-offer-FA.mp4 + cover (30 s of film takes about 80 minutes on 4 cores)
#   npm run studio -- offer preview     small and rough, a few minutes
# Films: flip, offer.
# The picture is made in parts of 47 frames. After a stop, run it again: finished parts are kept
# as long as the renderer and its assets have not changed.
set -euo pipefail
cd "$(dirname "$0")/.."
FILM=${1:-flip}; MODE=${2:-final}

bash scripts/setup-studio.sh
cmake -S studio -B studio/build -DCMAKE_PREFIX_PATH="$PWD/studio/third_party/oidn-2.3.3.x86_64.linux" >/dev/null
cmake --build studio/build -j"$(nproc)" | tail -1

FRAMES=$(studio/build/zstudio "$FILM" frames)

if [ "$MODE" = preview ]; then SIZE=(--scale .3 --spp 4); NAME=zaboonak-$FILM-FA-preview; else SIZE=(--spp 8); NAME=zaboonak-$FILM-FA; fi
KEY=$(cat studio/build/zstudio studio/assets/* | sha256sum | cut -c1-12)
PARTS=out/studio/parts-$FILM-$MODE-$KEY
mkdir -p "$PARTS"
: > "$PARTS/list.txt"
for ((f = 0; f < FRAMES; f += 47)); do
  P=$(printf 'part%04d.mp4' "$f")
  if [ ! -f "$PARTS/$P" ]; then
    studio/build/zstudio "$FILM" "$PARTS/tmp.mp4" --from "$f" --to $((f + 47)) "${SIZE[@]}"
    mv "$PARTS/tmp.mp4" "$PARTS/$P"
  fi
  echo "file '$P'" >> "$PARTS/list.txt"
done

# one steady gain to the reels' -14 LUFS
LOUD=$(ffmpeg -hide_banner -i "reels/audio/$FILM/score.wav" -af loudnorm=print_format=json -f null - 2>&1 | sed -n 's/.*"input_i" : "\(.*\)".*/\1/p')
GAIN=$(awk -v l="$LOUD" 'BEGIN { print -14 - l }')
ffmpeg -y -v error -f concat -i "$PARTS/list.txt" -i "reels/audio/$FILM/score.wav" -map 0:v -map 1:a -c:v copy \
  -af "volume=${GAIN}dB" -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "out/studio/$NAME.mp4"
studio/build/zstudio "$FILM" "out/studio/$NAME-cover.jpg" --at cover "${SIZE[@]}"
echo "wrote out/studio/$NAME.mp4"

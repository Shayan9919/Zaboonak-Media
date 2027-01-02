#!/bin/sh
# Many moments at once: customs/sheet.sh out.jpg 1 2 3 …  (six to a row)
cd "$(dirname "$0")"; o=$1; shift; d=$(mktemp -d); i=100; for t in "$@"; do echo "$i $t"; i=$((i+1)); done | xargs -P 4 -L 1 sh -c 'f=$(awk "BEGIN{print int($1*30)}"); ./work/film work $f $((f+1)) | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -i - -vf scale='${WIDE:-400}':-1 '$d'/$0.png'
ffmpeg -v error -y -pattern_type glob -i "$d/*.png" -vf "tile=${COLS:-6}x$((($#+${COLS:-6}-1)/${COLS:-6}))" -frames:v 1 "$o"; rm -r "$d"

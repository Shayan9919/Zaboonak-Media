#!/bin/sh
# Moments to look at: wildlife/still.sh out.jpg 3.2 12.5 40
cd "$(dirname "$0")"; o=$1; shift; r=$(mktemp); for t in "$@"; do f=$(awk "BEGIN{print int($t*30)}"); ./work/film work $f $((f+1)); done > $r
ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -i $r -vf "scale=${WIDE:-640}:-1,tile=$#x1" -frames:v 1 "$o"; rm $r

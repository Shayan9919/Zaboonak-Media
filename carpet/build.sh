#!/bin/bash
# Needs Embree 4 (apt: libembree-dev) and Open Image Denoise 2 (github.com/RenderKit/oidn/releases) unpacked at $OIDN.
OIDN=${OIDN:-/tmp/oidn}; g++ -O3 -march=native -ffast-math -std=c++17 "$(dirname "$0")/film.cpp" -o "${1:-/tmp/carpet-film}" -I$OIDN/include -L$OIDN/lib -Wl,-rpath,$OIDN/lib -lembree4 -lOpenImageDenoise -lpthread

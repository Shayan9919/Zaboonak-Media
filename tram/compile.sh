#!/bin/sh
cd "$(dirname "$0")" && g++ -O3 -march=native -ffast-math -std=c++17 film.cpp -o work/film $(pkg-config --cflags --libs cairo) -pthread

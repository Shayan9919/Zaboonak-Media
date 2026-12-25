// Flat outlines (speech bubbles, shaped text) and the soft 3D solids made from them.
#pragma once
#include <string>
#include <vector>
#include "vec.h"

using Contour = std::vector<V2>;            // closed polygon
struct Shape { std::vector<Contour> contours; };
struct Box { V2 lo{1e9f, 1e9f}, hi{-1e9f, -1e9f}; };
Box bounds(const Shape&);

struct Mesh {
  struct Tri { uint32_t a, b, c; };
  std::vector<V3> pos, nrm;
  std::vector<Tri> tri;
};

// A cubic Bézier path in the style of SVG's M / C, for hand-drawn outlines.
struct Path {
  Contour pts;
  Path& moveTo(float x, float y) { pts = {{x, y}}; return *this; }
  Path& curveTo(float x1, float y1, float x2, float y2, float x, float y);
  Shape shape() const { return {{pts}}; }
};
Shape ellipse(float cx, float cy, float rx, float ry);

// Shapes a line of text with HarfBuzz (Farsi joining, right to left). The font is chosen from the
// script. One em = 1 unit, baseline y = 0, centred on x = 0. Each space-separated word is its own Shape
// (a no-break space keeps two parts together); positions are those of the full line.
enum class Weight { Medium, SemiBold, Bold };
void setFontRoot(const std::string& repoRoot);
std::vector<Shape> shapeWords(const std::string& utf8, Weight = Weight::Bold);
Shape shapeText(const std::string& utf8, Weight = Weight::Bold);   // whole line, centred on both axes

// Coverage 0..1 of a shape (non-zero fill) on a w×h grid; cell (i, j) covers origin + (i..i+1, j..j+1) * cell.
std::vector<float> rasterize(const Shape&, V2 origin, float cell, int w, int h);

// Slab with fully rounded edges: half thickness `half`, edge rounding reaching `round` inwards. Front and back.
Mesh slab(const Shape&, float half, float round, float cell);
// Balloon-like relief: strokes swell in the middle (height × `puff`). `wall` adds straight sides below it.
Mesh puffy(const Shape&, float puff, float wall, float cell);

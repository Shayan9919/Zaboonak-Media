// The finished 8-bit-style picture: tone mapping, crisp flat lettering and images on top.
#pragma once
#include <string>
#include <vector>
#include "render.h"

struct Sprite { int w = 0, h = 0; std::vector<uint8_t> rgba; };
Sprite loadSprite(const std::string& file);

class Canvas {
 public:
  Canvas(const Image& linear);                 // tone maps to display values
  int w, h;
  float s;                                     // scale against the 1080-wide layout
  // Fills a shape given in ems. x, y: layout pixels of its origin; size: layout pixels per em; y runs down.
  void fill(const Shape&, float x, float y, float size, V3 displayColor, float alpha);
  void draw(const Sprite&, float cx, float top, float width, float alpha);
  std::vector<uint8_t> bytes() const;          // rgb24
 private:
  std::vector<V3> px;
};

inline V3 display(uint32_t h) { return {(h >> 16 & 255) / 255.f, (h >> 8 & 255) / 255.f, (h & 255) / 255.f}; }

// One line of lettering that arrives word by word.
struct Line {
  std::vector<Shape> words;
  float y, size;
  V3 color;
  Line(const std::string& text, float y, float size, uint32_t color, Weight w = Weight::Bold)
      : words(shapeWords(text, w)), y(y), size(size), color(display(color)) {}
  void draw(Canvas&, double t, double in, double out, double step = .09) const;
};

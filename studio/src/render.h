// Path tracer: Embree finds the hits, Open Image Denoise cleans the result.
#pragma once
#include <functional>
#include <memory>
#include <vector>
#include "shape.h"

struct Object {
  int mesh;
  Xf xf;
  V3 color;               // linear albedo
  float rough = .24f;     // gloss of the clear coat
};

struct Camera {
  V3 eye{0, 3.9f, 15}, target{0, 2.7f, 0};
  float height = 7.5f;    // visible height at the target
  float aperture = .05f;  // lens radius: larger blurs what is off the focus distance
  float focus = 0;        // distance; 0 focuses on the target
  float roll = 0;
};

// The studio backdrop: floor sweeping up into a wall. A new colour spreads over it like paint from `from`.
struct Backdrop { V3 color, next; V3 from; float radius = 0; };

struct World { std::vector<Object> objects; Camera cam; Backdrop set; };

struct Image {
  int w = 0, h = 0;
  std::vector<V3> px;
  Image() = default;
  Image(int w, int h) : w(w), h(h), px(size_t(w) * h) {}
};

class Renderer {
 public:
  Renderer();
  ~Renderer();
  int add(const Mesh&);
  // Renders the shutter interval around t: `world(time)` is sampled at several moments, giving true motion blur.
  Image render(const std::function<World(double)>& world, double t, double shutter, int w, int h, int spp);
 private:
  struct Impl;
  std::unique_ptr<Impl> d;
};

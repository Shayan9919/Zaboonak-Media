// What a film gives the renderer: a 3D world and flat lettering for any moment, like renderAt(t) in the HTML reels.
#pragma once
#include <memory>
#include "canvas.h"
#include "render.h"

struct Film {
  double duration = 0, cover = 0;             // seconds; `cover` is the moment used for the cover image
  virtual ~Film() = default;
  virtual World world(double t) const = 0;
  virtual void overlay(Canvas&, double t) const = 0;
};

std::unique_ptr<Film> makeFlip(Renderer&, const std::string& repoRoot);
std::unique_ptr<Film> makeOffer(Renderer&, const std::string& repoRoot);

// Renders a film, or part of one:
//   zstudio flip out.mp4 [--scale 1] [--spp 6] [--from 0] [--to N]      silent video of frames from..to-1
//   zstudio flip out.png --at 5.2 [--scale .5]                          one moment
//   zstudio flip frames                                                 how many frames it has
//   zstudio flip sheet.png --sheet 0.5,1.2,3.4 [--scale .25]            contact sheet
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <map>
#include <sstream>
#include "film.h"

static constexpr int FPS = 30;

int main(int argc, char** argv) try {
  if (argc < 3 || argc % 2 == 0) { std::cerr << "usage: zstudio <film> <out.mp4|out.png> [--at s | --sheet s,s,... | --from f --to f] [--scale k] [--spp n] [--root repo]\n"; return 2; }
  std::map<std::string, std::string> opt{{"--scale", "1"}, {"--spp", "6"}, {"--root", "."}};
  for (int i = 3; i + 1 < argc; i += 2) opt[argv[i]] = argv[i + 1];
  std::string name = argv[1], out = argv[2], root = opt["--root"];
  float scale = std::stof(opt["--scale"]);
  int w = int(1080 * scale) & ~1, h = int(1920 * scale) & ~1, spp = std::stoi(opt["--spp"]);

  setFontRoot(root);
  Renderer renderer;
  if (name != "flip" && name != "offer") throw std::runtime_error("no film called " + name);
  auto film = name == "flip" ? makeFlip(renderer, root) : makeOffer(renderer, root);
  if (out == "frames") { std::cout << std::lround(film->duration * FPS) << "\n"; return 0; }

  auto picture = [&](double t) {
    Image im = renderer.render([&](double s) { return film->world(s); }, t, .55 / FPS, w, h, spp);
    Canvas c(im);
    film->overlay(c, t);
    return c.bytes();
  };
  auto encoder = [&](int w, int h, const std::string& how) {
    std::string cmd = "ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s " + std::to_string(w) + "x" + std::to_string(h) +
                      " -r " + std::to_string(FPS) + " -i - " + how + " \"$ZSTUDIO_OUT\"";
    setenv("ZSTUDIO_OUT", out.c_str(), 1);
    FILE* p = popen(cmd.c_str(), "w");
    if (!p) throw std::runtime_error("cannot start ffmpeg");
    return p;
  };
  auto send = [](FILE* p, const std::vector<uint8_t>& b) { if (fwrite(b.data(), 1, b.size(), p) != b.size()) throw std::runtime_error("ffmpeg stopped"); };
  auto finish = [](FILE* p) { if (pclose(p)) throw std::runtime_error("ffmpeg failed"); };

  if (opt.count("--at") || opt.count("--sheet")) {
    std::vector<double> times;
    std::stringstream list(opt.count("--at") ? (opt["--at"] == "cover" ? std::to_string(film->cover) : opt["--at"]) : opt["--sheet"]);
    for (std::string s; std::getline(list, s, ',');) times.push_back(std::stod(s));
    int cols = std::min<int>(8, times.size()), rows = (int(times.size()) + cols - 1) / cols;
    std::vector<uint8_t> sheet(size_t(w) * cols * h * rows * 3);
    for (size_t i = 0; i < times.size(); i++) {
      auto b = picture(times[i]);
      size_t x = i % cols, y = i / cols;
      for (int r = 0; r < h; r++) memcpy(&sheet[((y * h + r) * w * cols + x * w) * 3], &b[size_t(r) * w * 3], size_t(w) * 3);
    }
    FILE* p = encoder(w * cols, h * rows, "-frames:v 1 -q:v 2");
    send(p, sheet);
    finish(p);
    return 0;
  }

  int total = int(std::lround(film->duration * FPS));
  int from = opt.count("--from") ? std::stoi(opt["--from"]) : 0, to = opt.count("--to") ? std::min(total, std::stoi(opt["--to"])) : total;
  FILE* p = encoder(w, h, "-vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -profile:v high "
                          "-colorspace bt709 -color_primaries bt709 -color_trc bt709");
  for (int f = from; f < to; f++) {
    send(p, picture(double(f) / FPS));
    if ((f - from) % 10 == 0) std::cerr << "frame " << f << "/" << to << "\n";
  }
  finish(p);
} catch (const std::exception& e) { std::cerr << "error: " << e.what() << "\n"; return 1; }

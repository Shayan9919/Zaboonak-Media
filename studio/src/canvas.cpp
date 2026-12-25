#include "canvas.h"

#include <cstdio>
#include <stdexcept>

static std::string quoted(const std::string& s) {
  std::string q = "'";
  for (char c : s) q += c == '\'' ? std::string("'\\''") : std::string(1, c);
  return q + "'";
}

Sprite loadSprite(const std::string& file) {
  FILE* f = fopen(file.c_str(), "rb");
  if (!f) throw std::runtime_error("cannot open " + file);
  uint8_t head[24];
  size_t got = fread(head, 1, 24, f);
  fclose(f);
  if (got != 24) throw std::runtime_error("not a PNG: " + file);
  auto be = [&](int i) { return head[i] << 24 | head[i + 1] << 16 | head[i + 2] << 8 | head[i + 3]; };
  Sprite s{be(16), be(20), {}};
  s.rgba.resize(size_t(s.w) * s.h * 4);
  FILE* p = popen(("ffmpeg -v error -i " + quoted(file) + " -f rawvideo -pix_fmt rgba -").c_str(), "r");
  size_t n = p ? fread(s.rgba.data(), 1, s.rgba.size(), p) : 0;
  if (p) pclose(p);
  if (n != s.rgba.size()) throw std::runtime_error("cannot read " + file);
  return s;
}

static float tone(float x) {
  // straight up to 0.7, then a soft shoulder that reaches white slowly
  if (x > .7f) x = .7f + .3f * (1 - std::exp(-(x - .7f) / .3f));
  x = std::max(0.f, x);
  return x <= .0031308f ? x * 12.92f : 1.055f * std::pow(x, 1 / 2.4f) - .055f;
}

Canvas::Canvas(const Image& im) : w(im.w), h(im.h), s(im.w / 1080.f), px(im.px.size()) {
#pragma omp parallel for
  for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
    V3 c = im.px[size_t(y) * w + x];
    float dx = float(x) / w - .5f, dy = float(y) / h - .5f, v = 1 - .22f * (dx * dx + dy * dy) * 2;
    px[size_t(y) * w + x] = {tone(c.x * v), tone(c.y * v), tone(c.z * v)};
  }
}

void Canvas::fill(const Shape& shape, float x, float y, float size, V3 color, float alpha) {
  if (alpha <= 0 || shape.contours.empty()) return;
  Shape p = shape;
  for (auto& c : p.contours) for (V2& q : c) q = {(x + q.x * size) * s, (y - q.y * size) * s};
  Box b = bounds(p);
  int x0 = std::max(0, int(b.lo.x) - 1), y0 = std::max(0, int(b.lo.y) - 1);
  int x1 = std::min(w, int(b.hi.x) + 2), y1 = std::min(h, int(b.hi.y) + 2);
  if (x1 <= x0 || y1 <= y0) return;
  auto cov = rasterize(p, {float(x0), float(y0)}, 1, x1 - x0, y1 - y0);
  for (int j = y0; j < y1; j++) for (int i = x0; i < x1; i++) {
    float a = std::min(1.f, cov[size_t(j - y0) * (x1 - x0) + i - x0]) * alpha;
    V3& d = px[size_t(j) * w + i];
    d = mix(d, color, a);
  }
}

void Canvas::draw(const Sprite& im, float cx, float top, float width, float alpha) {
  if (alpha <= 0) return;
  float k = im.w / (width * s), left = (cx - width / 2) * s, t = top * s;   // source pixels per picture pixel
  int n = std::max(1, int(std::ceil(k)));
  for (int y = std::max(0, int(t)); y < std::min<float>(h, t + im.h / k + 1); y++)
    for (int x = std::max(0, int(left)); x < std::min<float>(w, left + width * s + 1); x++) {
      V3 c{}; float a = 0;
      for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) {
        int u = int(std::floor((x + (i + .5f) / n - left) * k)), v = int(std::floor((y + (j + .5f) / n - t) * k));
        if (u < 0 || v < 0 || u >= im.w || v >= im.h) continue;
        const uint8_t* q = &im.rgba[(size_t(v) * im.w + u) * 4];
        float qa = q[3] / 255.f;
        c += V3{float(q[0]), float(q[1]), float(q[2])} * (qa / 255);
        a += qa;
      }
      float f = alpha / (n * n);
      V3& d = px[size_t(y) * w + x];
      d = d * (1 - a * f) + c * f;
    }
}

std::vector<uint8_t> Canvas::bytes() const {
  std::vector<uint8_t> out(px.size() * 3);
#pragma omp parallel for
  for (size_t i = 0; i < px.size(); i++) {
    // a still, tiny dither keeps the smooth backdrop free of bands
    uint32_t r = uint32_t(i) * 2654435761u; r ^= r >> 15; r *= 0x2c1b3c6d; r ^= r >> 12;
    float n = ((r & 0xffff) + (r >> 16)) / 65535.f - 1;
    const float c[3] = {px[i].x, px[i].y, px[i].z};
    for (int k = 0; k < 3; k++) out[i * 3 + k] = uint8_t(std::clamp(c[k] * 255 + .5f + n * .6f, 0.f, 255.f));
  }
  return out;
}

void Line::draw(Canvas& c, double t, double in, double out, double step) const {
  float gone = easeIn(float((t - out) / .28));
  if (t < in || gone >= 1) return;
  for (size_t i = 0; i < words.size(); i++) {
    float k = easeOut(float((t - in - i * step) / .42));
    c.fill(words[i], 540, y + (1 - k) * 46 - gone * 30, size, color, k * (1 - gone));
  }
}

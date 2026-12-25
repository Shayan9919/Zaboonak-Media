// Shared pieces of the 3D films: the palette, soft shapes, the flipping bubble and the logo ending.
#pragma once
#include "film.h"

const V3 CREAM = rgb(0xF3E9DA), TEAL = rgb(0x12AFBB), AMBER = rgb(0xFFB000), DEEP = rgb(0x0B4A57), WHITE = rgb(0xF7F5F0),
         NAVY = rgb(0x0F1D33), ORANGE = rgb(0xF08A24), SLATE = rgb(0x5E6B78), STONE = rgb(0xA9A59C), PALE = rgb(0xD9D3C7);

inline Shape transformed(Shape s, V2 offset, float k, bool flipX = false) {
  for (auto& c : s.contours) for (V2& p : c) { p = (p + offset) * k; if (flipX) p.x = -p.x; }
  return s;
}

// The left bubble of the logo, traced from brand/logo.png (its pixels, y down).
inline Path logoBubble() {
  Path p;
  p.moveTo(656, 294).curveTo(598, 267, 527, 253, 458, 253).curveTo(260, 253, 100, 395, 100, 571).curveTo(100, 660, 140, 745, 195, 797)
      .curveTo(207, 808, 213, 815, 212, 832).curveTo(211, 862, 209, 897, 208, 930).curveTo(207, 945, 217, 952, 230, 951)
      .curveTo(243, 950, 250, 945, 262, 935).curveTo(282, 918, 305, 898, 325, 881).curveTo(338, 870, 350, 867, 372, 871)
      .curveTo(412, 878, 450, 881, 490, 881).curveTo(548, 881, 605, 868, 656, 845).curveTo(770, 793, 842, 690, 842, 571)
      .curveTo(842, 452, 770, 349, 656, 294);
  return p;
}
constexpr float LOGO_W = 742, LOGO_CX = 471, LOGO_CY = 571, LOGO_GAP = 369.f / LOGO_W;   // bubble width, centre, distance between the two
inline Shape logoUnits(Shape s, float cx) {                                                        // logo pixels → 1 = bubble width, y up
  for (auto& c : s.contours) for (V2& p : c) p = {(p.x - cx) / LOGO_W, -(p.y - LOGO_CY) / LOGO_W};
  return s;
}

// A rounded bubble with a small tail, for the heap. Centred; the tail hangs below.
inline Shape chatBubble(float w, float h, float tail) {
  float x = w / 2, y = h / 2, r = y * .98f, k = r * .5f, tx = tail * w * .2f;
  Path p;
  p.moveTo(-x + r, y).curveTo(-x + k, y, -x, y - k, -x, 0).curveTo(-x, -y + k, -x + k, -y, -x + r, -y);
  p.curveTo(-x + r, -y, tx - .2f, -y, tx - .13f, -y);
  p.curveTo(tx - .1f, -y - .06f, tx - .14f, -y - .13f, tx - .17f, -y - .17f).curveTo(tx - .06f, -y - .17f, tx + .08f, -y - .1f, tx + .15f, -y);
  p.curveTo(tx + .2f, -y, x - r, -y, x - r, -y);
  p.curveTo(x - k, -y, x, -y + k, x, 0).curveTo(x, y - k, x - k, y, x - r, y);
  p.pts.pop_back();
  p.pts.push_back({x - r, y});
  return p.shape();
}

inline Mesh torus(float R, float r) {
  Mesh m;
  const int A = 160, B = 20;
  for (int i = 0; i < A; i++) for (int j = 0; j < B; j++) {
    float a = i * 2 * PI / A, b = j * 2 * PI / B;
    V3 n{std::cos(a) * std::cos(b), std::sin(a) * std::cos(b), std::sin(b)};
    m.pos.push_back(V3{std::cos(a) * R, std::sin(a) * R, 0} + n * r);
    m.nrm.push_back(n);
    uint32_t p = i * B + j, q = i * B + (j + 1) % B, s = (i + 1) % A * B + j, t = (i + 1) % A * B + (j + 1) % B;
    m.tri.push_back({p, s, t});
    m.tri.push_back({p, t, q});
  }
  return m;
}
inline Mesh ball() {
  Mesh m;
  const int A = 48, B = 24;
  for (int j = 0; j <= B; j++) for (int i = 0; i <= A; i++) {
    float a = i * 2 * PI / A, b = j * PI / B;
    V3 n{std::cos(a) * std::sin(b), std::cos(b), std::sin(a) * std::sin(b)};
    m.pos.push_back(n); m.nrm.push_back(n);
    if (j < B && i < A) { uint32_t p = j * (A + 1) + i; m.tri.push_back({p, p + 1, p + A + 2}); m.tri.push_back({p, p + A + 2, p + A + 1}); }
  }
  return m;
}
inline float noise(int i, int k) { float x = std::sin(i * 127.1f + k * 311.7f) * 43758.5453f; return x - std::floor(x); }

constexpr float LOGO_SIZE = 1.96f, LOGO_Y = 4.2f;      // size and height of the logo at the end

struct Text { int mesh; float w, h; };

inline void put(std::vector<Object>& o, const Text& t, const Xf& at, float em, V3 color, float maxW = 1e9f) {
  float k = std::min(em, maxW / t.w);
  o.push_back({t.mesh, at * scale(k), color, .3f});
}

// The bubble shows face k while turned by angle - k·π, so the picture is never mirrored:
// the faces change places at the moment the bubble is edge-on.
inline float turn(float progress, int& face) {
  face = int(std::floor(progress + .5f));
  return (progress - face) * PI;
}
inline float flips(float t, std::initializer_list<float> at, float d = .62f) {
  float p = 0;
  for (float a : at) p += easeInOut((t - a) / d);
  return p;
}


inline Shape roundRect(float w, float h, float r) {
  Contour c;
  const V2 mid[4] = {{w / 2 - r, h / 2 - r}, {-w / 2 + r, h / 2 - r}, {-w / 2 + r, -h / 2 + r}, {w / 2 - r, -h / 2 + r}};
  for (int q = 0; q < 4; q++) for (int i = 0; i <= 14; i++) {
    float a = (q + i / 14.f) * PI / 2;
    c.push_back(mid[q] + V2{std::cos(a), std::sin(a)} * r);
  }
  return {{c}};
}

// A solid block with rounded edges, centred.
inline Mesh block(V3 size, float r) {
  Mesh m;
  const V3 half = size * .5f, in = half - V3{r, r, r};
  auto grid = [&](float h) {
    std::vector<float> g;
    for (int i = 0; i <= 8; i++) g.push_back(-h + r * (1 - std::cos(i / 8.f * PI / 2)));
    for (int i = 8; i >= 0; i--) g.push_back(h - r * (1 - std::cos(i / 8.f * PI / 2)));
    return g;
  };
  auto face = [&](V3 u, V3 v, V3 n, float hu, float hv, float hn) {
    auto gu = grid(hu), gv = grid(hv);
    uint32_t base = m.pos.size(), w = gu.size();
    for (float b : gv) for (float a : gu) {
      V3 q = u * a + v * b + n * hn;
      V3 c{std::clamp(q.x, -in.x, in.x), std::clamp(q.y, -in.y, in.y), std::clamp(q.z, -in.z, in.z)};
      V3 d = normalize(q - c);
      m.pos.push_back(c + d * r);
      m.nrm.push_back(d);
    }
    for (uint32_t j = 0; j + 1 < gv.size(); j++) for (uint32_t i = 0; i + 1 < w; i++) {
      uint32_t p = base + j * w + i;
      m.tri.push_back({p, p + 1, p + w + 1});
      m.tri.push_back({p, p + w + 1, p + w});
    }
  };
  const V3 X{1, 0, 0}, Y{0, 1, 0}, Z{0, 0, 1};
  for (float s : {1.f, -1.f}) {
    face(X, Y, Z * s, half.x, half.y, half.z);
    face(Y, Z, X * s, half.y, half.z, half.x);
    face(Z, X, Y * s, half.z, half.x, half.y);
  }
  return m;
}

inline Text makeText(Renderer& r, const std::string& s, float puff = .62f, float wall = 0, float cell = .012f) {
  Shape sh = shapeText(s);
  Box b = bounds(sh);
  return {r.add(puffy(sh, puff, wall, cell)), b.hi.x - b.lo.x, b.hi.y - b.lo.y};
}

struct Wash { float at; V3 color, from; };
// Backdrop colours: each new one spreads like paint from where things happen.
inline Backdrop backdrop(V3 first, const std::vector<Wash>& list, float t) {
  Backdrop b;
  b.color = b.next = first;
  for (auto& s : list) if (t > s.at) {
    b.color = b.next;
    b.next = s.color;
    b.from = s.from;
    float k = (t - s.at) / 1.15f;
    b.radius = 60 * k * k * k + 13 * k + .01f;
  }
  return b;
}

// The logo's parts as solids, and the ending every film shares.
class Brand {
 protected:
  int teal, amber, lens, eye, smile, dot, diamond, ring, sphere;
  Text name;

 private:
  Renderer& ren;
  Sprite stores;
  std::vector<Line> closing;

 protected:
  Text text(const std::string& s, float puff = .62f, float wall = 0, float cell = .012f) { return makeText(ren, s, puff, wall, cell); }

  Brand(Renderer& r, const std::string& root) : ren(r), stores(loadSprite(root + "/studio/assets/stores.png")) {
    Shape left = logoUnits(logoBubble().shape(), LOGO_CX);
    teal = r.add(slab(left, .075f, .12f, .0045f));
    amber = r.add(slab(transformed(left, {}, 1, true), .075f, .12f, .0045f));
    Path a;
    a.moveTo(656, 845).curveTo(770, 793, 842, 690, 842, 571).curveTo(842, 452, 770, 349, 656, 294)
        .curveTo(541, 349, 470, 452, 470, 571).curveTo(470, 690, 541, 793, 656, 845);
    lens = r.add(slab(logoUnits(a.shape(), 656), .09f, .1f, .004f));
    eye = r.add(puffy(logoUnits(ellipse(0, LOGO_CY, 26, 37), 0), .5f, 0, .0014f));
    Contour sm;                                        // smile: a thick arc with round ends
    auto arc = [](float k) { return V2{-32 + 64 * k, LOGO_CY + 15 * 4 * k * (1 - k) * .95f}; };
    auto side = [&](float k, float off) { V2 d = arc(k + .01f) - arc(k - .01f); float l = std::hypot(d.x, d.y); return arc(k) + V2{-d.y, d.x} * (off / l); };
    for (int j = 0; j <= 20; j++) sm.push_back(side(j / 20.f, 7.5f));
    for (int j = 1; j < 10; j++) { float b = PI / 2 - j * PI / 10 + .75f; sm.push_back(arc(1) + V2{std::cos(b - 1.5f), std::sin(b - 1.5f)} * 7.5f); }
    for (int j = 20; j >= 0; j--) sm.push_back(side(j / 20.f, -7.5f));
    for (int j = 1; j < 10; j++) { float b = -PI / 2 - j * PI / 10 + .75f; sm.push_back(arc(0) + V2{std::cos(b), std::sin(b)} * 7.5f); }
    smile = r.add(puffy(logoUnits({{sm}}, 0), .6f, 0, .001f));
    dot = r.add(puffy(logoUnits(ellipse(0, LOGO_CY, 23, 23), 0), .45f, 0, .0012f));
    Contour di;                                        // the right bubble's dots are soft diamonds
    for (int j = 0; j < 72; j++) {
      float b = j * 2 * PI / 72, x = std::cos(b), y = std::sin(b), l = std::pow(std::pow(std::abs(x), 1.3f) + std::pow(std::abs(y), 1.3f), -1 / 1.3f);
      di.push_back({x * l * 26, LOGO_CY + y * l * 26});
    }
    diamond = r.add(puffy(logoUnits({{di}}, 0), .45f, 0, .0012f));
    ring = r.add(torus(1, .012f));
    sphere = r.add(ball());
    name = text("زبونک", .8f, .04f, .008f);
    closing.push_back(Line("ترجمه همزمان، مکالمه آسان", 1300, 62, 0x0F1D33, Weight::SemiBold));
    closing.push_back(Line("دانلود رایگان", 1392, 44, 0x0A7C87, Weight::SemiBold));
  }

  static float logoSquash(float hit) { return hit > 0 ? 1 + .16f * std::exp(-hit * 7) * std::sin(hit * 24) : 1; }

  // Where the two bubbles meet at LOGO: the smiling face, the name and flying drops.
  void logoFace(std::vector<Object>& o, float t, float LOGO) const {
    float hit = t - LOGO, squash = logoSquash(hit);
    float k = spring(hit, .55f), s = LOGO_SIZE;
    Xf x = move({0, LOGO_Y, .05f}) * scale(s * mix(.55f, 1, k) * squash, s * mix(.55f, 1, k) / squash, s);
    o.push_back({lens, x, rgb(0xFBFAF7), .22f});
    float blink = 1;
    for (float b : {LOGO + 1.5f, LOGO + 3.3f}) blink -= .92f * std::max(0.f, 1 - std::abs(t - b) / .09f);
    float f = spring(hit - .12f, .5f);
    if (f > .01f) {
      for (float e : {-84.f, 84.f}) o.push_back({eye, x * move({e / LOGO_W, 26 / LOGO_W, .088f}) * scale(f, f * blink, f), NAVY, .18f});
      o.push_back({smile, x * move({0, -42 / LOGO_W, .088f}) * scale(f), NAVY, .18f});
    }
    // the name stands up under it
    float n = spring(hit - .45f, .8f);
    if (n > .01f) o.push_back({name.mesh, move({0, 2.32f - (1 - n) * .5f, .1f}) * rotX(-(1 - n) * 1.45f) * scale(2.35f / name.w * clamp01(n * 3)), NAVY, .2f});
    // and small glossy drops of both colours fly off
    for (int i = 0; i < 34; i++) {
      float a = noise(i, 1) * 2 * PI, v = 3.5f + 5 * noise(i, 2), h = hit;
      V3 p{std::cos(a) * v * h, LOGO_Y + (std::sin(a) * v + 1.6f) * h - 5.5f * h * h, -.4f + (noise(i, 3) * 5 - 1.5f) * h};
      float rad = (.045f + .085f * noise(i, 4)) * smooth(0, .12f, h);
      if (p.y < rad || rad < .002f) continue;
      const V3 cs[] = {TEAL, AMBER, WHITE, ORANGE};
      o.push_back({sphere, move(p) * scale(rad), cs[i % 4], .16f});
    }
  }

  // A ring of sound; `age` in seconds since something was said.
  void soundRing(std::vector<Object>& o, float age, V3 p, float size, V3 color) const {
    float k = age / .95f;
    if (k <= 0 || k >= 1) return;
    float R = size * mix(.45f, 1.12f, easeOut(k)), thin = (1 - k) * 3.2f;
    o.push_back({ring, move(p) * scale(R, R * .9f, R * thin * .6f), color, .25f});
  }

  void endCard(Canvas& c, double t, float LOGO) const {
    closing[0].draw(c, t, LOGO + 1.15f, 99);
    closing[1].draw(c, t, LOGO + 1.6f, 99);
    float k = easeOut(float((t - LOGO - 1.75) / .5));
    c.draw(stores, 540, 1450 + (1 - k) * 40, 640, k);
  }
};

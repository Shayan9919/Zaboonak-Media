#include "shape.h"

#include <hb-ft.h>
#include <hb.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include FT_OUTLINE_H

#include <array>
#include <map>
#include <stdexcept>

Box bounds(const Shape& s) {
  Box b;
  for (auto& c : s.contours) for (V2 p : c) {
    b.lo = {std::min(b.lo.x, p.x), std::min(b.lo.y, p.y)};
    b.hi = {std::max(b.hi.x, p.x), std::max(b.hi.y, p.y)};
  }
  return b;
}

static V2 cubic(V2 a, V2 b, V2 c, V2 d, float t) {
  float s = 1 - t;
  return a * (s * s * s) + b * (3 * s * s * t) + c * (3 * s * t * t) + d * (t * t * t);
}

Path& Path::curveTo(float x1, float y1, float x2, float y2, float x, float y) {
  V2 a = pts.back();
  for (int i = 1; i <= 24; i++) pts.push_back(cubic(a, {x1, y1}, {x2, y2}, {x, y}, i / 24.f));
  return *this;
}

Shape ellipse(float cx, float cy, float rx, float ry) {
  Contour c;
  for (int i = 0; i < 72; i++) c.push_back({cx + rx * std::cos(i * 2 * PI / 72), cy + ry * std::sin(i * 2 * PI / 72)});
  return {{c}};
}

// ---------- text ----------
static std::string fontRoot = ".";
void setFontRoot(const std::string& r) { fontRoot = r; }

struct Font { FT_Face face; hb_font_t* hb; };

static Font& font(const std::string& file) {
  static FT_Library lib = [] { FT_Library l; if (FT_Init_FreeType(&l)) throw std::runtime_error("FreeType failed to start"); return l; }();
  static std::map<std::string, Font> cache;
  auto it = cache.find(file);
  if (it != cache.end()) return it->second;
  Font f;
  if (FT_New_Face(lib, (fontRoot + "/" + file).c_str(), 0, &f.face)) throw std::runtime_error("cannot open font " + fontRoot + "/" + file);
  FT_Set_Char_Size(f.face, 0, 1000 * 64, 72, 72);
  f.hb = hb_ft_font_create_referenced(f.face);
  hb_ft_font_set_load_flags(f.hb, FT_LOAD_NO_HINTING);
  return cache[file] = f;
}

static std::vector<uint32_t> codepoints(const std::string& s) {
  std::vector<uint32_t> out;
  for (size_t i = 0; i < s.size();) {
    unsigned char c = s[i];
    int n = c < 0x80 ? 1 : c < 0xE0 ? 2 : c < 0xF0 ? 3 : 4;
    uint32_t v = n == 1 ? c : c & (0xFF >> (n + 1));
    for (int k = 1; k < n && i + k < s.size(); k++) v = v << 6 | (s[i + k] & 0x3F);
    out.push_back(v);
    i += n;
  }
  return out;
}

struct OutlineSink { Shape* out; V2 at; V2 last; };
static V2 ftPoint(const FT_Vector* v) { return {v->x / 64000.f, v->y / 64000.f}; }

static void appendGlyph(FT_Face face, uint32_t glyph, V2 at, Shape& out) {
  if (FT_Load_Glyph(face, glyph, FT_LOAD_NO_HINTING | FT_LOAD_NO_BITMAP)) throw std::runtime_error("cannot load glyph");
  OutlineSink sink{&out, at, {}};
  FT_Outline_Funcs fn{};
  fn.move_to = [](const FT_Vector* p, void* u) { auto s = (OutlineSink*)u; s->last = ftPoint(p); s->out->contours.push_back({s->at + s->last}); return 0; };
  fn.line_to = [](const FT_Vector* p, void* u) { auto s = (OutlineSink*)u; s->last = ftPoint(p); s->out->contours.back().push_back(s->at + s->last); return 0; };
  fn.conic_to = [](const FT_Vector* c, const FT_Vector* p, void* u) {
    auto s = (OutlineSink*)u; V2 a = s->last, q = ftPoint(c), b = ftPoint(p);
    for (int i = 1; i <= 10; i++) { float t = i / 10.f, r = 1 - t; s->out->contours.back().push_back(s->at + a * (r * r) + q * (2 * r * t) + b * (t * t)); }
    s->last = b; return 0; };
  fn.cubic_to = [](const FT_Vector* c1, const FT_Vector* c2, const FT_Vector* p, void* u) {
    auto s = (OutlineSink*)u; V2 a = s->last, b = ftPoint(p);
    for (int i = 1; i <= 12; i++) s->out->contours.back().push_back(s->at + cubic(a, ftPoint(c1), ftPoint(c2), b, i / 12.f));
    s->last = b; return 0; };
  FT_Outline_Decompose(&face->glyph->outline, &fn, &sink);
}

std::vector<Shape> shapeWords(const std::string& text, Weight weight) {
  auto cps = codepoints(text);
  bool arabic = false, noto = false;
  for (uint32_t c : cps) {
    arabic |= c >= 0x600 && c < 0x780;
    noto |= (c >= 0x400 && c < 0x530) || (c >= 0x3040 && c < 0xA000) || (c >= 0xAC00 && c < 0xD7B0);
  }
  // Farsi runs right to left but its numbers left to right: turn each number round before shaping, so ۱۰ reads as ten.
  auto digit = [](uint32_t c) { return (c >= 0x6F0 && c <= 0x6F9) || (c >= '0' && c <= '9'); };
  if (arabic) for (size_t i = 0; i < cps.size(); i++) {
    size_t j = i;
    while (j < cps.size() && digit(cps[j])) j++;
    std::reverse(cps.begin() + i, cps.begin() + j);
    if (j > i) i = j - 1;
  }
  static const char* names[] = {"Medium", "SemiBold", "Bold"};
  std::string file = noto ? "studio/assets/NotoSansCJK-subset.otf"
                         : std::string("reels/") + (arabic ? "Vazirmatn-" : "Manrope-") + names[int(weight)] + ".ttf";
  Font& f = font(file);

  std::vector<int> wordOf(cps.size());
  int words = 0;
  for (size_t i = 0; i < cps.size(); i++) { wordOf[i] = words; if (cps[i] == ' ') words++; }
  std::vector<Shape> out(words + 1);

  hb_buffer_t* buf = hb_buffer_create();
  hb_buffer_add_utf32(buf, cps.data(), int(cps.size()), 0, int(cps.size()));
  hb_buffer_guess_segment_properties(buf);
  if (arabic) hb_buffer_set_direction(buf, HB_DIRECTION_RTL);
  hb_shape(f.hb, buf, nullptr, 0);
  unsigned n;
  auto* info = hb_buffer_get_glyph_infos(buf, &n);
  auto* pos = hb_buffer_get_glyph_positions(buf, &n);
  float width = 0;
  for (unsigned i = 0; i < n; i++) width += pos[i].x_advance / 64000.f;
  V2 pen{-width / 2, 0};
  for (unsigned i = 0; i < n; i++) {
    if (info[i].codepoint == 0) { hb_buffer_destroy(buf); throw std::runtime_error("font " + file + " lacks a character of: " + text); }
    appendGlyph(f.face, info[i].codepoint, pen + V2{pos[i].x_offset / 64000.f, pos[i].y_offset / 64000.f}, out[wordOf[info[i].cluster]]);
    pen.x += pos[i].x_advance / 64000.f;
  }
  hb_buffer_destroy(buf);
  return out;
}

Shape shapeText(const std::string& text, Weight weight) {
  Shape all;
  for (auto& w : shapeWords(text, weight)) for (auto& c : w.contours) all.contours.push_back(std::move(c));
  Box b = bounds(all);
  V2 mid = (b.lo + b.hi) * .5f;
  for (auto& c : all.contours) for (V2& p : c) p = p - mid;
  return all;
}

// ---------- coverage ----------
std::vector<float> rasterize(const Shape& s, V2 o, float cell, int w, int h) {
  constexpr int SUB = 8;                       // sub-scanlines; horizontal coverage is exact
  std::vector<float> cov(size_t(w) * h);
#pragma omp parallel for schedule(dynamic, 8)
  for (int j = 0; j < h; j++) {
    std::vector<std::pair<float, int>> hits;
    for (int k = 0; k < SUB; k++) {
      float y = o.y + (j + (k + .5f) / SUB) * cell;
      hits.clear();
      for (auto& c : s.contours) for (size_t i = 0; i < c.size(); i++) {
        V2 a = c[i], b = c[i + 1 == c.size() ? 0 : i + 1];
        if ((a.y <= y) == (b.y <= y)) continue;
        hits.push_back({(a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y) - o.x) / cell, a.y <= y ? 1 : -1});
      }
      std::sort(hits.begin(), hits.end());
      int wind = 0;
      for (size_t i = 0; i + 1 < hits.size(); i++) {
        wind += hits[i].second;
        if (!wind) continue;
        float x0 = std::max(0.f, hits[i].first), x1 = std::min(float(w), hits[i + 1].first);
        for (int x = int(x0); x < w && x < x1; x++)
          cov[size_t(j) * w + x] += (std::min(x1, x + 1.f) - std::max(x0, float(x))) / SUB;
      }
    }
  }
  return cov;
}

// ---------- solids ----------
namespace {
// Values at grid nodes. `in` > 0 inside the outline (its zero line is the outline);
// the surface height is k * sqrt(u), with u = 0 on the outline, which gives a round, vertical edge.
struct Field { int w, h; V2 o; float cell; std::vector<float> in, u; };

Mesh solid(const Field& f, float k, float wall, bool back) {
  Mesh m;
  auto id = [&](int i, int j) { return size_t(j) * f.w + i; };
  auto grad = [&](int i, int j) {
    auto at = [&](int a, int b) { return f.u[id(std::clamp(a, 0, f.w - 1), std::clamp(b, 0, f.h - 1))]; };
    return V2{(at(i + 1, j) - at(i - 1, j)) / (2 * f.cell), (at(i, j + 1) - at(i, j - 1)) / (2 * f.cell)};
  };
  std::vector<int> node(f.in.size(), -1), ex(f.in.size(), -1), ey(f.in.size(), -1);
  std::vector<bool> rim;
  auto addV = [&](V3 p, V3 n, bool r) { m.pos.push_back(p); m.nrm.push_back(normalize(n)); rim.push_back(r); return int(m.pos.size()) - 1; };
  auto nodeV = [&](int i, int j) {
    int& v = node[id(i, j)];
    if (v < 0) {
      float s = std::sqrt(std::max(0.f, f.u[id(i, j)]));
      V2 g = grad(i, j);
      v = addV({f.o.x + i * f.cell, f.o.y + j * f.cell, wall + k * s}, {-k * g.x, -k * g.y, 2 * s + 1e-6f}, false);
    }
    return v;
  };
  auto edgeV = [&](int i, int j, bool vertical) {
    int& v = (vertical ? ey : ex)[id(i, j)];
    if (v < 0) {
      int i2 = i + !vertical, j2 = j + vertical;
      float a = f.in[id(i, j)], b = f.in[id(i2, j2)], t = a / (a - b);
      auto gin = [&](int p, int q) {
        auto at = [&](int c, int d) { return f.in[id(std::clamp(c, 0, f.w - 1), std::clamp(d, 0, f.h - 1))]; };
        return V2{at(p + 1, q) - at(p - 1, q), at(p, q + 1) - at(p, q - 1)};
      };
      V2 g = gin(i, j) * (1 - t) + gin(i2, j2) * t;
      v = addV({f.o.x + (i + (vertical ? 0 : t)) * f.cell, f.o.y + (j + (vertical ? t : 0)) * f.cell, wall}, {-g.x, -g.y, 0}, true);
    }
    return v;
  };
  for (int j = 0; j + 1 < f.h; j++) for (int i = 0; i + 1 < f.w; i++) {
    const int ci[4] = {i, i + 1, i + 1, i}, cj[4] = {j, j, j + 1, j + 1};
    int poly[8], n = 0;
    for (int c = 0; c < 4; c++) {
      int d = (c + 1) & 3;
      bool a = f.in[id(ci[c], cj[c])] > 0, b = f.in[id(ci[d], cj[d])] > 0;
      if (a) poly[n++] = nodeV(ci[c], cj[c]);
      if (a != b) poly[n++] = edgeV(std::min(ci[c], ci[d]), std::min(cj[c], cj[d]), ci[c] == ci[d]);
    }
    for (int c = 2; c < n; c++) m.tri.push_back({uint32_t(poly[0]), uint32_t(poly[c - 1]), uint32_t(poly[c])});
    if (wall > 0) for (int c = 0; c < n; c++) {        // straight sides under the outline
      int a = poly[c], b = poly[(c + 1) % n];
      if (n < 3 || !rim[a] || !rim[b]) continue;
      auto low = [&](int v) { V3 p = m.pos[v]; p.z = 0; return addV(p, m.nrm[v], false); };
      uint32_t la = low(a), lb = low(b);
      m.tri.push_back({uint32_t(a), la, lb});
      m.tri.push_back({uint32_t(a), lb, uint32_t(b)});
    }
  }
  if (back) {
    uint32_t n = m.pos.size(); size_t nt = m.tri.size();
    for (uint32_t i = 0; i < n; i++) { V3 p = m.pos[i], q = m.nrm[i]; m.pos.push_back({p.x, p.y, -p.z}); m.nrm.push_back({q.x, q.y, -q.z}); }
    for (size_t i = 0; i < nt; i++) { auto t = m.tri[i]; m.tri.push_back({t.a + n, t.c + n, t.b + n}); }
  }
  return m;
}

Field grid(const Shape& s, float cell) {
  Box b = bounds(s);
  Field f;
  f.cell = cell;
  f.o = b.lo - V2{4 * cell, 4 * cell};
  f.w = int((b.hi.x - b.lo.x) / cell) + 9;
  f.h = int((b.hi.y - b.lo.y) / cell) + 9;
  return f;
}
}  // namespace

Mesh slab(const Shape& s, float half, float round, float cell) {
  Field f = grid(s, cell);
  auto cov = rasterize(s, f.o - V2{cell / 2, cell / 2}, cell, f.w, f.h);
  f.in.resize(cov.size());
  f.u.resize(cov.size());
#pragma omp parallel for schedule(dynamic, 8)
  for (int j = 0; j < f.h; j++) for (int i = 0; i < f.w; i++) {
    V2 p = f.o + V2{i * cell, j * cell};
    float d2 = 1e9f;
    for (auto& c : s.contours) for (size_t k = 0; k < c.size(); k++) {
      V2 a = c[k], e = c[k + 1 == c.size() ? 0 : k + 1] - a, q = p - a;
      float l = e.x * e.x + e.y * e.y, t = l > 0 ? clamp01((q.x * e.x + q.y * e.y) / l) : 0;
      V2 r = q - e * t;
      d2 = std::min(d2, r.x * r.x + r.y * r.y);
    }
    size_t n = size_t(j) * f.w + i;
    float d = std::sqrt(d2);
    f.in[n] = cov[n] > .5f ? d + 1e-6f : -d - 1e-6f;
    f.u[n] = cov[n] > .5f ? 1 - std::pow(1 - std::min(d / round, 1.f), 2.6f) : 0;
  }
  return solid(f, half, 0, true);
}

Mesh puffy(const Shape& s, float puff, float wall, float cell) {
  Field f = grid(s, cell);
  auto cov = rasterize(s, f.o - V2{cell / 2, cell / 2}, cell, f.w, f.h);
  f.in.assign(cov.size(), -.5f);
  for (int j = 1; j + 1 < f.h; j++) for (int i = 1; i + 1 < f.w; i++) {     // light blur: smooth outline
    float a = 0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) a += cov[size_t(j + y) * f.w + i + x] * (2 - std::abs(x)) * (2 - std::abs(y));
    f.in[size_t(j) * f.w + i] = a / 16 - .4999f;
  }
  // Swell like a balloon: solve laplacian(u) = -2 with u = 0 on the outline (over-relaxation).
  f.u.assign(cov.size(), 0);
  for (int it = 0; it < 260; it++) for (int color = 0; color < 2; color++)
#pragma omp parallel for
    for (int j = 1; j < f.h - 1; j++) for (int i = 1 + ((j + color) & 1); i < f.w - 1; i += 2) {
      size_t n = size_t(j) * f.w + i;
      if (f.in[n] <= 0) continue;
      float g = (f.u[n - 1] + f.u[n + 1] + f.u[n - f.w] + f.u[n + f.w] + 2 * cell * cell) / 4;
      f.u[n] += 1.85f * (g - f.u[n]);
    }
  return solid(f, puff, wall, false);
}

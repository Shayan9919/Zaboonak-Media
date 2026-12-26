// A small cut-paper renderer. Shapes are drawn with cairo, then every sheet is lit as real paper:
// fibres, a cut edge that catches the lamp, folds, and a soft shadow that grows with its height above the sheet below.
#pragma once
#include <cairo/cairo.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <string>
#include <vector>
using std::max; using std::min; using std::string; using std::vector;
constexpr int W = 1080, H = 1920;
constexpr float PI = 3.14159265f;

struct V2 { float x, y; };
inline V2 operator+(V2 a, V2 b) { return {a.x + b.x, a.y + b.y}; }
inline V2 operator-(V2 a, V2 b) { return {a.x - b.x, a.y - b.y}; }
inline V2 operator*(V2 a, float k) { return {a.x * k, a.y * k}; }
inline float len(V2 a) { return std::sqrt(a.x * a.x + a.y * a.y); }
inline float clampf(float x, float a = 0, float b = 1) { return x < a ? a : x > b ? b : x; }
inline float lerp(float a, float b, float k) { return a + (b - a) * k; }
inline V2 lerp(V2 a, V2 b, float k) { return a + (b - a) * k; }
inline float smooth(float k) { k = clampf(k); return k * k * (3 - 2 * k); }
inline float ease(float k) { k = clampf(k); return k < .5f ? 4 * k * k * k : 1 - std::pow(-2 * k + 2, 3.f) / 2; }
inline float outc(float k) { k = clampf(k); return 1 - std::pow(1 - k, 3.f); }
inline float back(float k) { k = clampf(k); float c = 1.4f; return 1 + (c + 1) * std::pow(k - 1, 3.f) + c * (k - 1) * (k - 1); }
inline float hash(int n) { uint32_t x = n * 374761393u + 668265263u; x = (x ^ (x >> 13)) * 1274126177u; x ^= x >> 16; return (x & 0xffffff) / 16777216.f; }

struct M { float a = 1, b = 0, c = 0, d = 1, e = 0, f = 0;
  V2 operator()(V2 p) const { return {a * p.x + c * p.y + e, b * p.x + d * p.y + f}; }
  float scale() const { return std::sqrt(std::fabs(a * d - b * c)); } };
inline M operator*(const M& p, const M& q) { return {p.a * q.a + p.c * q.b, p.b * q.a + p.d * q.b, p.a * q.c + p.c * q.d, p.b * q.c + p.d * q.d,
  p.a * q.e + p.c * q.f + p.e, p.b * q.e + p.d * q.f + p.f}; }
inline M at(float x, float y, float s = 1, float deg = 0, float sx = 1, float sy = 1) { float r = deg * PI / 180, co = std::cos(r), si = std::sin(r);
  return {co * s * sx, si * s * sx, -si * s * sy, co * s * sy, x, y}; }

struct C { float r, g, b; };
inline C hex(uint32_t h) { return {((h >> 16) & 255) / 255.f, ((h >> 8) & 255) / 255.f, (h & 255) / 255.f}; }
inline C mix(C a, C b, float k) { return {lerp(a.r, b.r, k), lerp(a.g, b.g, k), lerp(a.b, b.b, k)}; }
inline C dark(C c, float k) { return mix(c, {.08f, .06f, .12f}, k); }
inline C light(C c, float k) { return mix(c, {1, .98f, .93f}, k); }

// ---- paths
struct Path { struct Cmd { char k; float v[6]; }; vector<Cmd> c;
  Path& m(float x, float y) { c.push_back({'M', {x, y}}); return *this; }
  Path& l(float x, float y) { c.push_back({'L', {x, y}}); return *this; }
  Path& b(float a, float bb, float cc, float d, float e, float f) { c.push_back({'C', {a, bb, cc, d, e, f}}); return *this; }
  Path& z() { c.push_back({'Z', {}}); return *this; }
  Path& add(const Path& p) { c.insert(c.end(), p.c.begin(), p.c.end()); return *this; } };
inline Path P(const char* s) { Path p; char k = 'M'; float v[6];
  while (*s) { while (*s == ' ' || *s == ',') s++; if (!*s) break;
    if (std::isalpha((unsigned char)*s)) { k = *s++; if (k == 'Z') { p.z(); continue; } }
    int n = k == 'C' ? 6 : k == 'Q' ? 4 : 2; for (int i = 0; i < n; i++) { while (*s == ' ' || *s == ',') s++; char* e; v[i] = std::strtof(s, &e); s = e; }
    if (k == 'Q') { auto& q = p.c.back(); int o = q.k == 'C' ? 4 : 0; float x = q.v[o], y = q.v[o + 1];
      p.b(x + (v[0] - x) * 2 / 3, y + (v[1] - y) * 2 / 3, v[2] + (v[0] - v[2]) * 2 / 3, v[3] + (v[1] - v[3]) * 2 / 3, v[2], v[3]); }
    else { Path::Cmd q{k, {}}; std::copy(v, v + n, q.v); p.c.push_back(q); if (k == 'M') k = 'L'; } }
  return p; }
inline Path ell(float x, float y, float rx, float ry) { float k = .5523f; return Path().m(x + rx, y).b(x + rx, y + ry * k, x + rx * k, y + ry, x, y + ry)
  .b(x - rx * k, y + ry, x - rx, y + ry * k, x - rx, y).b(x - rx, y - ry * k, x - rx * k, y - ry, x, y - ry).b(x + rx * k, y - ry, x + rx, y - ry * k, x + rx, y).z(); }
inline Path box(float x, float y, float w, float h, float r = 0) { if (r <= 0) return Path().m(x, y).l(x + w, y).l(x + w, y + h).l(x, y + h).z();
  float k = r * .45f; return Path().m(x + r, y).l(x + w - r, y).b(x + w - k, y, x + w, y + k, x + w, y + r).l(x + w, y + h - r).b(x + w, y + h - k, x + w - k, y + h, x + w - r, y + h)
  .l(x + r, y + h).b(x + k, y + h, x, y + h - k, x, y + h - r).l(x, y + r).b(x, y + k, x + k, y, x + r, y).z(); }
inline Path poly(std::initializer_list<V2> p) { Path q; bool f = true; for (auto v : p) { f ? q.m(v.x, v.y) : q.l(v.x, v.y); f = false; } return q.z(); }
inline Path line(std::initializer_list<V2> p) { Path q; bool f = true; for (auto v : p) { f ? q.m(v.x, v.y) : q.l(v.x, v.y); f = false; } return q; }
// a tapering strip along a bend (arms, scarves, stems)
inline Path limb(V2 a, V2 m, V2 b, float w0, float w1) { const int N = 14; vector<V2> L, R;
  for (int i = 0; i <= N; i++) { float t = i / (float)N, u = 1 - t; V2 p = a * (u * u) + m * (2 * u * t) + b * (t * t), d = (m - a) * (2 * u) + (b - m) * (2 * t);
    float n = max(len(d), 1e-3f), w = lerp(w0, w1, t) / 2; V2 q{-d.y / n * w, d.x / n * w}; L.push_back(p + q); R.push_back(p - q); }
  Path r; r.m(L[0].x, L[0].y); for (auto p : L) r.l(p.x, p.y); for (int i = N; i >= 0; i--) r.l(R[i].x, R[i].y); return r.z().add(ell(a.x, a.y, w0 / 2, -w0 / 2)); }

// ---- the picture
struct Rect { int x0, y0, x1, y1; };
struct Frame { vector<float> px; Rect clip{0, 0, W, H}; // linear light
  // lamp: position and reach in screen pixels, plus the light that is everywhere
  V2 lamp{300, 200}; float reach = 1400; C key{1.1f, 1.02f, .9f}, amb{.34f, .36f, .42f};
  Frame() : px(W * H * 3) {} };

struct Tex { static constexpr int N = 1024; vector<float> nx, ny, al;
  Tex() : nx(N * N), ny(N * N), al(N * N) { vector<float> h(N * N, 0.f); uint32_t s = 12345; auto rnd = [&] { s = s * 1664525u + 1013904223u; return (s >> 8) / 16777216.f; };
    auto noise = [&](int cells, float amp) { vector<float> g(cells * cells); for (auto& v : g) v = rnd() * 2 - 1;
      for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { float fx = x * cells / (float)N, fy = y * cells / (float)N; int ix = fx, iy = fy; float u = smooth(fx - ix), v = smooth(fy - iy);
        auto G = [&](int a, int b) { return g[(b % cells) * cells + a % cells]; };
        h[y * N + x] += amp * lerp(lerp(G(ix, iy), G(ix + 1, iy), u), lerp(G(ix, iy + 1), G(ix + 1, iy + 1), u), v); } };
    noise(32, .9f); noise(128, .9f); noise(341, .75f); noise(512, .45f);
    vector<float> m(N * N, 0.f); // fibres
    for (int i = 0; i < 9000; i++) { float x = rnd() * N, y = rnd() * N, a = rnd() * 6.283f, k = (rnd() - .5f) * .12f, amp = (rnd() - .35f) * .9f; int n = 14 + rnd() * 40;
      for (int j = 0; j < n; j++) { int X = ((int)x % N + N) % N, Y = ((int)y % N + N) % N; h[Y * N + X] += amp; m[Y * N + X] += amp * .5f; x += std::cos(a); y += std::sin(a); a += k; } }
    for (int y = 0; y < N; y++) for (int x = 0; x < N; x++) { auto A = [&](int a, int b) { return h[((b + N) % N) * N + (a + N) % N]; };
      nx[y * N + x] = (A(x + 1, y) - A(x - 1, y)) * .5f; ny[y * N + x] = (A(x, y + 1) - A(x, y - 1)) * .5f; al[y * N + x] = m[y * N + x] * .05f + A(x, y) * .012f; } } };
extern Tex TEX;
struct Lut { float v[256]; Lut() { for (int i = 0; i < 256; i++) { float c = i / 255.f; v[i] = c <= .04045f ? c / 12.92f : std::pow((c + .055f) / 1.055f, 2.4f); } } };
extern Lut LIN;

inline void boxblur(vector<float>& a, int w, int h, float sigma) { if (sigma < .4f) return; int r = max(1, (int)std::lround((std::sqrt(4 * sigma * sigma + 1) - 1) / 2)); vector<float> t(max(w, h));
  float k = 1.f / (2 * r + 1);
  for (int pass = 0; pass < 3; pass++) {
    for (int y = 0; y < h; y++) { float* p = &a[y * w]; float s = 0; for (int i = 0; i <= min(r, w - 1); i++) s += p[i];
      for (int x = 0; x < w; x++) { t[x] = s * k; if (x + r + 1 < w) s += p[x + r + 1]; if (x - r >= 0) s -= p[x - r]; } std::copy(t.begin(), t.begin() + w, p); }
    vector<float> s(w, 0.f), o(w * h); for (int i = 0; i <= min(r, h - 1); i++) for (int x = 0; x < w; x++) s[x] += a[i * w + x];
    for (int y = 0; y < h; y++) { for (int x = 0; x < w; x++) o[y * w + x] = s[x] * k;
      if (y + r + 1 < h) for (int x = 0; x < w; x++) s[x] += a[(y + r + 1) * w + x];
      if (y - r >= 0) for (int x = 0; x < w; x++) s[x] -= a[(y - r) * w + x]; }
    a.swap(o); } }

struct Sheet { struct Op { Path p; C c; float a, w; bool ink; cairo_surface_t* img; float g; C c2; float gy0, gy1; }; vector<Op> ops; M m; float tex = 1; V2 bend{0, 0}; float glow = 0; bool shadow = true; float alpha = 1; bool evenodd = false;
  Sheet(M m) : m(m) {}
  Sheet& fill(Path p, C c, float a = 1) { ops.push_back({std::move(p), c, a, 0, false, nullptr, 0, {}, 0, 0}); return *this; }
  Sheet& stroke(Path p, C c, float w, float a = 1) { ops.push_back({std::move(p), c, a, w, false, nullptr, 0, {}, 0, 0}); return *this; }
  Sheet& grad(Path p, C top, C bot, float y0, float y1) { ops.push_back({std::move(p), top, 1, 0, false, nullptr, 1, bot, y0, y1}); return *this; }
  Sheet& ink(Path p, C c, float a = 1) { ops.push_back({std::move(p), c, a, 0, true, nullptr, 0, {}, 0, 0}); return *this; }     // printed on the sheet
  Sheet& pen(Path p, C c, float w, float a = 1) { ops.push_back({std::move(p), c, a, w, true, nullptr, 0, {}, 0, 0}); return *this; }
  Sheet& fold(Path p, float k) { return ink(std::move(p), k < 0 ? C{.10f, .05f, .16f} : C{1, .98f, .92f}, std::fabs(k)); }  // a folded face, darker or lighter
  Sheet& image(cairo_surface_t* s, float x, float y) { Op o{box(x, y, cairo_image_surface_get_width(s), cairo_image_surface_get_height(s)), {}, 1, 0, false, s, 0, {}, x, y}; ops.push_back(o); return *this; } };

inline void trace(cairo_t* cr, const Path& p) { cairo_new_path(cr); for (auto& c : p.c) { auto v = c.v; if (c.k == 'M') cairo_move_to(cr, v[0], v[1]); else if (c.k == 'L') cairo_line_to(cr, v[0], v[1]);
  else if (c.k == 'C') cairo_curve_to(cr, v[0], v[1], v[2], v[3], v[4], v[5]); else cairo_close_path(cr); } }

// lay a sheet on the picture, `h` units (in its own space) above what is there
inline void lay(Frame& F, const Sheet& s, float h) {
  float sc = s.m.scale(); if (sc < 1e-4f || s.alpha <= 0) return;
  float x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (auto& o : s.ops) if (!o.ink) for (auto& c : o.p.c) { int n = c.k == 'C' ? 6 : c.k == 'Z' ? 0 : 2; for (int i = 0; i < n; i += 2) { V2 q = s.m({c.v[i], c.v[i + 1]}); float g = o.w * sc * .6f + 1;
    x0 = min(x0, q.x - g); y0 = min(y0, q.y - g); x1 = max(x1, q.x + g); y1 = max(y1, q.y + g); } }
  h *= sc; float reach = s.shadow ? h * 2.6f + 6 : 2; const Rect& K = F.clip;
  if (x1 + reach < K.x0 || y1 + reach < K.y0 || x0 - reach > K.x1 || y0 - reach > K.y1 || x1 < x0) return;
  int X0 = max((int)x0 - 3, K.x0 - (int)reach - 3), Y0 = max((int)y0 - 3, K.y0 - (int)reach - 3), X1 = min((int)x1 + 4, K.x1 + (int)reach + 3), Y1 = min((int)y1 + 4, K.y1 + (int)reach + 3);
  int w = X1 - X0, hh = Y1 - Y0; if (w <= 0 || hh <= 0) return;
  cairo_surface_t* S = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, w, hh); cairo_t* cr = cairo_create(S);
  cairo_matrix_t mt; cairo_matrix_init(&mt, s.m.a, s.m.b, s.m.c, s.m.d, s.m.e - X0, s.m.f - Y0); cairo_set_matrix(cr, &mt);
  cairo_set_line_cap(cr, CAIRO_LINE_CAP_ROUND); cairo_set_line_join(cr, CAIRO_LINE_JOIN_ROUND);
  if (s.evenodd) cairo_set_fill_rule(cr, CAIRO_FILL_RULE_EVEN_ODD);
  for (auto& o : s.ops) { cairo_set_operator(cr, o.ink ? CAIRO_OPERATOR_ATOP : CAIRO_OPERATOR_OVER); trace(cr, o.p);
    if (o.img) { cairo_set_source_surface(cr, o.img, o.gy0, o.gy1); cairo_pattern_set_filter(cairo_get_source(cr), CAIRO_FILTER_GOOD); cairo_fill(cr); continue; }
    if (o.g) { auto g = cairo_pattern_create_linear(0, o.gy0, 0, o.gy1); cairo_pattern_add_color_stop_rgb(g, 0, o.c.r, o.c.g, o.c.b); cairo_pattern_add_color_stop_rgb(g, 1, o.c2.r, o.c2.g, o.c2.b); cairo_set_source(cr, g); cairo_fill(cr); cairo_pattern_destroy(g); continue; }
    cairo_set_source_rgba(cr, o.c.r, o.c.g, o.c.b, o.a); if (o.w > 0) { cairo_set_line_width(cr, o.w); cairo_stroke(cr); } else cairo_fill(cr); }
  cairo_destroy(cr); cairo_surface_flush(S); const uint8_t* D = cairo_image_surface_get_data(S); int st = cairo_image_surface_get_stride(S);

  if (s.shadow && h > .3f) { // two shadows: a tight one where the sheet touches, a wide one from its height
    struct Sh { float sig, ox, oy, k; } sh[2] = {{max(.8f, h * .10f + 1.0f * min(sc, 1.f)), h * .10f + .8f * sc, h * .14f + 1.2f * sc, .38f}, {h * .46f + .6f, h * .52f, h * .74f, .46f}};
    for (auto& q : sh) { int f = q.sig > 9 ? 4 : q.sig > 4 ? 2 : 1, pad = (int)(q.sig * 3 / f) + 2, mw = w / f + 1 + 2 * pad, mh = hh / f + 1 + 2 * pad; vector<float> a(mw * mh, 0.f);
      for (int y = 0; y < hh / f; y++) for (int x = 0; x < w / f; x++) { int t = 0; for (int j = 0; j < f; j += (f + 1) / 2) for (int i = 0; i < f; i += (f + 1) / 2) t += D[(y * f + j) * st + (x * f + i) * 4 + 3];
        a[(y + pad) * mw + x + pad] = t / (255.f * (f == 1 ? 1 : 4)); }
      boxblur(a, mw, mh, q.sig / f);
      int ax = max(K.x0, (int)(X0 + q.ox - pad * f)), bx = min(K.x1, (int)(X1 + q.ox + pad * f)), ay = max(K.y0, (int)(Y0 + q.oy - pad * f)), by = min(K.y1, (int)(Y1 + q.oy + pad * f)); float k = q.k * s.alpha;
      for (int y = ay; y < by; y++) { float v = (y - Y0 - q.oy) / f + pad; int iy = (int)v; float fy = v - iy; if (iy < 0 || iy + 1 >= mh) continue; float* p = &F.px[(y * W + ax) * 3];
        for (int x = ax; x < bx; x++, p += 3) { float u = (x - X0 - q.ox) / f + pad; int ix = (int)u; if (ix < 0 || ix + 1 >= mw) continue; float fx = u - ix; const float* m0 = &a[iy * mw + ix]; const float* m1 = m0 + mw;
          float t = (m0[0] * (1 - fx) + m0[1] * fx) * (1 - fy) + (m1[0] * (1 - fx) + m1[1] * fx) * fy; if (t < .003f) continue; t *= k;
          p[0] *= 1 - t; p[1] *= 1 - t * .97f; p[2] *= 1 - t * .88f; } } } }

  // the sheet itself
  int ax = max(X0 + 1, K.x0), bx = min(X1 - 1, K.x1), ay = max(Y0 + 1, K.y0), by = min(Y1 - 1, K.y1); float det = s.m.a * s.m.d - s.m.b * s.m.c, ia = s.m.d / det, ib = -s.m.b / det, ic = -s.m.c / det, id = s.m.a / det;
  float ts = sc > 1 ? 1.f : 1.f, amp = .16f * s.tex * min(1.f, sc * 1.1f), lipw = clampf(sc * 1.3f, .35f, 1.6f); int e = sc > 1.3f ? 2 : 1; float cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, rw = 2 / max(40.f, x1 - x0), rh = 2 / max(40.f, y1 - y0);
  auto A = [&](int x, int y) { x = clampf(x, 0, w - 1); y = clampf(y, 0, hh - 1); return (int)D[y * st + x * 4 + 3]; };
  for (int y = ay; y < by; y++) { const uint8_t* d = D + (y - Y0) * st + (ax - X0) * 4; float* p = &F.px[(y * W + ax) * 3];
    float lx = ia * (ax - s.m.e) + ic * (y - s.m.f), ly = ib * (ax - s.m.e) + id * (y - s.m.f); float ldy = (y - F.lamp.y) / F.reach;
    for (int x = ax; x < bx; x++, d += 4, p += 3, lx += ia, ly += ib) { int al = d[3]; if (!al) continue; float a = al / 255.f, inv = al == 255 ? 1.f : 255.f / al;
      float cb = LIN.v[min(255, (int)(d[0] * inv + .5f))], cg = LIN.v[min(255, (int)(d[1] * inv + .5f))], cr2 = LIN.v[min(255, (int)(d[2] * inv + .5f))];
      int ti = ((int)std::floor(ly * ts) & 1023) * 1024 + ((int)std::floor(lx * ts) & 1023);
      int gx = A(x - X0 + e, y - Y0) - A(x - X0 - e, y - Y0), gy = A(x - X0, y - Y0 + e) - A(x - X0, y - Y0 - e); // the cut edge
      float edge = (gx * .55f + gy * .8f) / 255.f * lipw, nx = TEX.nx[ti] * amp + s.bend.x * (x - cx) * rw, ny = TEX.ny[ti] * amp + s.bend.y * (y - cy) * rh;
      float dif = max(.05f, 1 + (-nx * .62f - ny * .78f)), am = 1 + TEX.al[ti] * s.tex;
      if (gx | gy) { float q = clampf(edge * .55f, -.38f, .5f); if (q > 0) { cb = lerp(cb, .9f, q * .75f); cg = lerp(cg, .94f, q * .75f); cr2 = lerp(cr2, 1.f, q * .75f); } else dif *= 1 + q; }
      float ldx = (x - F.lamp.x) / F.reach, fall = 1 / (1 + (ldx * ldx + ldy * ldy) * 1.6f);
      float R = cr2 * am * (F.amb.r + F.key.r * fall * dif) + cr2 * s.glow, G = cg * am * (F.amb.g + F.key.g * fall * dif) + cg * s.glow, B = cb * am * (F.amb.b + F.key.b * fall * dif) + cb * s.glow;
      a *= s.alpha; p[0] += (R - p[0]) * a; p[1] += (G - p[1]) * a; p[2] += (B - p[2]) * a; } }
  cairo_surface_destroy(S); }

inline void glow(Frame& F, V2 c, float r, C col, float k) { const Rect& K = F.clip; int ax = max(K.x0, (int)(c.x - r)), bx = min(K.x1, (int)(c.x + r)), ay = max(K.y0, (int)(c.y - r)), by = min(K.y1, (int)(c.y + r));
  for (int y = ay; y < by; y++) { float* p = &F.px[(y * W + ax) * 3]; for (int x = ax; x < bx; x++, p += 3) { float d = ((x - c.x) * (x - c.x) + (y - c.y) * (y - c.y)) / (r * r); if (d >= 1) continue; float g = (1 - d) * (1 - d) * k;
    p[0] += (p[0] + .05f) * col.r * g; p[1] += (p[1] + .05f) * col.g * g; p[2] += (p[2] + .05f) * col.b * g; } } }

// outside the circle the paper has no colour yet
inline void uncolour(Frame& F, V2 c, float r, int seed) { const Rect& K = F.clip;
  for (int y = K.y0; y < K.y1; y++) { float* p = &F.px[(y * W + K.x0) * 3]; for (int x = K.x0; x < K.x1; x++, p += 3) { float dx = x - c.x, dy = y - c.y, d = std::sqrt(dx * dx + dy * dy); float k = 1;
    if (r > 0) { if (d < r * .93f - 12) continue; float an = std::atan2(dy, dx), rr = r * (1 + .022f * std::sin(an * 9 + seed) + .014f * std::sin(an * 23 + seed * 2)); k = clampf((d - rr) / 3 + .5f);
      float rim = std::exp(-(d - rr) * (d - rr) / 90) * .5f; p[0] += rim * .9f; p[1] += rim * .8f; p[2] += rim * .55f; }
    float g = p[0] * .33f + p[1] * .52f + p[2] * .15f; k *= .93f; p[0] = lerp(p[0], g * .90f, k); p[1] = lerp(p[1], g * .95f, k); p[2] = lerp(p[2], g * 1.06f, k); } } }

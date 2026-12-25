// The Zaboonak carpet film: every language is a thread; woven together they fly.
// Ray-traced on the CPU with Embree, denoised with Open Image Denoise.
// film <first> <last> <step> <outdir> [spp] [scale]   writes f%05d.ppm (text is added by finish.py)
#include <embree4/rtcore.h>
#include <OpenImageDenoise/oidn.h>
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <string>
#include <thread>
#include <vector>
using std::vector;
const float PI = 3.14159265f;
struct V { float x = 0, y = 0, z = 0; };
inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V operator*(V a, float s) { return {a.x * s, a.y * s, a.z * s}; }
inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
inline V& operator+=(V& a, V b) { a = a + b; return a; }
inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float len(V a) { return std::sqrt(dot(a, a)); }
inline V norm(V a) { float l = len(a); return l > 0 ? a * (1 / l) : V{0, 0, 1}; }
inline float mix(float a, float b, float t) { return a + (b - a) * t; }
inline V mix(V a, V b, float t) { return a + (b - a) * t; }
inline float clamp(float x, float a = 0, float b = 1) { return x < a ? a : x > b ? b : x; }
inline float ss(float a, float b, float x) { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }
inline uint32_t hashu(uint32_t x) { x ^= x >> 16; x *= 0x7feb352d; x ^= x >> 15; x *= 0x846ca68b; x ^= x >> 16; return x; }
inline float h1(uint32_t x) { return (hashu(x * 2654435761u + 77) >> 8) / 16777216.f; }
struct Rng { uint32_t s; float operator()() { s = s * 747796405u + 2891336453u; uint32_t w = ((s >> ((s >> 28) + 4)) ^ s) * 277803737u; return (((w >> 22) ^ w) >> 8) / 16777216.f; } };
inline V lin(int r, int g, int b) { auto f = [](float c) { return std::pow(c / 255.f, 2.2f); }; return {f(r), f(g), f(b)}; }
const V TURQ = lin(18, 175, 187), SAFF = lin(250, 168, 24), MADD = lin(178, 26, 38), INDI = lin(28, 52, 120), CREAM = lin(246, 234, 208), RUST = lin(214, 96, 36), PINK = lin(232, 130, 120);

const int KW = 432, KH = 648;
const float K = .01f;
vector<uint8_t> carpet;   // rgb per knot
struct Word { vector<vector<V>> st; float total = 0; };
std::map<std::string, Word> words;

// ---- geometry containers
struct Curves {
  vector<float> v; vector<unsigned> idx; vector<V> col; vector<float> kind;  // kind 0 yarn, 1 tuft, 2 hair, 3 metal
  void seg(V a, float ra, V b, float rb, V c, float k) {
    unsigned i = v.size() / 4; for (float f : {a.x, a.y, a.z, ra, b.x, b.y, b.z, rb}) v.push_back(f);
    idx.push_back(i); col.push_back(c); kind.push_back(k);
  }
};
struct Mesh {
  vector<float> v; vector<unsigned> idx; vector<V> col; vector<float> em;
  void quad(V a, V b, V c, V d, V co, float e = 0) {
    unsigned i = v.size() / 3; for (V p : {a, b, c, d}) { v.push_back(p.x); v.push_back(p.y); v.push_back(p.z); }
    for (unsigned k : {0u, 1u, 2u, 0u, 2u, 3u}) idx.push_back(i + k);
    for (int k = 0; k < 2; k++) { col.push_back(co); em.push_back(e); }
  }
  void box(V c, V h, V co, float e = 0) {
    auto P = [&](int x, int y, int z) { return V{c.x + h.x * x, c.y + h.y * y, c.z + h.z * z}; };
    quad(P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1), co, e); quad(P(1, 1, -1), P(-1, 1, -1), P(-1, 1, 1), P(1, 1, 1), co, e);
    quad(P(-1, 1, -1), P(-1, -1, -1), P(-1, -1, 1), P(-1, 1, 1), co, e); quad(P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1), co, e);
    quad(P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1), co, e);
  }
};
struct Frame {
  Curves smooth, line; Mesh mesh;
  int mode = 0;           // 0 words on linen, 1 loom on tiles, 2 sky
  V eye, at, up{0, 0, 1}; float fov = 40, focus = 5, ap = 0;
  V eye2, at2;            // camera at shutter close
  V sun, sunc, amb; float night = 0; float t = 0; float burst = 0;
};

// ---- yarn: three twisted plies plus loose fibres
void yarn(Frame& f, const vector<V>& p, float R, V col, float s0 = 0, float fuzz = 1, uint32_t seed = 1) {
  if (p.size() < 2) return;
  vector<float> S(p.size(), 0); for (size_t i = 1; i < p.size(); i++) S[i] = S[i - 1] + len(p[i] - p[i - 1]);
  float L = S.back(), pitch = R * 7.5f, ds = pitch / 9; int n = std::max(3, int(L / ds) + 1);
  if (L < R * .2f) return;
  vector<V> q(n), T(n), A(n), B(n); size_t j = 0;
  for (int i = 0; i < n; i++) { float s = L * i / (n - 1); while (j + 2 < p.size() && S[j + 1] < s) j++; float u = (s - S[j]) / std::max(1e-6f, S[j + 1] - S[j]); q[i] = mix(p[j], p[j + 1], clamp(u)); }
  V ref{.13f, .31f, .94f};
  for (int i = 0; i < n; i++) { T[i] = norm(q[std::min(n - 1, i + 1)] - q[std::max(0, i - 1)]); if (i) ref = A[i - 1]; A[i] = norm(ref - T[i] * dot(ref, T[i])); B[i] = cross(T[i], A[i]); }
  for (int k = 0; k < 3; k++) {
    unsigned base = f.smooth.v.size() / 4;
    V c = col * (0.88f + .14f * k);
    auto put = [&](int i, float ext) {
      float s = s0 + L * i / (n - 1), a = s / pitch * 2 * PI + k * 2 * PI / 3; V o = q[i] + T[i] * ext + (A[i] * std::cos(a) + B[i] * std::sin(a)) * (R * .5f);
      for (float x : {o.x, o.y, o.z, ext == 0 ? R * .56f : std::fabs(ext) > R ? R * .02f : R * .40f}) f.smooth.v.push_back(x);
    };
    put(0, -R * 1.02f); put(0, -R * 1.01f); put(0, -R * .6f); for (int i = 0; i < n; i++) put(i, 0); put(n - 1, R * .6f); put(n - 1, R * 1.01f); put(n - 1, R * 1.02f);
    for (int i = 0; i + 3 < n + 6; i++) { f.smooth.idx.push_back(base + i); f.smooth.col.push_back(c); f.smooth.kind.push_back(0); }
  }
  int nh = int(L / R * 14 * fuzz);
  for (int i = 0; i < nh; i++) {
    uint32_t h = seed * 7919 + i * 13; int k = std::min(n - 1, int(h1(h) * n)); float a = h1(h + 1) * 2 * PI, l = R * (.5f + 1.3f * h1(h + 2));
    V d = A[k] * std::cos(a) + B[k] * std::sin(a), e = norm(d * .6f + T[k] * (h1(h + 3) * 2 - 1) + A[k] * (h1(h + 4) - .5f));
    V a0 = q[k] + d * (R * .85f), a1 = a0 + e * (l * .5f), a2 = a1 + norm(e + B[k] * (h1(h + 5) - .5f) + T[k] * (h1(h + 6) - .5f)) * (l * .5f);
    f.line.seg(a0, R * .013f, a1, R * .011f, col * 1.1f, 2); f.line.seg(a1, R * .011f, a2, R * .006f, col * 1.1f, 2);
  }
}
struct Xf { V o, x, y; V operator()(V p) const { return o + x * p.x + y * p.y + cross(x, y) * p.z; } };
vector<V> bez(V a, V b, V c, V d, int n = 40) { vector<V> r; for (int i = 0; i <= n; i++) { float t = float(i) / n, u = 1 - t; r.push_back(a * (u * u * u) + b * (3 * u * u * t) + c * (3 * u * t * t) + d * (t * t * t)); } return r; }
// draw the part [a,b] (0..1 of total thread length) of a word; returns the live end point(s)
struct Ends { V head, tail; V headDir, tailDir; bool any = false; };
Ends word(Frame& f, const std::string& n, const Xf& X, float scale, float R, V col, float a, float b, float fuzz, uint32_t seed) {
  Word& w = words[n]; float s = 0; Ends e;
  for (auto& st : w.st) {
    float L = 0; vector<V> p; vector<float> S; for (size_t i = 0; i < st.size(); i++) { if (i) L += len(st[i] - st[i - 1]); S.push_back(L); }
    float lo = a * w.total - s, hi = b * w.total - s; s += L;
    if (hi <= 0 || lo >= L) continue;
    for (size_t i = 0; i < st.size(); i++) if (S[i] >= lo && S[i] <= hi) { V q = st[i]; float lift = .35f * R / scale * std::sin(S[i] * 9.f + seed) ; q.z = R / scale * 1.02f + std::fabs(lift); p.push_back(X(q * scale)); }
    if (p.size() < 3) continue;
    yarn(f, p, R, col, std::max(0.f, lo) * scale, fuzz, seed + int(s * 100));
    if (!e.any) { e.tail = p[0]; e.tailDir = norm(p[0] - p[2]); } e.any = true; e.head = p.back(); e.headDir = norm(p.back() - p[p.size() - 3]);
  }
  return e;
}

// ---- carpet surface
struct Surf {
  Xf pose; float amp = 0, phase = 0, curl = 0, droop = 0;
  V at(float x, float y, float z = 0) const {
    float v = y / 3.24f, u = x / 2.16f;
    float e = .45f + .55f * v * v;
    float w = amp * e * std::sin(y * 1.55f - phase + .35f * x) + amp * .35f * std::sin(y * 2.9f - phase * 1.7f - x * 1.3f) + curl * (u * u * u * u) * (.6f + .4f * std::sin(phase * .8f + y)) - droop * v * v + amp * .28f * std::sin(x * 2.4f + phase * .9f) * v;
    return pose({x * (1 - .03f * curl), y * (1 - .06f * std::min(1.f, amp * 2)), w + z});
  }
};
struct Grid {  // cached surface + normal
  static const int NX = 73, NY = 109; vector<V> p, n;
  Grid(const Surf& s) : p(NX * NY), n(NX * NY) {
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) p[j * NX + i] = s.at((i / float(NX - 1) - .5f) * 4.32f, (j / float(NY - 1) - .5f) * 6.48f);
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { auto P = [&](int a, int b) { return p[clamp(b, 0, NY - 1) * NX + (int)clamp(a, 0, NX - 1)]; }; n[j * NX + i] = norm(cross(P(i + 1, j) - P(i - 1, j), P(i, j + 1) - P(i, j - 1))); }
  }
  void at(float x, float y, V& P, V& N) const {
    float a = clamp(x / 4.32f + .5f) * (NX - 1), b = clamp(y / 6.48f + .5f) * (NY - 1); int i = std::min(int(a), NX - 2), j = std::min(int(b), NY - 2); a -= i; b -= j;
    int o = j * NX + i; P = mix(mix(p[o], p[o + 1], a), mix(p[o + NX], p[o + NX + 1], a), b); N = norm(mix(mix(n[o], n[o + 1], a), mix(n[o + NX], n[o + NX + 1], a), b));
  }
};
V knotCol(int i, int r) {  // r counts from the bottom row
  const uint8_t* c = &carpet[((KH - 1 - r) * KW + i) * 3]; V v = lin(c[0], c[1], c[2]);
  return v * (.90f + .16f * h1(r / 5 + 900) + .06f * h1(r));   // abrash: dye varies by batch
}
struct Cull { V eye, f, r, u; float tx, ty; bool on = false; bool in(V p) const { if (!on) return true; V d = p - eye; float z = dot(d, f); return z > .02f && std::fabs(dot(d, r)) < z * tx * 1.12f + .06f && std::fabs(dot(d, u)) < z * ty * 1.12f + .06f; } };
Cull culler(const Frame& f, float aspect) { Cull c; c.eye = f.eye; c.f = norm(f.at - f.eye); c.r = norm(cross(c.f, f.up)); c.u = cross(c.r, c.f); c.ty = std::tan(f.fov * PI / 360); c.tx = c.ty * aspect; c.on = true; return c; }

void weave(Frame& f, const Surf& s, float F, float spread, float soft, float fringe, bool loose, const Cull& cull, float pxPerRad) {
  Grid g(s); const float H = .011f;
  for (int r = 0; r < KH; r++) for (int i = 0; i < KW; i++) {
    uint32_t h = r * KW + i; float q = clamp((F - r - h1(h) * spread) / soft); if (q <= 0) continue;
    float x = (i + .5f - KW / 2) * K, y = (r + .5f - KH / 2) * K; V P, N; g.at(x, y, P, N);
    if (!cull.in(P)) continue;
    float px = K * pxPerRad / len(P - cull.eye); V c = knotCol(i, r);
    float sc = q < 1 ? q * (1 + .5f * (1 - q)) : 1, dz = (1 - q) * (1 - q) * .06f;
    P += N * dz; V tx{1, 0, 0}; tx = norm(tx - N * dot(tx, N)); if (f.mode == 2) { tx = s.pose.x; tx = norm(tx - N * dot(tx, N)); } V ty = cross(N, tx);
    float many = ss(4.f, 9.f, px);
    if (h1(h + 5000000) < many) for (int k = 0; k < 4; k++) {
      uint32_t hk = h * 4 + k; float ox = ((k & 1) - .5f) * .0052f, oy = ((k >> 1) - .5f) * .0052f;
      V a = P + tx * ox + ty * oy, b = a + (N * (.85f + .3f * h1(hk)) + tx * ((h1(hk + 1) - .5f) * .5f) + ty * ((h1(hk + 2) - .62f) * .5f)) * (H * sc);
      f.line.seg(a, .0026f * sc, b, .0030f * sc, c * (.86f + .28f * h1(hk + 3)), 1);
    } else { V b = P + (N + tx * ((h1(h + 1) - .5f) * .3f) + ty * ((h1(h + 2) - .5f) * .3f)) * (H * .9f * sc); f.line.seg(P, .0046f * sc, b, .0054f * sc, c * (.92f + .16f * h1(h + 3)), 1); }
  }
  // backing cloth
  int nx = 72, ny = 108; float yF = (clamp(F - spread * .5f, 0, KH) - KH / 2) * K;
  for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) {
    float x0 = (i / float(nx) - .5f) * 4.32f, x1 = x0 + 4.32f / nx, y0 = (j / float(ny) - .5f) * 6.48f, y1 = std::min(yF, y0 + 6.48f / ny); if (y1 <= y0) continue; V a, b, c, d, n;
    g.at(x0, y0, a, n); g.at(x1, y0, b, n); g.at(x1, y1, c, n); g.at(x0, y1, d, n); f.mesh.quad(a, b, c, d, lin(150, 110, 84));
  }
  // warp strings and fringe
  for (int i = 0; i < KW / 2; i++) {
    float x = (i * 2 + 1 - KW / 2) * K; V c = CREAM * (.72f + .2f * h1(i + 40));
    if (yF < 3.235f) { V a, b, n; g.at(x, yF - .02f, a, n); g.at(x, 3.24f, b, n); f.line.seg(a + n * .003f, .0023f, b + n * .003f, .0023f, c, 0); }
    for (int e = -1; e <= 1; e += 2) {
      V p0 = s.at(x, e * 3.24f, .003f), pr = p0; V out = norm(s.at(x, e * 3.24f) - s.at(x, e * 3.10f)); int n = 5;
      if (!loose) { f.line.seg(p0, .0023f, p0 + V{0, e * fringe, 0}, .0023f, c, 0); continue; }
      for (int k = 1; k <= n; k++) { float u = float(k) / n * fringe; V q = p0 + out * u + V{(h1(i * 2 + e) - .5f) * u * .35f, 0, 0} + V{0, 0, -1} * (f.mode == 2 ? u * u * 1.2f : 0) + cross(s.pose.x, s.pose.y) * (.05f * std::sin(f.t * 9 + i * .11f + u * 8) * u / .2f); if (f.mode == 1) q.z = std::max(q.z, .004f); f.line.seg(pr, .0048f, q, .0048f * (1 - .4f * k / n), c, 0); pr = q; }
    }
  }
}

// ---- landmarks (z up, base at o)
void azadi(Frame& f, V o, float H, float rot) {
  float cr = std::cos(rot), sr = std::sin(rot);
  auto P = [&](float x, float y, float z) { return o + V{cr * x - sr * y, sr * x + cr * y, z} * H; };
  auto W = [](float h) { return h < .62f ? mix(.50f, .185f, std::pow(h / .62f, .55f)) : mix(.185f, .20f, (h - .62f) / .38f); };
  auto D = [](float h) { return h < .62f ? mix(.36f, .15f, std::pow(h / .62f, .6f)) : .15f; };
  auto A = [](float h) { float k = h / .46f; return k >= 1 ? 0.f : .25f * std::sqrt(1 - std::pow(k, 1.7f)); };
  V c = lin(240, 228, 210), dk = lin(168, 150, 136); int n = 120;
  for (int i = 0; i < n; i++) {
    float a = float(i) / n, b = float(i + 1) / n, wa = W(a), wb = W(b), da = D(a), db = D(b), aa = A(a), ab = A(b);
    for (int s = -1; s <= 1; s += 2) {
      int m = 7;  // vertical ribs on each half
      for (int k = 0; k < m; k++) {
        float u0 = float(k) / m, u1 = float(k + 1) / m; V co = k & 1 ? dk : c; float in = k & 1 ? .012f : 0;
        if (a > .47f && a < .60f && k < 4) co = (i / 3 + k) & 1 ? lin(28, 150, 165) : c;                 // turquoise lattice above the arch
        for (int q = -1; q <= 1; q += 2) f.mesh.quad(P(s * mix(aa, wa, u0), q * (da - in), a), P(s * mix(aa, wa, u1), q * (da - in), a), P(s * mix(ab, wb, u1), q * (db - in), b), P(s * mix(ab, wb, u0), q * (db - in), b), co);
      }
      f.mesh.quad(P(s * wa, -da, a), P(s * wa, da, a), P(s * wb, db, b), P(s * wb, -db, b), i % 12 > 9 && a > .6f ? dk : c);
      if (aa > 0) for (int k = 0; k < 9; k++) { float q0 = k / 4.5f - 1, q1 = (k + 1) / 4.5f - 1; V co = (k + i / 3) % 3 == 0 ? lin(236, 222, 196) : (k + i / 3) % 3 == 1 ? lin(30, 160, 174) : lin(36, 92, 150); f.mesh.quad(P(s * aa, da * q0, a), P(s * aa, da * q1, a), P(s * ab, db * q1, b), P(s * ab, db * q0, b), co); }
    }
  }
  f.mesh.quad(P(-.2f, -.15f, 1), P(.2f, -.15f, 1), P(.2f, .15f, 1), P(-.2f, .15f, 1), c);
  for (int k = -3; k <= 3; k++) for (int q = -1; q <= 1; q += 2) { V a = P(k * .052f, q * .152f, .84f), b = P(k * .052f, q * .152f, .95f); f.line.seg(a, .008f * H, b, .008f * H, lin(60, 60, 74), 0); }
}
void eiffel(Frame& f, V o, float H, float rot) {
  float cr = std::cos(rot), sr = std::sin(rot); V c = lin(150, 104, 74);
  auto P = [&](float x, float y, float z) { return o + V{cr * x - sr * y, sr * x + cr * y, z} * H; };
  auto W = [](float h) { return .012f + .19f * std::pow(1 - h, 3.1f) + .012f * (1 - h); };
  auto G = [](float h) { return h < .36f ? .085f * (1 - h * .9f) : 0.f; };  // leg thickness
  int n = 34; auto L = [&](V a, V b, float r) { f.line.seg(a, r * H, b, r * H, c, 3); };
  for (int i = 0; i < n; i++) {
    float a = std::pow(float(i) / n, 1.12f) * .93f, b = std::pow(float(i + 1) / n, 1.12f) * .93f, wa = W(a), wb = W(b), ga = G(a), gb = G(b); float r = mix(.0042f, .002f, a);
    if (a < .36f) for (int s = -1; s <= 1; s += 2) for (int q = -1; q <= 1; q += 2) {
      V A[4] = {P(s * wa, q * wa, a), P(s * (wa - ga), q * wa, a), P(s * (wa - ga), q * (wa - ga), a), P(s * wa, q * (wa - ga), a)}, B[4] = {P(s * wb, q * wb, b), P(s * (wb - gb), q * wb, b), P(s * (wb - gb), q * (wb - gb), b), P(s * wb, q * (wb - gb), b)};
      for (int k = 0; k < 4; k++) { L(A[k], B[k], r); L(A[k], B[(k + 1) % 4], r * .6f); L(A[(k + 1) % 4], B[k], r * .6f); L(B[k], B[(k + 1) % 4], r * .6f); }
    } else {
      V A[4] = {P(-wa, -wa, a), P(wa, -wa, a), P(wa, wa, a), P(-wa, wa, a)}, B[4] = {P(-wb, -wb, b), P(wb, -wb, b), P(wb, wb, b), P(-wb, wb, b)};
      for (int k = 0; k < 4; k++) { L(A[k], B[k], r); L(A[k], B[(k + 1) % 4], r * .7f); L(A[(k + 1) % 4], B[k], r * .7f); L(B[k], B[(k + 1) % 4], r * .6f); }
    }
  }
  for (float h : {.19f, .37f, .92f}) f.mesh.box(P(0, 0, h), V{W(h) * 1.12f + .004f, W(h) * 1.12f + .004f, .010f} * H, c * 1.15f);
  for (int k = 0; k < 24; k++) { float a = PI * k / 24, b = PI * (k + 1) / 24; for (int q = -1; q <= 1; q += 2) { auto Q = [&](float t, bool sw) { float x = std::cos(t) * .115f, z = .05f + std::sin(t) * .115f, y = q * (W(z)); return sw ? P(y, x, z) : P(x, y, z); }; L(Q(a, 0), Q(b, 0), .004f); L(Q(a, 1), Q(b, 1), .004f); } }
  f.line.seg(P(0, 0, .93f), .008f * H, P(0, 0, 1.0f), .002f * H, c, 3); f.mesh.box(P(0, 0, .945f), V{.012f, .012f, .012f} * H, SAFF, 3);
}
void bigben(Frame& f, V o, float H) {
  V c = lin(222, 178, 112), d = lin(150, 108, 66), roof = lin(52, 82, 88); auto P = [&](float x, float y, float z) { return o + V{x, y, z} * H; };
  f.mesh.box(P(0, 0, .28f), V{.078f, .078f, .30f} * H, c);
  for (int k = -3; k <= 3; k++) { for (int q = -1; q <= 1; q += 2) { f.line.seg(P(k * .0245f, q * .079f, 0), .0055f * H, P(k * .0245f, q * .079f, .57f), .0055f * H, k & 1 ? d : c, 0); f.line.seg(P(q * .079f, k * .0245f, 0), .0055f * H, P(q * .079f, k * .0245f, .57f), .0055f * H, k & 1 ? d : c, 0); } }
  for (float z : {.12f, .24f, .36f, .48f, .575f}) f.mesh.box(P(0, 0, z), V{.086f, .086f, .006f} * H, d);
  f.mesh.box(P(0, 0, .655f), V{.09f, .09f, .078f} * H, c); f.mesh.box(P(0, 0, .737f), V{.098f, .098f, .008f} * H, d);
  for (int s = 0; s < 2; s++) for (int q = -1; q <= 1; q += 2) {   // clock faces
    auto Q = [&](float a, float r, float o2) { float x = std::sin(a) * r, z = .655f + std::cos(a) * r; return s ? P(q * o2, x, z) : P(x, q * o2, z); };
    for (int k = 0; k < 40; k++) { float a = k * PI / 20, b = a + PI / 20; f.mesh.quad(Q(0, 0, .0915f), Q(a, .062f, .0915f), Q(b, .062f, .0915f), Q(0, 0, .0915f), lin(255, 246, 214), 1.4f); f.line.seg(Q(a, .066f, .092f), .005f * H, Q(b, .066f, .092f), .005f * H, SAFF, 3); }
    for (int k = 0; k < 12; k++) f.line.seg(Q(k * PI / 6, .05f, .0925f), .0022f * H, Q(k * PI / 6, .059f, .0925f), .0022f * H, lin(20, 24, 40), 0);
    f.line.seg(Q(0, 0, .094f), .0032f * H, Q(-.95f * q, .034f, .094f), .0028f * H, lin(20, 24, 40), 0); f.line.seg(Q(0, 0, .094f), .0028f * H, Q(1.05f * q, .052f, .094f), .002f * H, lin(20, 24, 40), 0);
  }
  f.mesh.box(P(0, 0, .775f), V{.066f, .066f, .034f} * H, lin(255, 200, 110), .5f);
  for (int k = -3; k <= 3; k++) for (int q = -1; q <= 1; q += 2) { f.line.seg(P(k * .023f, q * .07f, .74f), .006f * H, P(k * .023f, q * .07f, .81f), .006f * H, c, 0); f.line.seg(P(q * .07f, k * .023f, .74f), .006f * H, P(q * .07f, k * .023f, .81f), .006f * H, c, 0); }
  auto pyr = [&](float w, float z0, float w1, float z1, V co) { V a[4] = {P(-w, -w, z0), P(w, -w, z0), P(w, w, z0), P(-w, w, z0)}, b[4] = {P(-w1, -w1, z1), P(w1, -w1, z1), P(w1, w1, z1), P(-w1, w1, z1)}; for (int k = 0; k < 4; k++) f.mesh.quad(a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k], co); };
  pyr(.088f, .81f, .036f, .88f, roof); f.mesh.box(P(0, 0, .888f), V{.034f, .034f, .012f} * H, SAFF); pyr(.036f, .898f, .003f, .98f, roof); f.line.seg(P(0, 0, .97f), .004f * H, P(0, 0, 1.03f), .0015f * H, SAFF, 3);
  for (int x = -1; x <= 1; x += 2) for (int y = -1; y <= 1; y += 2) { f.line.seg(P(x * .086f, y * .086f, .74f), .008f * H, P(x * .086f, y * .086f, .84f), .001f * H, d, 0); }
}

// ---- keyframes
struct Key { float t; vector<float> v; };
vector<float> keys(const vector<Key>& k, float t) {  // smooth through every key
  int n = k.size(), i = 0; if (t <= k[0].t) return k[0].v; if (t >= k[n - 1].t) return k[n - 1].v; while (t > k[i + 1].t) i++;
  float h = k[i + 1].t - k[i].t, u = (t - k[i].t) / h; vector<float> r;
  for (size_t c = 0; c < k[0].v.size(); c++) {
    auto slope = [&](int j) { if (j == 0 || j == n - 1) return 0.f; float a = (k[j].v[c] - k[j - 1].v[c]) / (k[j].t - k[j - 1].t), b = (k[j + 1].v[c] - k[j].v[c]) / (k[j + 1].t - k[j].t); return a * b <= 0 ? 0.f : 2 * a * b / (a + b); };
    float a = k[i].v[c], b = k[i + 1].v[c], u2 = u * u, u3 = u2 * u; r.push_back(a * (2 * u3 - 3 * u2 + 1) + b * (3 * u2 - 2 * u3) + slope(i) * h * (u3 - 2 * u2 + u) + slope(i + 1) * h * (u3 - u2));
  }
  return r;
}

const float BAR = 5.f / 3, T1 = 5, T2 = 15, T3 = 23.3333f, TEND = 29;
float aspect = 1080.f / 1920;
struct WordCue { const char* n; float x, y, rot, sc; V c; float t0, t1; };
void orbit(Frame& f, V at, float dist, float pitch, float yaw, V* eye = nullptr) { V e = at + V{std::sin(yaw) * std::cos(pitch), -std::cos(yaw) * std::cos(pitch), std::sin(pitch)} * dist; if (eye) *eye = e; else { f.at = at; f.eye = e; } }

void sceneWords(Frame& f, float t) {
  f.mode = 0; f.sun = norm({-.75f, .42f, .62f}); f.sunc = V{1.0f, .80f, .56f} * 3.7f; f.amb = V{.50f, .60f, .80f} * .62f;
  static const WordCue W[] = {{"hello", -.62f, 1.30f, .09f, .98f, TURQ, -.55f, .65f}, {"nihao", .74f, .42f, -.07f, .86f, SAFF, .5f, 1.35f}, {"hola", -.72f, -.45f, .06f, .98f, RUST, 1.05f, 1.8f}, {"bonjour", .20f, -1.42f, -.05f, 1.0f, INDI, 1.55f, 2.45f}, {"salam", .05f, -2.72f, .02f, 1.35f, MADD, 2.1f, 3.05f}};
  int id = 0;
  for (auto& w : W) {
    id++; float b = ss(w.t0, w.t1, t) * .5f + clamp((t - w.t0) / (w.t1 - w.t0)) * .5f, o = 3.45f + id * .06f, a = clamp((t - o) / .95f); a = a * a * (3 - 2 * a);
    Xf X{{w.x, w.y, 0}, {std::cos(w.rot), std::sin(w.rot), 0}, {-std::sin(w.rot), std::cos(w.rot), 0}}; float R = .033f;
    if (b <= 0) continue;
    if (a > 0) {                                                                   // pulled straight, up towards the loom
      V far{(id - 3) * .27f + .02f * std::sin(t * 40 + id * 2), 16, .5f}; Ends e = word(f, w.n, X, w.sc, R, w.c, a, 1, .6f, id * 1000); V h = e.any ? e.tail : V{w.x + .5f * w.sc, w.y, R}; float k = ss(0, .25f, a);
      V m = mix(h + (e.any ? e.tailDir : V{0, 1, 0}) * .25f, h + V{(far.x - h.x) * .5f, 1.6f, .06f}, k); yarn(f, bez(h, m, V{far.x, mix(h.y + 1.5f, 3.2f, k), .10f + .3f * (1 - k)}, far, 160), R, w.c, -a * 14, .5f, id);
    } else {
      Ends e = word(f, w.n, X, w.sc, R, w.c, 0, b, 1, id * 1000);           // laid down by a thread falling from above
      if (e.any && b < 1) { V h = e.head; yarn(f, bez(h, h + e.headDir * .22f + V{0, 0, .05f}, h + V{.25f, .5f, 1.3f}, h + V{.5f + .3f * std::sin(t * 3 + id), 1.6f, 4.2f}), R, w.c, 0, .7f, id); }
    }
    (void)o;
  }
  // near the end the camera dives into the turquoise thread
  auto c = keys({{0, {-.95f, 1.15f, 2.7f, .82f, -.30f}}, {1.1f, {-.05f, .85f, 4.6f, .98f, -.12f}}, {2.3f, {.0f, -.45f, 7.6f, 1.20f, .05f}}, {3.5f, {.0f, -.12f, 9.9f, 1.36f, 0}}, {4.1f, {.0f, .5f, 7.6f, 1.2f, 0}}, {5.05f, {.0f, 5.6f, 2.3f, .9f, .0f}}}, t);
  f.fov = 42; orbit(f, {c[0], c[1], 0}, c[2], c[3], c[4]); f.focus = c[2]; f.ap = .018f * c[2] * .35f;
  auto d = keys({{0, {-.95f, 1.15f, 2.7f, .82f, -.30f}}, {1.1f, {-.05f, .85f, 4.6f, .98f, -.12f}}, {2.3f, {.0f, -.45f, 7.6f, 1.20f, .05f}}, {3.5f, {.0f, -.12f, 9.9f, 1.36f, 0}}, {4.1f, {.0f, .5f, 7.6f, 1.2f, 0}}, {5.05f, {.0f, 5.6f, 2.3f, .9f, .0f}}}, t + .016f);
  Frame g; orbit(g, {d[0], d[1], 0}, d[2], d[3], d[4]); f.eye2 = g.eye; f.at2 = g.at;
}
vector<Key> loomKeys() { // front row, view distance, pitch, yaw, x, y offset from the front
  return {{4.9f, {150, .62f, .52f, .55f, -.62f, -.02f}}, {6.67f, {178, .85f, .60f, .35f, -.45f, -.03f}}, {8.33f, {238, 1.75f, .78f, .12f, -.12f, -.12f}}, {10.0f, {410, 4.6f, .98f, -.10f, 0, -.9f}}, {11.5f, {700, 11.2f, 1.18f, -.06f, 0, -2.85f}}, {13.2f, {700, 11.8f, 1.22f, .0f, 0, -2.85f}}, {15.1f, {700, 10.4f, 1.10f, .10f, 0, -3.0f}}};
}
void sceneLoom(Frame& f, float t) {
  f.mode = 1; f.sun = norm({-.80f, .30f, .60f}); f.sunc = V{1.0f, .82f, .60f} * 3.6f; f.amb = V{.52f, .62f, .82f} * .66f;
  auto pose = [&](float t, V& at, V& eye, float& d) { auto k = keys(loomKeys(), t); at = {k[4], (std::min(k[0], 660.f) - 324) * K + k[5], 0}; d = k[1]; Frame g; orbit(g, at, d, k[2], k[3]); eye = g.eye; };
  float d, d2; pose(t, f.at, f.eye, d); pose(t + .016f, f.at2, f.eye2, d2); f.fov = 42; f.focus = d; f.ap = .02f * std::pow(d, .75f) * (1 - .7f * ss(3, 9, d));
  auto k = keys(loomKeys(), t); auto k2 = keys(loomKeys(), t + .1f); float rate = (k2[0] - k[0]) * 10;
  // the loom beats in time with the drum: rows jump forward on each beat
  float beat = t / (BAR / 2), fr = beat - std::floor(beat), F = k[0] - rate * (BAR / 2) * .35f * (ss(0, 1, fr) - fr) ;
  float lift = ss(13.25f, 15.0f, t); lift = lift * lift; Surf s; s.phase = t * 5.2f;
  s.amp = .16f * ss(12.0f, 13.6f, t) + .10f * lift; s.curl = .35f * ss(12.9f, 14.2f, t);
  float roll = .20f * lift, pit = .42f * lift;
  s.pose = {{.0f, -3.5f * lift, .02f + s.amp * 1.35f + 8.4f * lift}, norm(V{std::cos(roll), 0, std::sin(roll)}), norm(V{0, std::cos(pit), std::sin(pit)})}; s.pose.y = norm(s.pose.y - s.pose.x * dot(s.pose.y, s.pose.x));
  Cull c = culler(f, aspect); float ppr = 1920 / (2 * std::tan(f.fov * PI / 360));
  float retract = ss(11.3f, 12.3f, t); weave(f, s, F, 3 + rate * .10f, 1.5f + rate * .03f, mix(3.f, .17f, retract), retract > .999f, c, ppr);
  // coloured threads feeding the row being knotted
  float yF = (std::min(F, 648.f) - 324) * K, sc = d / .62f, away = ss(10.9f, 11.5f, t); V cs[] = {TURQ, SAFF, MADD, CREAM, INDI, PINK, RUST, TURQ, SAFF};
  if (away < 1) for (int i = 0; i < 9; i++) {
    float w = .19f * sc * std::min(1.f, 11 / sc), x = clamp(f.at.x + (i - 4) * w * .24f + w * .30f * std::sin(t * 3.77f + i * 2.1f), -2.1f, 2.1f); float zz = std::min(sc, 7.f);
    V a{x, yF - .012f, .006f + away * 5}, e{f.at.x + (i - 4) * w * .55f, yF + 1.1f * zz, .95f * zz + away * 5};
    yarn(f, bez(a, a + V{0, .05f * zz, .10f * zz}, mix(a, e, .5f) + V{.05f * zz * std::sin(t * 2 + i), 0, -.10f * zz}, e), .0062f * std::pow(sc, .35f), cs[i], t * .5f, sc < 4 ? .7f : 0, i + 50);
  }
}
struct Fly { V p; float yawv, bank; };
Fly flight(float t) {
  auto X = [](float t) { return keys({{15, {-1.8f}}, {16.4f, {1.6f}}, {17.8f, {0}}, {19.0f, {0}}, {20.3f, {2.1f}}, {21.8f, {-1.9f}}, {23.4f, {0}}}, t)[0]; };
  auto P = [&](float t) { float y = t < 23 ? (t - T2) * 12 : 96 + 12 * .6f * (1 - std::exp(-(t - 23) / .6f)); return V{X(t), y, keys({{15, {0}}, {17.0f, {.2f}}, {18.1f, {-1.3f}}, {19.2f, {-.7f}}, {20.6f, {.4f}}, {23, {0}}}, t)[0]}; };
  V a = P(t - .1f), b = P(t + .1f), v = (b - a) * 5; float acc = (X(t + .25f) - 2 * X(t) + X(t - .25f)) / .0625f; v.y = std::max(v.y, 6.f); return {P(t), std::atan2(v.x, v.y), clamp(acc * .06f, -.55f, .55f)};
}
void sceneSky(Frame& f, float t) {
  f.mode = 2; float n = f.night = ss(21.8f, 25.0f, t);
  Fly y = flight(t); float up = ss(T3 - .5f, T3 + 1.7f, t), spin = ss(T3 - .2f, T3 + 2.1f, t) * 2 * PI;
  f.burst = .88f * (1 - ss(T2, T2 + .55f, t));
  f.sun = norm(mix(V{.80f, -.16f, .46f}, V{.35f, -.85f, .55f}, up)); f.sunc = mix(V{1.0f, .70f, .42f} * 3.8f, V{1.0f, .86f, .70f} * 2.7f, n); f.amb = mix(V{.66f, .60f, .80f} * .80f, V{.42f, .55f, .85f} * .75f, n);
  // camera follows behind, then the carpet rears up to face it
  auto ck = keys({{15, {.10f, 5.6f, 5.4f}}, {16.4f, {.08f, 5.4f, 3.6f}}, {17.9f, {0, 2.6f, 1.6f}}, {19.5f, {0, 1.6f, 1.7f}}, {20.7f, {-.20f, 5.2f, 2.5f}}, {22.2f, {.14f, 5.4f, 2.4f}}, {23.4f, {0, 5.4f, 2.2f}}}, t); float swing = ck[0], drop = ss(T2, T2 + 1.6f, t); V base{y.p.x * mix(.55f, .0f, up), y.p.y, 0};
  float dist = mix(mix(9.5f, 11.8f, drop), 14.6f, up), high = mix(ck[1], .6f, up);
  f.eye = base + V{std::sin(swing) * dist * (1 - up), -std::cos(swing * (1 - up)) * dist, high}; f.at = base + mix(V{0, 6.f, ck[2]}, V{0, 0, .9f}, up); f.fov = mix(50, 44, up); f.focus = dist * 1.4f; f.ap = .0f; f.eye2 = f.eye; f.at2 = f.at;
  Surf s; s.phase = t * 5.6f; s.amp = mix(.24f, .075f, up); s.curl = mix(.22f, .05f, up); s.droop = .1f * (1 - up);
  V fw{std::sin(y.yawv) * (1 - up), std::cos(y.yawv), .06f}; fw = norm(fw); V rt = norm(cross(fw, {0, 0, 1})), nn = cross(rt, fw); float bk = y.bank * (1 - up); rt = norm(rt * std::cos(bk) - nn * std::sin(bk));
  float pa = up * PI / 2 * .985f; V fu = norm(fw * std::cos(pa) + V{0, 0, 1} * std::sin(pa)); V r2 = norm(rt - fu * dot(rt, fu)), n2 = cross(r2, fu); r2 = norm(r2 * std::cos(spin) + n2 * std::sin(spin));
  V center = mix(y.p, V{0, y.p.y, 2.62f + .05f * std::sin(t * 1.9f)}, up); s.pose = {center, r2, fu};
  Cull none; none.eye = f.eye; float ppr = 1920 / (2 * std::tan(f.fov * PI / 360)); weave(f, s, 9999, 0, 1, .2f, true, none, ppr);
  if (up < .95f) {
    V o1{0, 41, -6.0f}, o2{-8.6f, 88, -7.f}, o3{8.6f, 121, -7.f};
    if (t < 20) azadi(f, o1, 22.5f, 0); if (t < 23.4f) eiffel(f, o2, 23, .3f); bigben(f, o3, 19);
    struct C { const char* n; float x, y, z, sc; V c; float t0, t1; } cs[] = {{"salam", -1.3f, 29, 3.4f, 2.1f, MADD * 1.2f, 15.3f, 16.4f}, {"bonjour", 1.7f, 73, 3.0f, 1.75f, SAFF, 19.3f, 20.5f}, {"hello", -1.7f, 91, 3.0f, 2.1f, TURQ * 1.2f, 21.0f, 22.1f}};
    int id = 0; for (auto& c : cs) { id++; if (t < c.t0 || c.y < f.eye.y + 9.5f) continue; Xf X{{c.x, c.y, c.z + .2f * std::sin(t * 1.6f)}, {1, 0, 0}, {0, 0, 1}}; float b = ss(c.t0, c.t1, t); Ends e = word(f, c.n, X, c.sc, .085f, c.c, 0, b, .5f, id * 777);
      if (e.any) { V q = s.at(0, 3.25f), h = e.head; float g = 1 - ss(c.t1, c.t1 + .5f, t); if (g > 0) { auto p = bez(q, q + fw * 4.f, h + e.headDir * 1.5f + V{0, -3, 0}, h, 60); int m = std::max(2, int(p.size() * g)); vector<V> r(p.end() - m, p.end()); yarn(f, r, .06f, c.c, 0, .2f, id); } } }
  }
}
void build(Frame& f, float t) { f.t = t; if (t < T1) sceneWords(f, t); else if (t < T2) sceneLoom(f, t); else sceneSky(f, t); }

// ---- noise
const int NN = 64; vector<float> vol;
void initNoise() { vol.resize(NN * NN * NN); for (size_t i = 0; i < vol.size(); i++) vol[i] = h1(i + 31337); }
inline float vn(float x, float y, float z) { float fx = std::floor(x), fy = std::floor(y), fz = std::floor(z); int i = int(fx), j = int(fy), k = int(fz); x -= fx; y -= fy; z -= fz; x = x * x * (3 - 2 * x); y = y * y * (3 - 2 * y); z = z * z * (3 - 2 * z);
  auto g = [&](int a, int b, int c) { return vol[((c & 63) << 12) | ((b & 63) << 6) | (a & 63)]; };
  return mix(mix(mix(g(i, j, k), g(i + 1, j, k), x), mix(g(i, j + 1, k), g(i + 1, j + 1, k), x), y), mix(mix(g(i, j, k + 1), g(i + 1, j, k + 1), x), mix(g(i, j + 1, k + 1), g(i + 1, j + 1, k + 1), x), y), z); }
float cloudD(V p, int oct) {
  float top = -5.2f + 3.6f * (vn(p.x * .075f, p.y * .075f, 3.3f) - .45f) + 1.8f * (vn(p.x * .2f + 9, p.y * .2f, 7.1f) - .5f); float e = top - p.z; if (e < -2.6f) return 0;
  float n = 0, a = 1.25f, q = .42f; for (int i = 0; i < oct; i++) { n += a * (vn(p.x * q, p.y * q, p.z * q + i * 9) - .5f); a *= .55f; q *= 2.15f; } return clamp((e + n * 2.2f) * .55f) * 1.1f;
}
V sky(V d, const Frame& f, bool disc = false) {
  float z = std::max(0.f, d.z); V day = mix(V{1.12f, .47f, .32f}, V{.60f, .24f, .38f}, ss(0, .16f, z)); day = mix(day, V{.13f, .15f, .36f}, ss(.10f, .42f, z)); day = mix(day, V{.035f, .075f, .19f}, ss(.35f, .85f, z));
  V nt = mix(V{.075f, .105f, .24f}, V{.022f, .050f, .135f}, ss(0, .28f, z)); nt = mix(nt, V{.008f, .022f, .06f}, ss(.2f, .7f, z));
  V s = norm({.30f, 1, .055f}); float g = std::max(0.f, dot(d, s)); day += V{1.5f, .8f, .35f} * (std::pow(g, 40.f) * .75f) + V{3.f, 2.1f, 1.2f} * (disc ? ss(.99915f, .9994f, g) * 2.2f : 0); return mix(day, nt, f.night);
}
void cloudMarch(V o, V d, float tmax, const Frame& f, Rng& rng, V& c, float& T) {
  c = {}; T = 1; const float zt = -1.8f, zb = -11; float t0 = 0, t1 = std::min(tmax, 230.f);
  if (o.z > zt) { if (d.z >= -1e-4f) return; t0 = (zt - o.z) / d.z; t1 = std::min(t1, (zb - o.z) / d.z); } if (t1 <= t0) return;
  V sd = norm(mix(V{.45f, .75f, .33f}, V{-.80f, .25f, .30f}, f.night)); float t = t0; float jit = rng();
  for (int i = 0; i < 90 && t < t1 && T > .02f; i++) {
    float dt = .28f + (t) * .018f; V p = o + d * (t + dt * jit); float den = cloudD(p, t < 60 ? 4 : 3);
    if (den > .01f) {
      float sh = 0; for (float l : {.5f, 1.4f, 3.2f}) sh += cloudD(p + sd * l, 2) * l * .75f; float lit = std::exp(-sh * .62f), pw = 1 - .6f * std::exp(-den * 3);
      float hh = ss(-10, -4, p.z); V lc = mix(V{1.75f, .92f, .50f}, V{.42f, .52f, .80f}, f.night), ac = mix(V{.27f, .20f, .38f}, V{.010f, .024f, .080f}, f.night) * mix(.55f, 1.f, hh); V col = lc * (lit * pw) + ac;
      float fog = 1 - std::exp(-t / 130); V hz = sky(norm(V{d.x, d.y, .015f}), f); col = mix(col, hz, fog); float a = 1 - std::exp(-den * dt * 1.5f); c += col * (T * a); T *= 1 - a;
    }
    t += den > .01f ? dt : dt * 1.5f;
  }
}
// sunlight through a coloured-glass lattice window
V gobo(V p, V sun, int mode, float t) {
  float x = p.x - sun.x / sun.z * p.z, y = p.y - sun.y / sun.z * p.z; x += t * .035f; float a = .5f, c = std::cos(a), s = std::sin(a), sc = mode ? 1.25f : 1.05f; float u = (c * x + s * y) / sc, v = (-s * x + c * y) / (sc * 1.35f);
  float cu = std::floor(u), cv = std::floor(v), fu = u - cu - .5f, fv = v - cv - .5f; float bar = std::max(std::fabs(fu), std::fabs(fv)), w = ss(.46f, .425f, bar);
  float r = std::sqrt(fu * fu + fv * fv), an = std::atan2(fv, fu), star = .27f + .055f * std::cos(8 * an); w *= clamp(ss(star + .0f, star - .02f, r) + ss(star + .02f, star + .045f, r)); float dg = std::min(std::fabs(fu - fv), std::fabs(fu + fv)); if (r > star + .02f) w *= ss(.006f, .028f, dg);
  int h = int(hashu(int(cu) * 31 + int(cv) * 17 + 5) % 5); V tint{1, 1, 1}; if (r < star) { V g[] = {{.35f, 1.0f, 1.05f}, {1.15f, .80f, .25f}, {1.1f, .38f, .34f}, {1, 1, 1}, {.45f, .62f, 1.15f}}; tint = mix(V{1, 1, 1}, g[h], .85f); }
  return tint * (.16f + .84f * w);
}
void floorMat(V p, int mode, V& alb, V& n, float dist) {
  float fade = 1 - ss(3.5f, 7.f, dist);
  if (mode == 0) { float s = 62; float a = p.x * s, b = p.y * s; float ia = std::floor(a), ib = std::floor(b); bool over = (int(ia) + int(ib)) & 1; float fa = a - ia - .5f, fb = b - ib - .5f; float slub = vn(ia * .37f, b * .05f, 1) * .5f + vn(a * .05f, ib * .37f, 5) * .5f;
    alb = lin(206, 180, 142) * (.70f + .5f * slub) * (1 - .45f * fade * std::pow(std::max(std::fabs(over ? fa : fb) * 2, .0f), 4.f)); n = norm(V{(over ? fa * .9f : fa * .25f) * fade, (over ? fb * .25f : fb * .9f) * fade, 1}); float w = (vn(p.x * 1.3f, p.y * 1.3f, 2) - .5f); n = norm(n + V{w * .25f, w * -.2f, 0}); return; }
  float s = 1.15f, x = p.x / s, y = p.y / s, cx = std::floor(x), cy = std::floor(y), fx = x - cx - .5f, fy = y - cy - .5f; float cut = std::fabs(fx) + std::fabs(fy), e = std::min(.5f - std::max(std::fabs(fx), std::fabs(fy)), std::fabs(.76f - cut) * .7071f); float gr = ss(.004f, .012f, e), m = vn(p.x * 9, p.y * 9, 1) * .5f + vn(p.x * 31, p.y * 31, 4) * .3f + .2f;
  V a = cut > .76f ? lin(22, 140, 152) * (.75f + .5f * m) : lin(196, 128, 92) * (.72f + .45f * m) * (.85f + .3f * h1(int(cx) * 71 + int(cy) * 13 + 999)); alb = mix(lin(120, 98, 80), a, gr); n = norm({(vn(p.x * 14, p.y * 14, 8) - .5f) * .10f, (vn(p.x * 14, p.y * 14, 12) - .5f) * .10f, 1});
}

int main(int ac, char** av) {
  int a = atoi(av[1]), b = atoi(av[2]), st = atoi(av[3]); std::string out = av[4]; int spp = ac > 5 ? atoi(av[5]) : 8; float scl = ac > 6 ? atof(av[6]) : 1; int W = int(1080 * scl), H = int(1920 * scl);
  initNoise();
  { std::ifstream f("assets/carpet.rgb", std::ios::binary); carpet.resize(KW * KH * 3); f.read((char*)carpet.data(), carpet.size()); if (!f) { puts("no carpet.rgb"); return 1; } }
  { std::ifstream f("assets/words.txt"); std::string n; int c; while (f >> n >> c) { Word w; while (c--) { int m; f >> m; vector<V> p(m); for (auto& q : p) f >> q.x >> q.y; for (int i = 1; i < m; i++) w.total += len(p[i] - p[i - 1]); w.st.push_back(p); } words[n] = w; } }
  RTCDevice dev = rtcNewDevice(nullptr); OIDNDevice od = oidnNewDevice(OIDN_DEVICE_TYPE_CPU); oidnSetDeviceInt(od, "numThreads", std::thread::hardware_concurrency()); oidnCommitDevice(od);
  size_t N = W * H; OIDNBuffer bc = oidnNewBuffer(od, N * 12), ba = oidnNewBuffer(od, N * 12), bn = oidnNewBuffer(od, N * 12), bo = oidnNewBuffer(od, N * 12);
  V *C = (V*)oidnGetBufferData(bc), *A = (V*)oidnGetBufferData(ba), *Nn = (V*)oidnGetBufferData(bn), *O = (V*)oidnGetBufferData(bo);
  OIDNFilter fl = oidnNewFilter(od, "RT"); oidnSetFilterImage(fl, "color", bc, OIDN_FORMAT_FLOAT3, W, H, 0, 0, 0); oidnSetFilterImage(fl, "albedo", ba, OIDN_FORMAT_FLOAT3, W, H, 0, 0, 0); oidnSetFilterImage(fl, "normal", bn, OIDN_FORMAT_FLOAT3, W, H, 0, 0, 0); oidnSetFilterImage(fl, "output", bo, OIDN_FORMAT_FLOAT3, W, H, 0, 0, 0); oidnSetFilterBool(fl, "hdr", true); oidnCommitFilter(fl);
  int nt = std::thread::hardware_concurrency(); auto par = [&](int n, auto fn) { std::atomic<int> q{0}; vector<std::thread> th; for (int i = 0; i < nt; i++) th.emplace_back([&] { for (int j; (j = q++) < n;) fn(j); }); for (auto& t : th) t.join(); };
  for (int fr = a; fr < b; fr += st) {
    char fn[512]; snprintf(fn, 512, "%s/f%05d.ppm", out.c_str(), fr); if (FILE* e = fopen(fn, "rb")) { fclose(e); continue; }
    Frame f; build(f, fr / 30.f);
    RTCScene sc = rtcNewScene(dev); rtcSetSceneFlags(sc, RTC_SCENE_FLAG_NONE);
    auto addC = [&](Curves& c, RTCGeometryType ty, unsigned id) { if (c.idx.empty()) return; c.v.resize(c.v.size() + 4); RTCGeometry g = rtcNewGeometry(dev, ty); rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT4, c.v.data(), 0, 16, c.v.size() / 4); rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT, c.idx.data(), 0, 4, c.idx.size()); rtcCommitGeometry(g); rtcAttachGeometryByID(sc, g, id); rtcReleaseGeometry(g); };
    addC(f.smooth, RTC_GEOMETRY_TYPE_ROUND_CATMULL_ROM_CURVE, 0); addC(f.line, RTC_GEOMETRY_TYPE_ROUND_LINEAR_CURVE, 1);
    if (!f.mesh.idx.empty()) { f.mesh.v.resize(f.mesh.v.size() + 4); RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE); rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, f.mesh.v.data(), 0, 12, f.mesh.v.size() / 3); rtcSetSharedGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, f.mesh.idx.data(), 0, 12, f.mesh.idx.size() / 3); rtcCommitGeometry(g); rtcAttachGeometryByID(sc, g, 2); rtcReleaseGeometry(g); }
    rtcCommitScene(sc);
    struct Cam { V e, f, r, u; }; auto mk = [&](V e, V at) { Cam c; c.e = e; c.f = norm(at - e); c.r = norm(cross(c.f, f.up)); c.u = cross(c.r, c.f); return c; }; Cam c0 = mk(f.eye, f.at), c1 = mk(f.eye2, f.at2); float ty = std::tan(f.fov * PI / 360), tx = ty * W / H;
    vector<float> cov(N, 0);
    auto baseCol = [&](const RTCRayHit& h, V& al, float& em, float& kd) { em = 0; kd = 0; if (h.hit.geomID == 2) { al = f.mesh.col[h.hit.primID]; em = f.mesh.em[h.hit.primID]; kd = 4; } else { Curves& c = h.hit.geomID ? f.line : f.smooth; al = c.col[h.hit.primID]; kd = c.kind[h.hit.primID]; if (kd == 1) al = al * (.25f + .75f * h.hit.u); } };
    par(H, [&](int y) {
      Rng rng{hashu(fr * 9973 + y * 7 + 1)};
      for (int x = 0; x < W; x++) {
        V cs, as, ns; float cv = 0; float px0 = rng(), py0 = rng();
        for (int s = 0; s < spp; s++) {
          float jx = std::fmod(px0 + s * .7548777f, 1.f), jy = std::fmod(py0 + s * .5698403f, 1.f), tm = (s + rng()) / spp; Cam c = f.mode == 2 ? c0 : Cam{mix(c0.e, c1.e, tm), norm(mix(c0.f, c1.f, tm)), mix(c0.r, c1.r, tm), mix(c0.u, c1.u, tm)};
          V d = c.f + c.r * (((x + jx) / W * 2 - 1) * tx) + c.u * ((1 - (y + jy) / H * 2) * ty); V o = c.e;
          if (f.ap > 0) { float r = std::sqrt(rng()) * f.ap, an = rng() * 2 * PI; V l = c.r * (r * std::cos(an)) + c.u * (r * std::sin(an)); d = d * f.focus - l; o = o + l; } d = norm(d);
          RTCRayHit h; auto trace = [&](V o, V d, float tn) { h.ray.org_x = o.x; h.ray.org_y = o.y; h.ray.org_z = o.z; h.ray.dir_x = d.x; h.ray.dir_y = d.y; h.ray.dir_z = d.z; h.ray.tnear = tn; h.ray.tfar = 1e6; h.ray.time = 0; h.ray.mask = -1; h.ray.flags = 0; h.hit.geomID = RTC_INVALID_GEOMETRY_ID; rtcIntersect1(sc, &h); return h.hit.geomID != RTC_INVALID_GEOMETRY_ID; };
          bool hit = trace(o, d, 1e-4f); float t = hit ? h.ray.tfar : 1e6; V n, al; float em = 0, kd = 5; bool fl2 = false;
          if (f.mode < 2 && d.z < 0) { float tf = -o.z / d.z; if (tf < t) { t = tf; hit = true; fl2 = true; } }
          if (!hit) { V k = f.mode == 2 ? sky(d, f, true) : V{.5f, .45f, .4f}; cs += k; as += V{.5f, .5f, .5f}; continue; }
          V p = o + d * t; if (fl2) { floorMat(p, f.mode, al, n, t); } else { n = norm({h.hit.Ng_x, h.hit.Ng_y, h.hit.Ng_z}); baseCol(h, al, em, kd); if (dot(n, d) > 0) n = n * -1;
            if (h.hit.geomID == 0) { const float* q = &f.smooth.v[f.smooth.idx[h.hit.primID] * 4]; V T = norm(V{q[8] - q[4], q[9] - q[5], q[10] - q[6]}), a0 = norm(cross(T, {.21f, .13f, .97f})), b0 = cross(T, a0); float an = std::atan2(dot(n, b0), dot(n, a0)), l = (h.hit.primID + h.hit.u) * .11f; auto F = [&](float a) { return vn(std::cos(a) * 9 + 20, std::sin(a) * 9 + 20, l) * .6f + vn(std::cos(a) * 21 + 40, std::sin(a) * 21 + 40, l * 1.7f) * .4f; }; float f0 = F(an), f1 = F(an + .05f); n = norm(n + cross(T, n) * ((f0 - f1) * 5.f)); al = al * (.55f + .9f * f0); } }
          cv += 1; float eps = std::max(2e-4f, t * 2e-4f); V po = p + n * eps;
          float a1 = rng() * 2 * PI, zc = std::sqrt(rng()), sr = f.mode == 2 ? .05f : .045f; V sd = norm(f.sun + V{rng() - .5f, rng() - .5f, rng() - .5f} * (2 * sr)); float nl = dot(n, sd), wrap = kd < 3 ? .22f : 0; nl = std::max(0.f, (nl + wrap) / (1 + wrap)); V L;
          if (nl > 0) { RTCRay r; r.org_x = po.x; r.org_y = po.y; r.org_z = po.z; r.dir_x = sd.x; r.dir_y = sd.y; r.dir_z = sd.z; r.tnear = eps; r.tfar = 1e6; r.time = 0; r.mask = -1; r.flags = 0; rtcOccluded1(sc, &r); if (r.tfar > 0) { L = f.sunc * nl; if (f.mode < 2) L = L * gobo(p, f.sun, f.mode, f.t); } }
          V ta = norm(std::fabs(n.x) > .5f ? cross(n, {0, 1, 0}) : cross(n, {1, 0, 0})), tb = cross(n, ta); float rs = std::sqrt(1 - zc * zc); V ad = ta * (rs * std::cos(a1)) + tb * (rs * std::sin(a1)) + n * zc; float vz = dot(n, d) * -1;
          RTCRayHit keep = h; V amb; if (trace(po, ad, eps) && (f.mode < 2 || h.ray.tfar < 6)) { V a2; float e2, k2; baseCol(h, a2, e2, k2); amb = a2 * f.amb * .55f + a2 * e2; } else if (f.mode < 2 && ad.z < 0) { amb = V{.8f, .62f, .45f} * f.amb * .5f; } else amb = f.mode == 2 ? f.amb * (.65f + .35f * ad.z) + mix(V{.5f, .26f, .12f}, V{.02f, .03f, .06f}, f.night) * std::max(0.f, -ad.z + .3f) : f.amb * (.55f + .75f * std::max(0.f, dot(ad, norm({-.6f, .3f, .7f})))); (void)keep;
          V c2 = al * (L + amb); if (kd < 3) c2 += (al * .6f + V{.12f, .12f, .12f}) * (L + amb) * (.30f * std::pow(1 - clamp(vz), 3.f)); if (kd == 5 && f.mode == 1) { V hv = norm(sd - d); c2 += L * (.10f * std::pow(std::max(0.f, dot(n, hv)), 60.f)); } c2 += al * em;
          if (f.mode == 2) { float fg = 1 - std::exp(-std::max(0.f, t - 16) / 150); c2 = mix(c2, sky(norm(V{d.x, d.y, .02f}), f), fg); }
          float mx = std::max(c2.x, std::max(c2.y, c2.z)); if (mx > 9) c2 = c2 * (9 / mx); cs += c2; as += V{clamp(al.x), clamp(al.y), clamp(al.z)}; ns += n;
        }
        int i = y * W + x; float k = 1.f / spp; C[i] = cs * k; A[i] = as * k; Nn[i] = ns * k; cov[i] = cv * k;
      }
    });
    oidnExecuteFilter(fl); const char* er; if (oidnGetDeviceError(od, &er) != OIDN_ERROR_NONE) puts(er);
    if (f.mode == 2) {
      int w = W / 2, h = H / 2; vector<V> cc(w * h); vector<float> ct(w * h);
      par(h, [&](int y) { Rng rng{hashu(fr * 31 + y * 131 + 5)}; for (int x = 0; x < w; x++) { V c; float T = 0; for (int s = 0; s < 3; s++) { V d = norm(c0.f + c0.r * (((x + (s + .5f) / 3) / w * 2 - 1) * tx) + c0.u * ((1 - (y + rng()) / h * 2) * ty)); RTCRay r; r.org_x = c0.e.x; r.org_y = c0.e.y; r.org_z = c0.e.z; r.dir_x = d.x; r.dir_y = d.y; r.dir_z = d.z; r.tnear = 0; r.tfar = 1e6; r.time = 0; r.mask = -1; r.flags = 0; RTCRayHit q; q.ray = r; q.hit.geomID = RTC_INVALID_GEOMETRY_ID; rtcIntersect1(sc, &q); V c1; float t1; cloudMarch(c0.e, d, q.ray.tfar, f, rng, c1, t1); c += c1; T += t1; } cc[y * w + x] = c * (1 / 3.f); ct[y * w + x] = T / 3; } });
      par(H, [&](int y) { for (int x = 0; x < W; x++) { float fx = clamp((x + .5f) / 2 - .5f, 0, w - 1.001f), fy = clamp((y + .5f) / 2 - .5f, 0, h - 1.001f); int i = fx, j = fy; fx -= i; fy -= j; int o = j * w + i; V c = mix(mix(cc[o], cc[o + 1], fx), mix(cc[o + w], cc[o + w + 1], fx), fy); float T = mix(mix(ct[o], ct[o + 1], fx), mix(ct[o + w], ct[o + w + 1], fx), fy); int k = y * W + x;
        V d = norm(c0.f + c0.r * (((x + .5f) / W * 2 - 1) * tx) + c0.u * ((1 - (y + .5f) / H * 2) * ty)); float bg = 1 - cov[k];
        if (bg > .01f && d.z > .1f) { float q = 95; V g = d * q; V cl{std::floor(g.x), std::floor(g.y), std::floor(g.z)}; uint32_t hh = hashu(int(cl.x) * 73856093 ^ int(cl.y) * 19349663 ^ int(cl.z) * 83492791); if (hh % 100 < 9) { V sp = cl + V{.3f + .4f * h1(hh), .3f + .4f * h1(hh + 1), .3f + .4f * h1(hh + 2)}; float r = len(norm(sp) - d) * 1920 / (2 * ty) * scl; float sz = .8f + 1.3f * std::pow(h1(hh + 3), 6.f), tw = .7f + .3f * std::sin(f.t * 4 + hh % 100); O[k] += V{.9f, .95f, 1.1f} * (std::exp(-r * r / (sz * sz)) * tw * bg * mix(ss(.35f, .7f, d.z) * .7f, ss(.1f, .3f, d.z) * 1.5f, f.night)); } }
        O[k] = O[k] * T + c; O[k] = mix(O[k], V{1.5f, 1.1f, .92f}, f.burst * f.burst); } });
    }
    // bloom at quarter size, then film curve, vignette and grain
    int w = W / 4, h = H / 4; vector<V> bl(w * h), tmp(w * h); for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { V s; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) { V c = O[(y * 4 + j) * W + x * 4 + i]; float l = std::max(c.x, std::max(c.y, c.z)); s += c * (std::max(0.f, l - .95f) / std::max(l, 1e-3f)); } bl[y * w + x] = s * (1 / 16.f); }
    int R = int(26 * scl) + 1; vector<float> gk(2 * R + 1); float gs = 0; for (int i = -R; i <= R; i++) gs += gk[i + R] = std::exp(-i * i * 4.5f / (R * R)); for (auto& g : gk) g /= gs;
    par(h, [&](int y) { for (int x = 0; x < w; x++) { V s; for (int i = -R; i <= R; i++) s += bl[y * w + (int)clamp(x + i, 0, w - 1)] * gk[i + R]; tmp[y * w + x] = s; } }); par(h, [&](int y) { for (int x = 0; x < w; x++) { V s; for (int i = -R; i <= R; i++) s += tmp[(int)clamp(y + i, 0, h - 1) * w + x] * gk[i + R]; bl[y * w + x] = s; } });
    vector<uint8_t> o8(N * 3); par(H, [&](int y) { Rng rng{hashu(fr * 77 + y)}; for (int x = 0; x < W; x++) {
      float fx = clamp((x + .5f) / 4 - .5f, 0, w - 1.001f), fy = clamp((y + .5f) / 4 - .5f, 0, h - 1.001f); int i = fx, j = fy; fx -= i; fy -= j; int q = j * w + i; V g = mix(mix(bl[q], bl[q + 1], fx), mix(bl[q + w], bl[q + w + 1], fx), fy);
      V c = O[y * W + x] + g * .45f; float vx = (x + .5f) / W - .5f, vy = (y + .5f) / H - .5f; c = c * ((1 - .55f * (vx * vx + vy * vy)) * .80f); float gr = (rng() + rng() - 1) * .012f;
      auto tm = [&](float v) { v = std::max(0.f, v); v = v * (2.51f * v + .03f) / (v * (2.43f * v + .59f) + .14f); return clamp(std::pow(clamp(v), 1 / 2.2f) + gr) * 255 + .5f; }; float l = dot(c, {.3f, .55f, .15f}); c = mix(V{l, l, l}, c, 1.06f); uint8_t* o = &o8[(y * W + x) * 3]; o[0] = tm(c.x); o[1] = tm(c.y); o[2] = tm(c.z); } });
    std::string tn = std::string(fn) + ".tmp"; FILE* e = fopen(tn.c_str(), "wb"); fprintf(e, "P6\n%d %d\n255\n", W, H); fwrite(o8.data(), 1, o8.size(), e); fclose(e); rename(tn.c_str(), fn); rtcReleaseScene(sc); printf("%d\n", fr); fflush(stdout);
  }
}

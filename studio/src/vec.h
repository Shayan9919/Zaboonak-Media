// Small vector maths used by the whole renderer.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

constexpr float PI = 3.14159265358979f;

struct V2 { float x = 0, y = 0; };
inline V2 operator+(V2 a, V2 b) { return {a.x + b.x, a.y + b.y}; }
inline V2 operator-(V2 a, V2 b) { return {a.x - b.x, a.y - b.y}; }
inline V2 operator*(V2 a, float s) { return {a.x * s, a.y * s}; }

struct V3 { float x = 0, y = 0, z = 0; };
inline V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V3 operator-(V3 a) { return {-a.x, -a.y, -a.z}; }
inline V3 operator*(V3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
inline V3 operator*(V3 a, V3 b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
inline V3& operator+=(V3& a, V3 b) { return a = a + b; }
inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline V3 normalize(V3 a) { float l = std::sqrt(dot(a, a)); return l > 0 ? a * (1 / l) : V3{0, 0, 1}; }
inline V3 reflect(V3 d, V3 n) { return d - n * (2 * dot(d, n)); }
inline V3 mix(V3 a, V3 b, float k) { return a * (1 - k) + b * k; }

inline float clamp01(float x) { return std::min(1.f, std::max(0.f, x)); }
inline float mix(float a, float b, float k) { return a + (b - a) * k; }
inline float smooth(float a, float b, float x) { x = clamp01((x - a) / (b - a)); return x * x * (3 - 2 * x); }

// Orthonormal frame around n.
inline void basis(V3 n, V3& t, V3& b) {
  float s = n.z >= 0 ? 1.f : -1.f, a = -1 / (s + n.z), c = n.x * n.y * a;
  t = {1 + s * n.x * n.x * a, s * c, -s * n.x};
  b = {c, s + n.y * n.y * a, -n.y};
}

// Affine transform: columns x, y, z and a position.
struct Xf {
  V3 x{1, 0, 0}, y{0, 1, 0}, z{0, 0, 1}, p;
  V3 vec(V3 v) const { return x * v.x + y * v.y + z * v.z; }
  V3 point(V3 v) const { return vec(v) + p; }
  // Direction of a surface normal under this transform (inverse transpose, up to scale).
  V3 normal(V3 n) const { return normalize(cross(y, z) * n.x + cross(z, x) * n.y + cross(x, y) * n.z); }
};
inline Xf operator*(const Xf& a, const Xf& b) { return {a.vec(b.x), a.vec(b.y), a.vec(b.z), a.point(b.p)}; }
inline Xf move(V3 p) { Xf m; m.p = p; return m; }
inline Xf scale(float x, float y, float z) { return {{x, 0, 0}, {0, y, 0}, {0, 0, z}, {}}; }
inline Xf scale(float s) { return scale(s, s, s); }
inline Xf rotX(float a) { float c = std::cos(a), s = std::sin(a); return {{1, 0, 0}, {0, c, s}, {0, -s, c}, {}}; }
inline Xf rotY(float a) { float c = std::cos(a), s = std::sin(a); return {{c, 0, -s}, {0, 1, 0}, {s, 0, c}, {}}; }
inline Xf rotZ(float a) { float c = std::cos(a), s = std::sin(a); return {{c, s, 0}, {-s, c, 0}, {0, 0, 1}, {}}; }

// 0xRRGGBB (sRGB) to linear light.
inline V3 rgb(uint32_t h) {
  auto f = [](float c) { c /= 255; return c <= .04045f ? c / 12.92f : std::pow((c + .055f) / 1.055f, 2.4f); };
  return {f(float(h >> 16 & 255)), f(float(h >> 8 & 255)), f(float(h & 255))};
}

// Easing
inline float easeOut(float k) { k = clamp01(k); return 1 - (1 - k) * (1 - k) * (1 - k); }
inline float easeIn(float k) { k = clamp01(k); return k * k * k; }
inline float easeInOut(float k) { k = clamp01(k); return k < .5f ? 4 * k * k * k : 1 - std::pow(-2 * k + 2, 3.f) / 2; }
// Overshoots a little and settles; k is seconds since the start, d roughly how long it takes.
inline float spring(float k, float d = .6f) { return k <= 0 ? 0 : 1 - std::exp(-6.5f * k / d) * std::cos(8.5f * k / d); }

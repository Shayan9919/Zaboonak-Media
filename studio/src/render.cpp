#include "render.h"

#include <OpenImageDenoise/oidn.hpp>
#include <embree4/rtcore.h>
#include <pmmintrin.h>
#include <xmmintrin.h>

#include <array>
#include <stdexcept>
#include <string>

namespace {
constexpr int SLICES = 16;       // moments sampled inside one shutter interval
constexpr float FLOOR_FRONT = 30, WALL_Z = -7, CURVE = 5, WALL_TOP = 40, HALF_W = 45;

// Two large softboxes, far enough away to be directions with a soft edge.
struct Softbox { V3 dir, t, b; float spread; V3 irradiance; };
Softbox softbox(V3 d, float spread, V3 e) { Softbox s{normalize(d), {}, {}, spread, e}; basis(s.dir, s.t, s.b); return s; }
const Softbox LIGHTS[2] = {
  softbox({-.55f, 1.05f, 1.12f}, .20f, V3{1.95f, 1.88f, 1.78f}),    // key: warm, upper left
  softbox({.95f, .55f, .75f}, .34f, V3{.52f, .57f, .64f}),         // fill: cool, right
};

V3 sky(V3 d) { return mix(V3{.40f, .40f, .42f}, V3{.60f, .61f, .63f}, clamp01(d.y * .5f + .5f)); }

// What a glossy surface mirrors: the sky plus the softboxes as bright rounded panels.
V3 skyWithLights(V3 d) {
  V3 c = sky(d);
  for (auto& l : LIGHTS) {
    float z = dot(d, l.dir);
    if (z <= 0) continue;
    float x = std::abs(dot(d, l.t) / z) / (l.spread * 1.5f), y = std::abs(dot(d, l.b) / z) / (l.spread * 1.1f);
    float r = std::pow(std::pow(x, 6.f) + std::pow(y, 6.f), 1 / 6.f);
    c += l.irradiance * (4.2f * (1 - smooth(.82f, 1.05f, r)));
  }
  return c;
}

uint32_t hash(uint32_t x) { x ^= x >> 16; x *= 0x7feb352d; x ^= x >> 15; x *= 0x846ca68b; return x ^ x >> 16; }

// Low-discrepancy samples, shifted per pixel. The same every frame, so still parts of the picture stay still.
struct Sampler {
  uint32_t pixel, index; int dim = 0;
  V2 next() {
    uint32_t a = hash(pixel + 0x9e3779b9u * ++dim), b = hash(a + 0x51ed270bu);
    auto fr = [&](uint32_t s, uint32_t step) { return (s + index * step) * 0x1p-32f * .9999999f; };
    return {fr(a, 3242174889u), fr(b, 2447445414u)};        // the R2 sequence
  }
};

V3 cosineDir(V3 n, V2 u) {
  V3 t, b; basis(n, t, b);
  float r = std::sqrt(u.x), a = 2 * PI * u.y;
  return normalize(t * (r * std::cos(a)) + b * (r * std::sin(a)) + n * std::sqrt(std::max(0.f, 1 - u.x)));
}
V3 ggxHalf(V3 n, float rough, V2 u) {
  float a = rough * rough, c = std::sqrt((1 - u.x) / (1 + (a * a - 1) * u.x)), s = std::sqrt(std::max(0.f, 1 - c * c));
  V3 t, b; basis(n, t, b);
  return t * (s * std::cos(2 * PI * u.y)) + b * (s * std::sin(2 * PI * u.y)) + n * c;
}
}  // namespace

struct Renderer::Impl {
  struct Geo { Mesh m; RTCScene scene; };
  RTCDevice dev;
  oidn::DeviceRef oidnDev;
  std::vector<Image> pictures;
  std::vector<Geo> geo;       // geo[0] is the backdrop

  RTCScene build(const Mesh& m) {
    RTCScene s = rtcNewScene(dev);
    rtcSetSceneBuildQuality(s, RTC_BUILD_QUALITY_HIGH);
    RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
    auto* v = (V3*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, sizeof(V3), m.pos.size());
    auto* i = (Mesh::Tri*)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, sizeof(Mesh::Tri), m.tri.size());
    std::copy(m.pos.begin(), m.pos.end(), v);
    std::copy(m.tri.begin(), m.tri.end(), i);
    rtcCommitGeometry(g);
    rtcAttachGeometry(s, g);
    rtcReleaseGeometry(g);
    rtcCommitScene(s);
    return s;
  }

  struct Slice { World world; RTCScene scene; V3 eye, right, up, fwd; float focus, tanH; };

  Slice slice(World w) {
    Slice s{std::move(w), rtcNewScene(dev), {}, {}, {}, {}, 0, 0};
    s.world.objects.insert(s.world.objects.begin(), Object{0, {}, {}, 1});
    for (auto& o : s.world.objects) {
      RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_INSTANCE);
      rtcSetGeometryInstancedScene(g, geo[o.mesh].scene);
      rtcSetGeometryTransform(g, 0, RTC_FORMAT_FLOAT3X4_COLUMN_MAJOR, &o.xf);
      rtcCommitGeometry(g);
      rtcAttachGeometry(s.scene, g);
      rtcReleaseGeometry(g);
    }
    rtcCommitScene(s.scene);
    const Camera& c = s.world.cam;
    s.eye = c.eye;
    s.fwd = normalize(c.target - c.eye);
    V3 r = normalize(cross(s.fwd, {0, 1, 0})), u = cross(r, s.fwd);
    s.right = r * std::cos(c.roll) + u * std::sin(c.roll);
    s.up = u * std::cos(c.roll) - r * std::sin(c.roll);
    float dist = std::sqrt(dot(c.target - c.eye, c.target - c.eye));
    s.focus = c.focus > 0 ? c.focus : dist;
    s.tanH = c.height / 2 / dist;
    return s;
  }

  struct Hit { bool ok; V3 p, n, ng, color; float rough; bool set; float glow; };

  static V3 sample(const Image& im, float u, float v) {
    float x = clamp01(u) * (im.w - 1), y = clamp01(v) * (im.h - 1);
    int i = std::min(int(x), im.w - 2), j = std::min(int(y), im.h - 2);
    const V3* p = &im.px[size_t(j) * im.w + i];
    return mix(mix(p[0], p[1], x - i), mix(p[im.w], p[im.w + 1], x - i), y - j);
  }

  Hit trace(const Slice& s, V3 o, V3 d) const {
    RTCRayHit q;
    q.ray = {o.x, o.y, o.z, 1e-3f, d.x, d.y, d.z, 0, 1e9f, ~0u, 0, 0};
    q.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    q.hit.instID[0] = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(s.scene, &q);
    if (q.hit.geomID == RTC_INVALID_GEOMETRY_ID) return {};
    const Object& ob = s.world.objects[q.hit.instID[0]];
    const Mesh& m = geo[ob.mesh].m;
    auto t = m.tri[q.hit.primID];
    float u = q.hit.u, v = q.hit.v;
    Hit h{true, o + d * q.ray.tfar, ob.xf.normal(m.nrm[t.a] * (1 - u - v) + m.nrm[t.b] * u + m.nrm[t.c] * v), {}, ob.color, ob.rough, false, ob.glow};
    h.ng = ob.xf.normal({q.hit.Ng_x, q.hit.Ng_y, q.hit.Ng_z});
    if (dot(h.ng, d) > 0) h.ng = -h.ng;
    if (dot(h.n, h.ng) < 0) h.n = -h.n;
    if (dot(h.n, d) > -.02f) h.n = normalize(h.n - d * (dot(h.n, d) + .02f));
    if (ob.picture >= 0 && q.hit.Ng_z / std::sqrt(q.hit.Ng_x * q.hit.Ng_x + q.hit.Ng_y * q.hit.Ng_y + q.hit.Ng_z * q.hit.Ng_z) > .8f) {
      V3 at = m.pos[t.a] * (1 - u - v) + m.pos[t.b] * u + m.pos[t.c] * v;
      h.color = sample(pictures[ob.picture], at.x / ob.pictureSize.x + .5f, .5f - at.y / ob.pictureSize.y);
    }
    if (q.hit.instID[0] == 0) {
      const Backdrop& b = s.world.set;
      V3 r = h.p - b.from;
      float dist = std::sqrt(r.x * r.x + r.y * r.y + r.z * r.z);
      h.color = mix(b.next, b.color, b.radius <= 0 ? 1.f : smooth(-.05f, .05f, dist - b.radius));
      h.set = true;
    }
    return h;
  }
  bool shadowed(const Slice& s, V3 o, V3 d) const {
    RTCRay r{o.x, o.y, o.z, 1e-3f, d.x, d.y, d.z, 0, 1e9f, ~0u, 0, 0};
    rtcOccluded1(s.scene, &r);
    return r.tfar < 0;
  }

  V3 direct(const Slice& s, const Hit& h, V3 o, Sampler& rnd, int light) const {
    const Softbox& l = LIGHTS[light];
    V2 u = rnd.next();
    float a = (u.x * 2 - 1) * l.spread * 1.5f, b = (u.y * 2 - 1) * l.spread * 1.1f;
    V3 d = normalize(l.dir + l.t * a + l.b * b);
    float c = dot(h.n, d);
    if (c <= 0 || dot(h.ng, d) <= 0 || shadowed(s, o, d)) return {};
    return l.irradiance * (c / PI);
  }

  // Light leaving a point that was reached by a bounce (one more light sample, then an average of the room).
  V3 bounce(const Slice& s, V3 o, V3 d, Sampler& rnd, bool mirror) const {
    Hit h = trace(s, o, d);
    if (!h.ok) return mirror ? skyWithLights(d) : sky(d);
    V3 p = h.p + h.ng * 2e-3f;
    V3 e = direct(s, h, p, rnd, 0) + LIGHTS[1].irradiance * (.5f * std::max(0.f, dot(h.n, LIGHTS[1].dir)) / PI);
    float open = .55f + .45f * smooth(0, 1.6f, h.p.y);
    return h.color * (e + sky(h.n) * (.72f * open) + V3{1, 1, 1} * h.glow);
  }

  V3 shade(const Slice& s, const Hit& h, V3 d, Sampler& rnd) const {
    V3 o = h.p + h.ng * 2e-3f;
    V3 e = direct(s, h, o, rnd, 0) + direct(s, h, o, rnd, 1);
    V3 g = cosineDir(h.n, rnd.next());
    if (dot(g, h.ng) > 0) e += bounce(s, o, g, rnd, false);
    V3 c = h.color * (e + V3{1, 1, 1} * h.glow);
    if (h.set) return c;
    V3 m = ggxHalf(h.n, h.rough, rnd.next()), r = reflect(d, m);
    if (dot(r, h.ng) <= 0) r = reflect(d, h.n);
    float f = .045f + .955f * std::pow(1 - clamp01(-dot(d, m)), 5.f);
    f *= 1 - .35f * h.rough;
    V3 spec = dot(r, h.ng) > 0 ? bounce(s, o, r, rnd, true) : V3{};
    return c * (1 - f) + spec * f;
  }

  ~Impl() { for (auto& g : geo) rtcReleaseScene(g.scene); rtcReleaseDevice(dev); }
};

static Mesh backdropMesh() {
  Mesh m;
  std::vector<std::pair<V2, V2>> prof;      // (z, y) and its normal
  prof.push_back({{FLOOR_FRONT, 0}, {0, 1}});
  for (int i = 0; i <= 64; i++) {
    float a = i / 64.f * PI / 2;
    prof.push_back({{WALL_Z + CURVE - CURVE * std::sin(a), CURVE - CURVE * std::cos(a)}, {std::sin(a), std::cos(a)}});
  }
  prof.push_back({{WALL_Z, WALL_TOP}, {1, 0}});
  for (auto& [p, n] : prof) for (float x : {-HALF_W, HALF_W}) { m.pos.push_back({x, p.y, p.x}); m.nrm.push_back({0, n.y, n.x}); }
  for (uint32_t i = 0; i + 3 < m.pos.size(); i += 2) { m.tri.push_back({i, i + 1, i + 2}); m.tri.push_back({i + 1, i + 3, i + 2}); }
  return m;
}

Renderer::Renderer() : d(new Impl) {
  d->dev = rtcNewDevice(nullptr);
  if (!d->dev) throw std::runtime_error("Embree failed to start");
  d->oidnDev = oidn::newDevice(oidn::DeviceType::CPU);
  d->oidnDev.commit();
  add(backdropMesh());
}
Renderer::~Renderer() = default;

int Renderer::add(const Mesh& m) {
  d->geo.push_back({m, d->build(m)});
  return int(d->geo.size()) - 1;
}

int Renderer::addPicture(int w, int h, std::vector<V3> linear) {
  Image im(w, h);
  im.px = std::move(linear);
  d->pictures.push_back(std::move(im));
  return int(d->pictures.size()) - 1;
}

Image Renderer::render(const std::function<World(double)>& world, double t, double shutter, int w, int h, int spp) {
  std::vector<Impl::Slice> slices;
  for (int i = 0; i < SLICES; i++) slices.push_back(d->slice(world(t + shutter * ((i + .5) / SLICES - .5))));
  Image out(w, h), alb(w, h), nrm(w, h);
#pragma omp parallel
  {
    _MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON);
    _MM_SET_DENORMALS_ZERO_MODE(_MM_DENORMALS_ZERO_ON);
#pragma omp for schedule(dynamic, 4)
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
      uint32_t px = hash(uint32_t(y) * 65536u + x);
      V3 c{}, a{}, n{};
      for (int i = 0; i < spp; i++) {
        const auto& s = slices[(px + i * (SLICES / std::min(spp, SLICES)) + i / SLICES) % SLICES];
        Sampler rnd{px, uint32_t(i)};
        V2 j = rnd.next(), l = rnd.next();
        float sx = (2 * (x + j.x) / w - 1) * s.tanH * w / h, sy = (1 - 2 * (y + j.y) / h) * s.tanH;
        V3 dir = s.fwd + s.right * sx + s.up * sy, focus = s.eye + dir * s.focus;
        float lr = s.world.cam.aperture * std::sqrt(l.x), la = 2 * PI * l.y;
        V3 eye = s.eye + s.right * (lr * std::cos(la)) + s.up * (lr * std::sin(la));
        dir = normalize(focus - eye);
        auto hit = d->trace(s, eye, dir);
        if (!hit.ok) { c += sky(dir); a += V3{1, 1, 1}; continue; }
        V3 v = d->shade(s, hit, dir, rnd);
        c += {std::min(v.x, 6.f), std::min(v.y, 6.f), std::min(v.z, 6.f)};
        a += hit.color;
        n += hit.n;
      }
      size_t k = size_t(y) * w + x;
      out.px[k] = c * (1.f / spp);
      alb.px[k] = a * (1.f / spp);
      nrm.px[k] = n * (1.f / spp);
    }
  }
  for (auto& s : slices) rtcReleaseScene(s.scene);

  // The denoiser reads and writes its own buffers.
  size_t bytes = out.px.size() * sizeof(V3);
  auto buffer = [&](const Image& im) { auto b = d->oidnDev.newBuffer(bytes); b.write(0, bytes, im.px.data()); return b; };
  auto bc = buffer(out), ba = buffer(alb), bn = buffer(nrm);
  auto f = d->oidnDev.newFilter("RT");
  f.setImage("color", bc, oidn::Format::Float3, w, h);
  f.setImage("albedo", ba, oidn::Format::Float3, w, h);
  f.setImage("normal", bn, oidn::Format::Float3, w, h);
  f.setImage("output", bc, oidn::Format::Float3, w, h);
  f.set("hdr", true);
  f.commit();
  f.execute();
  const char* msg;
  if (d->oidnDev.getError(msg) != oidn::Error::None) throw std::runtime_error(std::string("denoiser: ") + msg);
  bc.read(0, bytes, out.px.data());
  return out;
}

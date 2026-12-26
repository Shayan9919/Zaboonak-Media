// What every paper film shares: voices and times, folded things, furniture, the paper signs, the final grade and the frame loop.
#pragma once
#include "people.h"
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <thread>
Tex TEX; Lut LIN;
struct Voice { float at = 0, dur = 0; vector<float> env; };
std::map<string, float> K; std::map<string, Voice> V; std::map<string, cairo_surface_t*> CAP;
constexpr float RW = 1080, RH = 1840;
struct Cam { float x, y, z; };

float talk(const char* n, float t) { auto& v = V[n]; float x = t - v.at; if (x < 0 || x > v.dur) return 0; int i = min((int)(x * 30), (int)v.env.size() - 1); return clampf(v.env[i] * 1.5f) * (.72f + .28f * std::sin(x * 23)); }
bool on(const char* n, float t) { auto& v = V[n]; return t > v.at - .05f && t < v.at + v.dur; }
float blink(float t, int s) { float p = std::fmod(t + hash(s) * 5, 3.1f + hash(s + 7)); return p < .17f ? 1 : 0; }
float sway(float t, int s, float f = .5f) { return std::sin(t * f * 2 * PI + hash(s) * 9); }

struct Room { Frame& F; Cam c; float t, ox, oy;  // draws in room units; d = how far in front of the back wall (0..1)
  M l(float d) const { float z = c.z, k = 1 + max(0.f, z - 1) * .22f * d, cx = ox + 540, cy = oy + 920; float px = (cx - c.x) * .10f * d * min(1.f, z), py = (cy - c.y) * .05f * d * min(1.f, z);
    return M{z, 0, 0, z, W / 2 - c.x * z, H / 2 - c.y * z} * at(cx + px, cy + py, k) * at(-540, -920); }
  V2 s(float x, float y, float d = .5f) const { return l(d)({x, y}); } };

// ---- folded things
void star(Frame& F, M m, C c, float h = 8) { Sheet s(m); Path o; for (int i = 0; i < 10; i++) { float r = i % 2 ? 20 : 48, a = -PI / 2 + i * PI / 5; i ? o.l(std::cos(a) * r, std::sin(a) * r) : o.m(std::cos(a) * r, std::sin(a) * r); } o.z(); s.fill(o, c);
  for (int i = 0; i < 10; i++) { float a = -PI / 2 + i * PI / 5, b = a + PI / 5, r = i % 2 ? 20 : 48, q = i % 2 ? 48 : 20; s.fold(poly({{0, 0}, {std::cos(a) * r, std::sin(a) * r}, {std::cos(b) * q, std::sin(b) * q}}), i % 2 ? -.20f : .16f); } lay(F, s, h); }
void heartFolds(Frame& F, M m, C c, float h, float alpha = 1) { Sheet s(m); s.alpha = alpha; V2 A{0, -62}, B{44, -118}, Cc{104, -122}, D{150, -70}, E{146, 0}, G{84, 88}, T{0, 164}, I{66, -34};
  Path o = poly({A, B, Cc, D, E, G, T, {-G.x, G.y}, {-E.x, E.y}, {-D.x, D.y}, {-Cc.x, Cc.y}, {-B.x, B.y}}); s.fill(o, c); float kr[7] = {.08f, .02f, -.10f, -.20f, -.30f, -.24f, -.12f}, kl[7] = {.24f, .32f, .20f, .10f, .0f, -.08f, .06f}; V2 r[8] = {A, B, Cc, D, E, G, T, A};
  for (int i = 0; i < 7; i++) { s.fold(poly({I, r[i], r[i + 1]}), kr[i]); s.fold(poly({{-I.x, I.y}, {-r[i].x, r[i].y}, {-r[i + 1].x, r[i + 1].y}}), kl[i]); } lay(F, s, h); }
void bird(Frame& F, M m, C c, float flap, float h = 10) { Sheet b(m); b.fill(poly({{-70, 6}, {-8, -14}, {52, -40}, {78, -34}, {56, -26}, {18, 22}, {-20, 26}}), c).fold(poly({{-20, 26}, {18, 22}, {56, -26}, {-8, 4}}), -.2f); lay(F, b, h);
  Sheet w(m); w.fill(poly({{-24, 2}, {26, -8}, {-26, -70 * flap}}), light(c, .2f)).fold(poly({{0, -4}, {26, -8}, {-26, -70 * flap}}), -.18f); lay(F, w, h * .7f); }
void tree(Frame& F, M m, C c) { Sheet k(m); k.fill(box(-12, -10, 24, 70), hex(0x6B4430)); lay(F, k, 6); for (int i = 0; i < 3; i++) { float w = 100 - i * 24, y = -i * 74; Sheet s(m); s.fill(poly({{-w, y}, {0, y - 130}, {w, y}}), light(c, i * .05f)).fold(poly({{0, y - 130}, {w, y}, {w * .25f, y}}), -.24f).fold(poly({{-w, y}, {0, y - 130}, {-w * .3f, y}}), .10f); lay(F, s, 9); } }
void plant(Frame& F, M m, C pot, float t) { for (int i = 0; i < 7; i++) { float a = -78 + i * 26 + sway(t, i, .22f) * 2; Sheet s(m * at(0, -60, 1, a)); C c = mix(hex(0x2E8B57), hex(0x7DB64B), hash(i)); s.fill(P("M0,0 C-34,-50 -26,-120 0,-160 C26,-120 34,-50 0,0Z"), c).fold(P("M0,0 C34,-50 26,-120 0,-160Z"), -.18f); lay(F, s, 7); }
  Sheet p(m); p.fill(poly({{-52, -70}, {52, -70}, {38, 30}, {-38, 30}}), pot).fold(poly({{8, -70}, {52, -70}, {38, 30}, {12, 30}}), -.16f); lay(F, p, 9); Sheet r(m); r.fill(box(-60, -86, 120, 26, 4), light(pot, .14f)); lay(F, r, 5); }
void cloud(Frame& F, M m, C c, float h = 14) { Sheet s(m); s.fill(P("M-130,30 C-170,30 -170,-26 -124,-28 C-122,-76 -54,-90 -30,-52 C-6,-96 74,-86 76,-32 C126,-44 156,28 104,30Z"), c); lay(F, s, h); }
void bubble(Frame& F, M m, C c, float a) { Sheet s(m); s.alpha = a; s.fill(P("M-46,0 C-46,-34 -24,-46 0,-46 C24,-46 46,-34 46,0 C46,32 24,42 4,42 L-20,62 L-18,38 C-36,32 -46,20 -46,0Z"), c).fold(P("M0,-46 C24,-46 46,-34 46,0 C46,32 24,42 4,42Z"), -.10f); for (int i = -1; i < 2; i++) s.ink(ell(i * 19.f, -2, 6, 6), {1, 1, 1}); lay(F, s, 12); }
const C YEL = hex(0xF8B010), TEAL = hex(0x12AFBB);
void phone(Frame& F, M m, float t, bool lit, float level) { Sheet st(m); st.fill(poly({{-48, 130}, {48, 130}, {66, 162}, {-66, 162}}), hex(0x8C5A36)); lay(F, st, 8); Sheet b(m); b.fill(box(-78, -150, 156, 296, 26), hex(0x1B2733)); lay(F, b, 12);
  Sheet s(m); s.shadow = false; s.glow = lit ? .45f : .05f; s.fill(box(-68, -140, 136, 276, 18), lit ? hex(0x0F5F6C) : hex(0x26343F)); lay(F, s, 0);
  if (lit) { Sheet g(m); g.glow = .5f; g.fill(P("M-54,-48 C-54,-74 -36,-84 -16,-84 C6,-84 22,-72 22,-48 C22,-24 4,-14 -18,-14 L-36,0 L-36,-18 C-48,-24 -54,-34 -54,-48Z"), TEAL); lay(F, g, 4); Sheet y(m); y.glow = .5f; y.fill(P("M54,-40 C54,-66 36,-76 16,-76 C-6,-76 -22,-64 -22,-40 C-22,-16 -4,-6 18,-6 L36,8 L36,-10 C48,-16 54,-26 54,-40Z"), YEL); lay(F, y, 4);
    for (int i = 0; i < 7; i++) { Sheet w(m); w.glow = .6f; float h = 8 + 62 * level * std::fabs(std::sin(t * 11 + i * 1.9f)); w.fill(box(-52 + i * 16, 74 - h / 2, 9, h, 4), i % 2 ? YEL : hex(0xBFF3F5)); lay(F, w, 2); } } }
// voices travel as little paper bubbles
void voice(Room& r, const char* n, V2 a, V2 b, C c, float d) { auto& v = V[n]; for (int i = 0; i < (int)(v.dur / .55f); i++) { float k = (r.t - v.at - .1f - i * .55f) / 1.05f; if (k <= 0 || k >= 1) continue; float q = smooth(k); V2 p = lerp(a, b, q); p.y -= std::sin(q * PI) * (90 + 30 * hash(i)); p.x += sway(r.t, i) * 6;
    bubble(r.F, r.l(d) * at(p.x, p.y, (.55f + .5f * std::sin(q * PI)) * .92f, sway(r.t, i + 3, .8f) * 8), c, min(clampf(k * 8), clampf((1 - k) * 8))); } }
void wood(Frame& F, M m, float x, float y, float w, float h, C c, float z) { Sheet s(m); s.fill(box(x, y, w, h, 6), c); for (int i = 0; i < h / 34; i++) s.pen(Path().m(x, y + 20 + i * 34).b(x + w * .3f, y + 10 + i * 34 + hash(i) * 16, x + w * .6f, y + 30 + i * 34 - hash(i + 5) * 14, x + w, y + 18 + i * 34), dark(c, .3f), 2.4f, .35f); lay(F, s, z); }
void drawers(Frame& F, M m, float y, C c, C knob) { for (int i = 0; i < 4; i++) { float x = 80 + (i % 2) * 480, yy = y + (i / 2) * 270; Sheet s(m); s.fill(box(x, yy, 440, 230, 12), c).fold(poly({{x, yy}, {x + 440, yy}, {x + 220, yy + 115}}), .12f).fold(poly({{x + 440, yy}, {x + 440, yy + 230}, {x + 220, yy + 115}}), -.12f).fold(poly({{x, yy + 230}, {x + 440, yy + 230}, {x + 220, yy + 115}}), -.06f); lay(F, s, 9); Sheet k(m); k.fill(ell(x + 220, yy + 115, 22, 22), knob); lay(F, k, 10); } }
void window_(Frame& F, M m, float x, float y, float w, float h, C sky, C sky2, C fr, const std::function<void()>& in) { Sheet s(m); s.shadow = false; s.glow = .18f; s.grad(box(x, y, w, h), sky, sky2, y, y + h); lay(F, s, 0); Rect k = F.clip; V2 a = m({x, y}), b = m({x + w, y + h}); F.clip = {max(k.x0, (int)a.x), max(k.y0, (int)a.y), min(k.x1, (int)b.x), min(k.y1, (int)b.y)}; if (F.clip.x1 > F.clip.x0 && F.clip.y1 > F.clip.y0) in(); F.clip = k;
  Sheet f(m); f.evenodd = true; f.fill(box(x - 24, y - 24, w + 48, h + 48, 8).add(box(x, y, w / 2 - 7, h / 2 - 7)).add(box(x + w / 2 + 7, y, w / 2 - 7, h / 2 - 7)).add(box(x, y + h / 2 + 7, w / 2 - 7, h / 2 - 7)).add(box(x + w / 2 + 7, y + h / 2 + 7, w / 2 - 7, h / 2 - 7)), fr); lay(F, f, 12); Sheet l(m); l.fill(box(x - 44, y + h + 20, w + 88, 24, 4), light(fr, .1f)); lay(F, l, 12); }
void lampLight(Room& r, V2 p, float reach, C key, C amb) { V2 q = r.s(p.x, p.y); r.F.lamp = q; r.F.reach = reach * r.c.z; r.F.key = key; r.F.amb = amb; }

// ---- signs, grade and the frame loop
void caption(Frame& F, const string& n, float t, float a, float b) { if (t < a || t > b + .4f || !CAP.count(n)) return; auto s = CAP[n]; float w = cairo_image_surface_get_width(s), h = cairo_image_surface_get_height(s); // a paper sign on two threads
  float i = clampf((t - a) / .7f), o = ease((t - b) / .4f), y = lerp(-420, 0, back(i)) - 640 * o, r = std::sin((t - a) * 5.2f) * 4.5f * std::exp(-(t - a) * 1.7f) + .35f * std::sin(t * 1.3f);
  F.lamp = {380, 60}; F.reach = 1500; F.key = {.92f, .88f, .80f}; F.amb = {.26f, .27f, .30f}; M m = at(540, -60, 1, r) * at(0, 296 + y); for (int g : {-1, 1}) { Sheet l(m); l.stroke(line({{g * w * .32f, -700}, {g * w * .32f, 10}}), hex(0xF4E6C8), 4); lay(F, l, 14); }
  Sheet p(m); p.fill(box(-w / 2, 0, w, h, 30), hex(0xFBF1DD)).fold(box(-w / 2, h * .5f, w, h * .5f, 30), -.03f); p.ops.push_back({box(-w / 2, 0, w, h), {}, 1, 0, true, s, 0, {}, -w / 2, 0}); lay(F, p, 26); for (int g : {-1, 1}) { Sheet k(m); k.fill(ell(g * w * .32f, 16, 8, 8), hex(0xC98B2E)); lay(F, k, 4); } }

// paper grain, a soft vignette and the way to 8-bit
void grade(Frame& F, float t, uint8_t* out) {
  uint32_t s = (uint32_t)(t * 3000) * 2654435761u + 1; for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float* p = &F.px[(y * W + x) * 3]; float dx = (x - 540) / 540.f, dy = (y - 960) / 960.f, v = 1 - .13f * clampf(dx * dx * .6f + dy * dy * .7f - .1f, 0, 1.4f); s ^= s << 13; s ^= s >> 17; s ^= s << 5; float g = ((s & 1023) / 1023.f - .5f);
    for (int j = 0; j < 3; j++) { float q = p[j] * v * 1.02f; q = q < .6f ? q : .6f + .4f * (1 - std::exp(-(q - .6f) / .4f)); q = q <= .0031308f ? q * 12.92f : 1.055f * std::pow(q, 1 / 2.4f) - .055f; out[(y * W + x) * 3 + j] = clampf(q * 255 + .5f + g * 1.6f, 0, 255); } } }

int runFilm(int n, char** a, int signs, void (*render)(float, uint8_t*)) { std::ifstream f(a[1]); string line; while (std::getline(f, line)) { std::istringstream s(line); string k, name; s >> k >> name; if (k == "k") s >> K[name]; else { auto& v = V[name]; s >> v.at >> v.dur; float x; while (s >> x) v.env.push_back(x); } }
  for (int i = 1; i <= signs; i++) { string k = "c" + std::to_string(i), p = string(a[2]) + "/" + k + ".png"; auto s = cairo_image_surface_create_from_png(p.c_str()); if (cairo_surface_status(s) == CAIRO_STATUS_SUCCESS) CAP[k] = s; else { std::fprintf(stderr, "missing %s\n", p.c_str()); return 1; } }
  int from = atoi(a[3]), to = atoi(a[4]), step = n > 5 ? atoi(a[5]) : 1, T = max(1u, std::thread::hardware_concurrency()); vector<int> fr; for (int i = from; i < to; i += step) fr.push_back(i); vector<vector<uint8_t>> buf(T, vector<uint8_t>(W * H * 3));
  for (size_t i = 0; i < fr.size(); i += T) { vector<std::thread> th; size_t m = min((size_t)T, fr.size() - i); for (size_t j = 0; j < m; j++) th.emplace_back([&, j] { render(fr[i + j] / 30.f, buf[j].data()); }); for (auto& x : th) x.join(); for (size_t j = 0; j < m; j++) fwrite(buf[j].data(), 1, buf[j].size(), stdout); if (i % 120 < T) std::fprintf(stderr, "frame %d\n", fr[i]); } return 0; }

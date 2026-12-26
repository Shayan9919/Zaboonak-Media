// What the film borrows from the earlier paper reels: voices and times, the paper phone and the final grade.
#pragma once
#include "family.h"
#include <cstdio>
#include <fstream>
#include <map>
#include <sstream>
#include <thread>
Tex TEX; Lut LIN;
struct Voice { float at = 0, dur = 0; vector<float> env; };
std::map<string, float> K; std::map<string, Voice> V; std::map<string, cairo_surface_t*> CAP;
struct Cam { float x, y, z; };

float talk(const char* n, float t) { auto& v = V[n]; float x = t - v.at; if (x < 0 || x > v.dur) return 0; int i = min((int)(x * 30), (int)v.env.size() - 1); return clampf(v.env[i] * 1.5f) * (.72f + .28f * std::sin(x * 23)); }
float blink(float t, int s) { float p = std::fmod(t + hash(s) * 5, 3.1f + hash(s + 7)); return p < .17f ? 1 : 0; }
float sway(float t, int s, float f = .5f) { return std::sin(t * f * 2 * PI + hash(s) * 9); }
const C YEL = hex(0xF8B010), TEAL = hex(0x12AFBB);
void phone(Frame& F, M m, float t, bool lit, float level) { Sheet st(m); st.fill(poly({{-48, 130}, {48, 130}, {66, 162}, {-66, 162}}), hex(0x8C5A36)); lay(F, st, 8); Sheet b(m); b.fill(box(-78, -150, 156, 296, 26), hex(0x1B2733)); lay(F, b, 12);
  Sheet s(m); s.shadow = false; s.glow = lit ? .45f : .05f; s.fill(box(-68, -140, 136, 276, 18), lit ? hex(0x0F5F6C) : hex(0x26343F)); lay(F, s, 0);
  if (lit) { Sheet g(m); g.glow = .5f; g.fill(P("M-54,-48 C-54,-74 -36,-84 -16,-84 C6,-84 22,-72 22,-48 C22,-24 4,-14 -18,-14 L-36,0 L-36,-18 C-48,-24 -54,-34 -54,-48Z"), TEAL); lay(F, g, 4); Sheet y(m); y.glow = .5f; y.fill(P("M54,-40 C54,-66 36,-76 16,-76 C-6,-76 -22,-64 -22,-40 C-22,-16 -4,-6 18,-6 L36,8 L36,-10 C48,-16 54,-26 54,-40Z"), YEL); lay(F, y, 4);
    for (int i = 0; i < 7; i++) { Sheet w(m); w.glow = .6f; float h = 8 + 62 * level * std::fabs(std::sin(t * 11 + i * 1.9f)); w.fill(box(-52 + i * 16, 74 - h / 2, 9, h, 4), i % 2 ? YEL : hex(0xBFF3F5)); lay(F, w, 2); } } }
// paper grain, a soft vignette and the way to 8-bit
void grade(Frame& F, float t, uint8_t* out) {
  uint32_t s = (uint32_t)(t * 3000) * 2654435761u + 1; for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float* p = &F.px[(y * W + x) * 3]; float dx = (x - 540) / 540.f, dy = (y - 960) / 960.f, v = 1 - .13f * clampf(dx * dx * .6f + dy * dy * .7f - .1f, 0, 1.4f); s ^= s << 13; s ^= s >> 17; s ^= s << 5; float g = ((s & 1023) / 1023.f - .5f);
    for (int j = 0; j < 3; j++) { float q = p[j] * v * 1.02f; q = q < .6f ? q : .6f + .4f * (1 - std::exp(-(q - .6f) / .4f)); q = q <= .0031308f ? q * 12.92f : 1.055f * std::pow(q, 1 / 2.4f) - .055f; out[(y * W + x) * 3 + j] = clampf(q * 255 + .5f + g * 1.6f, 0, 255); } } }


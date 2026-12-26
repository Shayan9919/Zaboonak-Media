// The two families. Each person stands at the base of the neck (0,0), head up, shoulders down, and is built from separate cut pieces.
#pragma once
#include "paper.h"
enum Who { PARI, SON, GIULIA, PAPA, MAMMA };
struct Skin { C skin, hair, top, cuff; };
inline Skin of(Who w) { switch (w) {
  case PARI: return {hex(0xEDBE98), hex(0x7A2E22), hex(0x0F8E99), hex(0xF8B010)};
  case SON: return {hex(0xE4AE83), hex(0x2A1D26), hex(0x2C3E66), hex(0xFBF4E4)};
  case GIULIA: return {hex(0xF1C6A2), hex(0x4A2320), hex(0xF2B02A), hex(0xFFF3DC)};
  case PAPA: return {hex(0xDDA27A), hex(0xB8B2AC), hex(0xFBF1DD), hex(0xE9DCC0)};
  default: return {hex(0xE9B48C), hex(0x221A22), hex(0x2F7D4F), hex(0xFFF3DC)}; } }

// lx, ly: where the face turns. brow: raised (+) or worried (-). mad: brows pulled down. wide: eyes wide open. joy: eyes shut with laughter. yuck: a wavy, disgusted mouth
struct Look { float lx = 0, ly = 0, tilt = 0, blink = 0, brow = 0, mad = 0, wide = 0, joy = 0, smile = .4f, open = 0, yuck = 0, nose = 0, crumple = 0, sweat = 0, gaze = 0, sag = 0; };

// paper that has been scrunched: a net of small facets, each caught by the light differently
inline void crease(Sheet& s, float x0, float y0, float x1, float y1, int n, int seed, float k) { if (k < .02f) return; vector<V2> g((n + 1) * (n + 1)); float dx = (x1 - x0) / n, dy = (y1 - y0) / n;
  for (int j = 0; j <= n; j++) for (int i = 0; i <= n; i++) g[j * (n + 1) + i] = {x0 + dx * (i + (hash(seed + j * 31 + i) - .5f) * .85f), y0 + dy * (j + (hash(seed + 900 + j * 31 + i) - .5f) * .85f)};
  for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { V2 a = g[j * (n + 1) + i], b = g[j * (n + 1) + i + 1], c = g[(j + 1) * (n + 1) + i], d = g[(j + 1) * (n + 1) + i + 1]; int q = seed + 77 + j * 53 + i * 7;
    s.fold(poly({a, b, c}), (hash(q) - .55f) * .75f * k).fold(poly({b, d, c}), (hash(q + 1) - .55f) * .75f * k); s.pen(line({b, c}), {1, .97f, .9f}, 2.2f, .35f * k); if (hash(q + 2) > .5f) s.pen(line({a, b}), {.2f, .08f, .1f}, 2, .28f * k); } }

inline void hand(Frame& F, M m, C skin, float h = 5) { Sheet q(m);
  q.fill(P("M-16,-22 C10,-31 40,-31 62,-20 C75,-12 75,10 62,19 C38,30 8,29 -16,22Z"), skin).fill(P("M2,-16 C6,-42 26,-58 38,-50 C46,-42 36,-28 32,-14Z"), skin)
    .pen(line({{42, -7}, {68, -8}}), dark(skin, .35f), 2.6f, .6f).pen(line({{42, 6}, {67, 6}}), dark(skin, .35f), 2.6f, .6f).fold(P("M-16,4 C10,8 40,10 72,2 C70,14 40,30 -16,24Z"), -.10f); lay(F, q, h); }
// a pointing hand
inline void point(Frame& F, M m, C skin, float h = 5) { Sheet q(m); q.fill(P("M-16,-22 C6,-30 30,-28 46,-20 C54,-8 54,12 44,20 C24,28 4,28 -16,22Z"), skin).fill(box(26, -22, 70, 19, 9), skin).fill(P("M2,-16 C6,-42 26,-54 36,-46 C42,-38 34,-26 30,-14Z"), skin)
    .pen(line({{30, 0}, {50, 0}}), dark(skin, .35f), 2.6f, .6f).pen(line({{28, 10}, {47, 10}}), dark(skin, .35f), 2.6f, .6f); lay(F, q, h); }
enum Hold { OPEN, POINT };
// shoulder, elbow pull, wrist: a sleeve with a cuff and a hand
inline void arm(Frame& F, M m, Who who, V2 a, V2 e, V2 b, float rot = 0, float flip = 1, Hold hold = OPEN, float w = 74, float h = 11) { Skin c = of(who); float d = std::atan2(b.y - e.y, b.x - e.x) * 180 / PI;
  M hm = m * at(b.x, b.y, w / 74) * at(0, 0, 1, d + rot, 1, flip) * at(8, 0); hold == POINT ? point(F, hm, c.skin, h) : hand(F, hm, c.skin, h);
  Sheet s(m); s.fill(limb(a, e, b, w * 1.12f, w * .74f), c.top).fold(limb(a + V2{10, w * .3f}, e + V2{6, w * .30f}, b + V2{0, w * .24f}, w * .5f, w * .3f), -.10f);
  if (who == PAPA) for (int i = 1; i < 9; i++) { float t = i / 9.f, u = 1 - t; V2 p = a * (u * u) + e * (2 * u * t) + b * (t * t), q = (e - a) * u + (b - e) * t; q = q * (1 / max(len(q), 1.f)); s.pen(line({p + V2{-q.y, q.x} * 50, p + V2{q.y, -q.x} * 50}), hex(0x3E6FA8), 7, .75f); }
  lay(F, s, h); Sheet k(m * at(b.x, b.y, w / 74, d)); k.fill(box(-20, -31, 24, 62, 5), c.cuff); lay(F, k, 3); }

inline Path curls(std::initializer_list<V2> v, float r) { Path p; int i = 0; for (auto q : v) { float k = r * (1 + .16f * std::sin(i * 2.3f)); p.add(ell(q.x, q.y, k, k)); i++; } return p; }
inline void boteh(Sheet& s, float x, float y, float k, C a, C b) { Path p; p.m(x, y + 30 * k).b(x - 26 * k, y + 28 * k, x - 24 * k, y - 8 * k, x, y - 16 * k).b(x + 10 * k, y - 22 * k, x + 10 * k, y - 36 * k, x - 4 * k, y - 38 * k).b(x + 26 * k, y - 40 * k, x + 34 * k, y + 28 * k, x, y + 30 * k).z(); s.ink(p, a).ink(ell(x + 2 * k, y + 8 * k, 7 * k, 9 * k), b); }

inline void torso(Frame& F, M m, Who w, Look k, float h = 14) { Skin c = of(w); float wd = w == PAPA ? 1.10f : w == MAMMA ? 1.05f : w == GIULIA ? .90f : w == PARI ? .98f : 1; M q = m * at(0, 0, 1, 0, wd, 1);
  Path b = P("M-46,-6 C-70,34 -132,44 -164,82 C-196,130 -204,300 -210,520 L210,520 C204,300 196,130 164,82 C132,44 70,34 46,-6Z"); Sheet s(q); s.bend = {.14f, 0}; s.fill(b, c.top);
  if (w == PAPA) for (int i = -9; i < 10; i++) s.pen(Path().m(i * 24, -20).b(i * 25, 150, i * 25, 300, i * 25, 520), hex(0x3E6FA8), 7, .75f);
  if (w == PARI) for (int i = 0; i < 16; i++) boteh(s, -165 + (i % 4) * 108 + (i / 4 % 2) * 44, 88 + (i / 4) * 96, .78f, i % 2 ? hex(0xF3C04A) : hex(0xF7E8CF), i % 2 ? hex(0xC8402F) : hex(0x0B6B78));
  if (w == GIULIA) for (int i = 0; i < 24; i++) s.ink(ell(-180 + (i % 6) * 70 + (i / 6 % 2) * 35, 90 + (i / 6) * 74, 11, 11), hex(0xFFF6E3));
  s.fold(P("M0,-10 L46,-6 C70,34 132,44 164,82 C196,130 204,300 210,520 L30,520Z"), -.08f).fold(P("M-150,150 L-96,520 L-140,520Z"), -.10f).fold(P("M150,150 L104,520 L146,520Z"), -.12f); crease(s, -215, -20, 215, 420, 5, 40, k.crumple); lay(F, s, h);
  auto lapels = [&](C l, float spread, float l2) { for (int g : {-1, 1}) { Sheet p(q); float o = g; p.fill(poly({{o * 40, -14}, {o * (spread + 34), 40}, {o * (spread + 8), 84}, {o * (spread + 22), 104}, {o * 6, l2}}), l).fold(poly({{o * 40, -14}, {o * 30, 60}, {o * 6, l2}, {o * 20, 40}}), g > 0 ? -.14f : .22f); crease(p, -110, -20, 110, l2, 4, 60 + g, k.crumple); lay(F, p, 6); } };
  if (w == PARI) { Sheet n(q); n.fill(P("M-50,-10 C-40,70 40,70 50,-10Z"), dark(c.skin, .13f)); lay(F, n, 1); Sheet j(q); for (int i = -5; i < 6; i++) j.fill(ell(i * 11, 50 - i * i * 1.9f, 7.5f, 7.5f), hex(0xF6C64A)); j.fill(poly({{0, 52}, {13, 68}, {0, 86}, {-13, 68}}), hex(0x18A5B0)); lay(F, j, 4); }
  if (w == SON) { Sheet v(q); v.fill(poly({{-46, -12}, {46, -12}, {10, 240}, {-10, 240}}), hex(0xFBF4E4)); crease(v, -46, -12, 46, 240, 3, 71, k.crumple); lay(F, v, 1.5f); lapels(light(c.top, .14f), 50, 250);
    for (int g : {-1, 1}) { Sheet l(q); l.fill(poly({{g * 4.f, 22}, {g * 44.f, -14}, {g * 58.f, 18}, {g * 30.f, 54}}), hex(0xFFFFFF)).fold(poly({{g * 4.f, 22}, {g * 58.f, 18}, {g * 30.f, 54}}), -.08f); lay(F, l, 4); }
    M bt = q * at(0, 34, 1, -4 - 22 * k.crumple); for (int g : {-1, 1}) { Sheet b2(bt); b2.fill(poly({{0, 0}, {g * 46.f, -24}, {g * 46.f, 26}}), hex(0xC8322E)).fold(poly({{0, 0}, {g * 46.f, 2}, {g * 46.f, 26}}), -.2f); lay(F, b2, 5); } Sheet kn(bt); kn.fill(box(-11, -13, 22, 26, 6), hex(0x9E2422)); lay(F, kn, 4); }
  if (w == GIULIA) { Sheet n(q); n.fill(P("M-66,-6 C-60,80 60,80 66,-6Z"), dark(c.skin, .11f)); lay(F, n, 1); Sheet cl(q); cl.stroke(P("M-74,4 C-60,92 60,92 74,4"), hex(0xFFF6E3), 15); lay(F, cl, 5); }
  if (w == PAPA) { for (int g : {-1, 1}) { Sheet v(q); float o = g; v.fill(poly({{o * 58, 20}, {o * 128, 56}, {o * 150, 140}, {o * 170, 520}, {o * 8, 520}, {o * 8, 250}}), hex(0x7A3B2A)).fold(poly({{o * 58, 20}, {o * 80, 180}, {o * 8, 520}, {o * 8, 250}}), g > 0 ? -.14f : .10f); lay(F, v, 6); }
    Sheet nk(q); nk.fill(poly({{-78, 6}, {78, 2}, {92, 150}, {0, 262}, {-90, 156}}), hex(0xFFFBF2)).fold(poly({{0, 4}, {78, 2}, {92, 150}, {0, 262}}), -.07f).ink(ell(-24, 120, 11, 8), hex(0xC8322E), .8f).ink(ell(26, 172, 7, 9), hex(0xC8322E), .7f).pen(poly({{-68, 16}, {68, 12}, {80, 146}, {0, 244}, {-78, 150}}), hex(0xC8322E), 4, .6f); lay(F, nk, 7); }
  if (w == MAMMA) { Sheet n(q); n.fill(P("M-56,-8 C-44,62 44,62 56,-8Z"), dark(c.skin, .13f)); lay(F, n, 1);
    Sheet a(q); a.fill(P("M-92,128 C-40,146 40,146 92,128 L140,520 L-140,520Z"), hex(0xFFF3DC)); for (int i = 0; i < 9; i++) { float x = -84 + (i % 3) * 84, y = 196 + (i / 3) * 96; a.ink(ell(x, y, 23, 20), hex(0xD8392B)).ink(poly({{x - 14, y - 18}, {x, y - 10}, {x + 14, y - 18}, {x + 4, y - 24}, {x, y - 32}, {x - 4, y - 24}}), hex(0x3B8B46)); } a.fold(P("M10,142 C40,144 70,136 92,128 L140,520 L30,520Z"), -.08f); lay(F, a, 5);
    for (int g : {-1, 1}) { Sheet r(q); r.fill(poly({{g * 104.f, 42}, {g * 140.f, 56}, {g * 92.f, 150}, {g * 62.f, 140}}), hex(0xFFF3DC)); lay(F, r, 5); } } }

// the nose that gives him away: a folded paper cone, len units long, pointing where he looks
inline V2 noseTip(Look k) { float d = k.lx >= 0 ? 1 : -1; return {k.lx * 34 + d * (18 + k.nose), 24 + k.ly * 12 + 6 - k.nose * .06f}; }
inline void longNose(Frame& F, M m, Look k, C skin) { float d = k.lx >= 0 ? 1 : -1, L = k.nose, y = 24 + k.ly * 12; int n = 3 + L / 30; Sheet s(m * at(k.lx * 34, y, 1, 0, d, 1)); auto X = [&](float t) { return -12 + (L + 30) * t; }; auto T = [&](float t) { return lerp(-26.f, -9.f - L * .06f, t); }; auto B = [&](float t) { return lerp(22.f, 13.f - L * .06f, t); };
  Path o; o.m(X(0), T(0)); for (int i = 1; i <= n; i++) o.l(X(i / (float)n), T(i / (float)n) + (i < n ? (i % 2 ? 3 : -3) : 0)); o.l(X(1) + 9, (T(1) + B(1)) / 2); for (int i = n; i >= 0; i--) o.l(X(i / (float)n), B(i / (float)n) + (i && i < n ? (i % 2 ? -3 : 3) : 0)); o.z(); s.fill(o, light(skin, .05f));
  for (int i = 0; i < n; i++) { float a = i / (float)n, b = (i + 1) / (float)n; s.fold(poly({{X(a), T(a) - 5}, {X(b), T(b) - 5}, {X(b), B(b) + 5}, {X(a), B(a) + 5}}), i % 2 ? -.17f : .10f); } s.fold(poly({{X(0), (T(0) + B(0)) / 2 + 4}, {X(1) + 9, (T(1) + B(1)) / 2 + 3}, {X(1), B(1) + 6}, {X(0), B(0) + 6}}), -.12f); s.ink(ell(X(1), (T(1) + B(1)) / 2, 17, 15), hex(0xE4573D), .55f); lay(F, s, 11); }

inline M headAt(M base, Look k) { return base * at(0, 0, 1, k.tilt) * at(k.lx * 7, -122 + k.ly * 5); }
inline void head(Frame& F, M base, Who w, Look k) { Skin c = of(w); M n = base * at(0, 6, 1, k.tilt * .5f), m = headAt(base, k); float fx = k.lx * 25, fy = k.ly * 12; C ink = hex(0x35202A), hd = dark(c.hair, .16f);
  // hair behind
  { Sheet s(m);
    if (w == PARI) s.fill(curls({{-92, -64}, {-112, -18}, {-108, 32}, {-92, 72}, {92, -64}, {112, -18}, {108, 32}, {92, 72}, {-56, -110}, {0, -128}, {56, -110}}, 42), hd).fill(ell(0, -20, 96, 104), hd);
    if (w == SON) s.fill(ell(0, -48, 97, 84), hd);
    if (w == GIULIA) s.fill(P("M-110,-40 C-116,-134 -46,-150 0,-148 C52,-150 118,-130 112,-36 C120,40 156,90 132,190 C120,236 80,226 60,196 L-60,196 C-80,226 -124,236 -136,186 C-154,90 -120,40 -110,-40Z"), hd).pen(P("M-108,20 C-128,90 -120,140 -104,196"), light(c.hair, .16f), 5, .7f).pen(P("M110,20 C132,90 124,140 106,196"), light(c.hair, .16f), 5, .5f);
    if (w == PAPA) s.fill(P("M-100,-46 C-124,-40 -126,24 -104,44 L104,44 C126,24 124,-40 100,-46Z"), c.hair).fold(P("M-104,-6 L104,-6 L104,44 L-104,44Z"), -.08f);
    if (w == MAMMA) { Sheet b(m); b.fill(ell(-k.lx * 24, -152, 58, 50), c.hair).pen(P("M-40,-150 C-20,-180 24,-180 40,-150"), light(c.hair, .25f), 5, .6f).pen(P("M-34,-134 C-10,-156 20,-156 34,-134"), light(c.hair, .25f), 5, .5f); lay(F, b, 6); s.fill(ell(0, -30, 106, 102), hd); }
    if (!s.ops.empty()) { crease(s, -140, -160, 140, 120, 5, 11, k.crumple); lay(F, s, 9); } }
  { Sheet s(n); s.fill(P("M-36,-70 L36,-70 C34,-20 40,0 54,14 C30,44 -30,44 -54,14 C-40,0 -34,-20 -36,-70Z"), dark(c.skin, .13f)); lay(F, s, 4); }
  if (w != GIULIA) for (int g : {-1, 1}) { float r = w == PAPA ? 1.45f : 1; Sheet s(m); float ex = g * (w == PAPA ? 98.f : 92.f) - k.lx * 12; s.fill(ell(ex, 6 + fy * .3f, 17 * r, 26 * r), dark(c.skin, .07f)).ink(ell(ex + g, 8 + fy * .3f, 8 * r, 15 * r), dark(c.skin, .28f), .6f); lay(F, s, 3); }
  // the face: one sheet folded down the middle
  { float cx = k.lx * 30; Sheet s(m); s.bend = {.16f, .10f}; float jaw = max(k.open, k.sag) * 9; Path f = w == PAPA ? P("M-94,-30 C-95,-100 -52,-122 0,-122 C52,-122 95,-100 94,-30 C102,40 78,92 36,108 C14,116 -14,116 -36,108 C-78,92 -102,40 -94,-30Z") : w == MAMMA ? P("M-94,-30 C-95,-95 -50,-118 0,-118 C50,-118 95,-95 94,-30 C100,40 74,86 34,102 C13,110 -13,110 -34,102 C-74,86 -100,40 -94,-30Z") : P("M-92,-30 C-93,-95 -50,-118 0,-118 C50,-118 93,-95 92,-30 C93,36 66,82 32,104 C13,114 -13,114 -32,104 C-66,82 -93,36 -92,-30Z");
    for (auto& q : f.c) for (int i = 1; i < 6; i += 2) if (q.v[i] > 60) q.v[i] += jaw; s.fill(f, c.skin); Path half; half.m(cx * .5f, -124).l(cx, -10).l(cx + 9 + k.lx * 7, 34).l(cx * .9f, 46).l(cx * .7f, 130).l(130, 130).l(130, -124).z(); s.fold(half, -.075f);
    if (k.yuck > 0) s.ink(f, hex(0x9DB84E), .11f * k.yuck);
    for (int g : {-1, 1}) s.ink(ell(g * 54.f + fx * .7f, 40 + fy, 22, 15), hex(0xE8604A), w == MAMMA || w == PAPA ? .46f : .34f);
    if (w == PARI || w == MAMMA || w == PAPA) for (int g : {-1, 1}) { s.pen(Path().m(g * 74.f, -4).b(g * 71.f, 4, g * 69.f, 8, g * 63.f, 12), dark(c.skin, .3f), 3, .55f); s.pen(Path().m(g * 36.f + fx * .6f, 34 + fy).b(g * 46.f + fx * .6f, 46 + fy, g * 46.f + fx * .6f, 56 + fy, g * 43.f + fx * .6f, 64 + fy), dark(c.skin, .3f), 3, .5f); }
    if (w == PAPA) for (int i = 0; i < 2; i++) s.pen(Path().m(-36 + i * 6 + fx * .4f, -70.f - i * 16).b(-12 + fx * .4f, -76.f - i * 16, 12 + fx * .4f, -76.f - i * 16, 36 - i * 6 + fx * .4f, -70.f - i * 16), dark(c.skin, .3f), 3, .4f);
    crease(s, -100, -122, 100, 116, 5, 21, k.crumple); lay(F, s, 8); }
  if (w == SON || w == PAPA) { Sheet s(m); s.shadow = false; s.tex = .6f; s.fill(P("M-91,-10 C-90,56 -62,102 -30,105 C-12,115 12,115 30,105 C62,102 90,56 91,-10 C84,24 66,42 38,42 C14,36 -14,36 -38,42 C-66,42 -84,24 -91,-10Z"), w == PAPA ? hex(0x6E655F) : dark(c.hair, .1f), w == PAPA ? .22f : .28f); lay(F, s, 0); }
  // eyes, brows and mouth
  { Sheet s(m); s.shadow = false; s.tex = .3f; for (int g : {-1, 1}) { float ex = g * 38.f + fx, ey = -10 + fy, op = 1 - k.blink; C bc = w == PAPA ? hex(0x4B423E) : dark(c.hair, .1f);
      if (k.joy > .4f) s.stroke(Path().m(ex - 15, ey + 5).b(ex - 7, ey - 10, ex + 7, ey - 10, ex + 15, ey + 5), ink, 6);
      else if (op < .35f) s.stroke(Path().m(ex - 13, ey).b(ex - 6, ey + 9, ex + 6, ey + 9, ex + 13, ey), ink, 5.5f);
      else { float W2 = k.wide; if (W2 > .05f) { s.fill(ell(ex, ey, 12 + 9 * W2, 14 + 10 * W2), {1, 1, .98f}).stroke(ell(ex, ey, 12 + 9 * W2, 14 + 10 * W2), ink, 2.5f, .5f * W2); }
        float px = ex + k.gaze * (3 + 8 * W2) + k.lx * 3 * W2, r = lerp(1, .62f, W2); if (k.yuck > .3f && W2 < .1f) op = .62f; s.fill(ell(px, ey, 9.5f * r, 12.5f * op * r), ink).fill(ell(px + 3 * r + k.lx * 2, ey - 4 * r, 3.2f * r, 3.6f * op * r), {1, 1, 1}); 
        if (w != SON && w != PAPA) s.stroke(line({{ex + g * 8, ey - 7 - 9 * W2}, {ex + g * 18, ey - 14 - 9 * W2}}), ink, 4); if (k.mad > .4f) s.stroke(line({{ex - g * 15.f, ey - 6}, {ex + g * 15.f, ey - 15}}), dark(c.skin, .35f), 5); }
      float by = ey - 33 - max(0.f, k.brow) * 11 - k.wide * 12 - k.joy * 4, in = k.brow < 0 ? k.brow * -10 : k.brow * 2; in -= k.mad * 15; float md = k.mad * 7; s.stroke(Path().m(ex - g * 17, by + 3 - in + md).b(ex - g * 6, by - 8 - in * .4f + md, ex + g * 8, by - 8 + md * .3f, ex + g * 20, by + 5), bc, w == PAPA ? 13 : w == SON ? 9 : 7); }
    float mx = k.lx * 27, my = (w == PAPA ? 76 : 66) + fy * .9f, sm = k.smile; C lip = w == PARI || w == GIULIA ? hex(0xC22F3A) : w == MAMMA ? hex(0xB8323A) : hex(0x8E3B36);
    if (k.open > .10f) { float r = 23 + sm * 6 - k.open * 3 + k.joy * 9, d = 4 + 17 * k.open + 12 * k.joy; Path q; q.m(mx - r, my - 3 - sm * 4).b(mx - r * .5f, my - 6, mx + r * .5f, my - 6, mx + r, my - 3 - sm * 4).b(mx + r * .8f, my + d, mx - r * .8f, my + d, mx - r, my - 3 - sm * 4).z(); Sheet mo(m); mo.shadow = false; mo.tex = .3f; mo.fill(q, hex(0x5E1E2A)); mo.ink(box(mx - r, my - 9, r * 2, 5 + d * .34f), hex(0xFFF8EE)); if (k.open > .3f) mo.ink(ell(mx, my + d * .85f, r * .5f, d * .34f), hex(0xD9645A)); if (w != SON && w != PAPA) mo.stroke(q, lip, 5); lay(F, mo, 0); }
    else if (k.yuck > .3f) { s.stroke(Path().m(mx - 27, my + 5).b(mx - 18, my - 9, mx - 11, my - 7, mx - 5, my + 2).b(mx + 2, my + 11, mx + 9, my + 9, mx + 14, my).b(mx + 18, my - 6, mx + 23, my - 3, mx + 28, my + 6), lip, 7); s.fill(P("M-8,3 C-6,26 14,26 14,3Z"), hex(0xE0726E)); auto& q = s.ops.back().p; for (auto& z : q.c) for (int i = 0; i < 6; i += 2) z.v[i] += mx, z.v[i + 1] += my; }
    else s.stroke(Path().m(mx - 22, my - sm * 6).b(mx - 9, my + sm * 11, mx + 9, my + sm * 11, mx + 22, my - sm * 6), lip, w == SON || w == PAPA ? 5.5f : 7.5f);
    lay(F, s, 0); }
  if (k.nose > 6) longNose(F, m, k, c.skin);
  else { float nx = k.lx * 34, d = k.lx >= 0 ? 1 : -1, z = w == PAPA ? 1.5f : w == PARI ? 1.12f : 1; Sheet s(m * at(nx, 24 + fy, z)); s.fill(poly({{-3 * d, -34}, {15 * d + 5 * k.lx, 10}, {-11 * d, 12}}), w == PAPA ? mix(c.skin, hex(0xE4573D), .28f) : light(c.skin, .06f)).fold(poly({{-3 * d, -34}, {-11 * d, 12}, {1 * d, 11}}), -.16f); lay(F, s, 5); }
  // the broom of a moustache
  if (w == PAPA) { M b = m * at(k.lx * 30, 52 + fy - k.open * 5, 1, k.joy * std::sin(k.open * 9) * 4); for (int g : {-1, 1}) { Sheet s(b); float o = g, up = k.joy * 8 + k.smile * 6; s.fill(poly({{0, -14}, {o * 34, -16}, {o * 74, 2 - up}, {o * 98, 30 - up * 2}, {o * 80, 30 - up}, {o * 74, 44 - up}, {o * 58, 32}, {o * 50, 46}, {o * 36, 30}, {o * 26, 42}, {o * 14, 26}, {o * 4, 36}, {0, 22}}), hex(0x574B45)); for (int i = 0; i < 5; i++) s.pen(line({{o * (8 + i * 10.f), -8.f + i * 2}, {o * (14 + i * 14.f), 24 - up * i * .2f}}), i % 2 ? hex(0x8D817A) : hex(0x342B28), 3, .7f); s.fold(poly({{0, 6}, {o * 98, 30 - up * 2}, {o * 58, 40}, {0, 36}}), -.16f); lay(F, s, 6); } }
  // hair in front, and what they wear
  { Sheet s(m); C h = c.hair; float q = k.lx * 8;
    if (w == PARI) s.fill(P("M-100,24 C-122,-84 -62,-140 6,-138 C72,-140 122,-92 100,22 C102,-24 88,-62 50,-84 C24,-58 -44,-48 -78,-40 C-94,-22 -98,4 -100,24Z"), h).fold(P("M50,-84 C88,-62 102,-24 100,22 C122,-92 72,-140 6,-138Z"), -.14f).pen(P("M40,-98 C0,-72 -50,-66 -86,-50"), hex(0xD98A3A), 9, .8f).pen(P("M30,-116 C-10,-96 -56,-88 -88,-66"), hex(0xD98A3A), 6, .7f).pen(P("M60,-104 C84,-84 96,-60 98,-30"), hex(0xD98A3A), 6, .6f);
    if (w == SON) s.fill(P("M-96,-14 C-110,-88 -92,-146 -30,-150 C20,-176 104,-150 100,-70 C104,-46 99,-26 96,-12 C92,-36 88,-52 78,-68 C44,-60 6,-66 -20,-88 C-34,-70 -56,-60 -76,-62 C-88,-48 -92,-32 -96,-14Z"), h).fold(P("M20,-158 C74,-160 104,-126 100,-70 C104,-46 99,-26 96,-12 C92,-36 88,-52 78,-68 C66,-66 50,-66 40,-68Z"), -.10f).pen(P("M-14,-94 C20,-104 50,-104 76,-90"), light(h, .3f), 5, .6f).pen(P("M-24,-118 C10,-140 50,-138 78,-116"), light(h, .3f), 5, .5f);
    if (w == GIULIA) s.fill(P("M-102,34 C-114,-90 -54,-136 0,-136 C56,-136 116,-92 102,34 C98,-10 86,-58 6,-100 C-70,-60 -98,-10 -102,34Z"), h).fold(P("M6,-100 C86,-58 98,-10 102,34 C116,-92 56,-136 0,-136Z"), -.14f).pen(P("M4,-104 C-50,-78 -84,-44 -94,-8"), light(h, .3f), 4, .7f).pen(P("M10,-104 C60,-78 88,-44 96,-8"), light(h, .3f), 4, .5f);
    if (w == PAPA) s.fill(P("M-20,-112 C-10,-140 18,-140 26,-116 C14,-124 2,-124 -8,-108Z"), h);
    if (w == MAMMA) s.fill(P("M-102,14 C-116,-92 -54,-136 0,-136 C56,-136 114,-92 102,14 C96,-30 80,-62 44,-82 C14,-94 -16,-94 -44,-82 C-80,-62 -96,-30 -102,14Z"), h).fold(P("M0,-90 C40,-90 84,-62 102,14 C114,-92 56,-136 0,-136Z"), -.14f);
    if (!s.ops.empty()) { crease(s, -120, -165, 120, 30, 4, 31, k.crumple); lay(F, s, 7); }
    if (w == MAMMA) { Sheet b(m); b.fill(P("M-108,-34 C-96,-128 96,-128 108,-34 C100,-52 92,-66 82,-76 C40,-114 -40,-114 -82,-76 C-92,-66 -100,-52 -108,-34Z"), hex(0xD8392B)); for (int i = 0; i < 9; i++) { float a = PI * (1.07f + i * .1075f); b.ink(ell(std::cos(a) * 95, -30 + std::sin(a) * 73, 6.5f, 6.5f), hex(0xFFF3DC)); } lay(F, b, 4); Sheet kn(m * at(60 + q, -104, .8f, 24)); kn.fill(poly({{0, 0}, {-34, -26}, {-28, 18}}), hex(0xD8392B)).fill(poly({{0, 0}, {36, -20}, {30, 24}}), hex(0xB92C22)).fill(ell(0, 0, 10, 10), hex(0x9E2422)); lay(F, kn, 6); } }
  if (w == PARI || w == MAMMA || w == GIULIA) for (int g : {-1, 1}) { float ex = g * 95.f - k.lx * 13; if (k.lx * g > .72f) continue; Sheet s(m * at(ex, 38 + fy * .3f, 1, -k.tilt * 1.4f)); if (w == PARI) s.fill(ell(0, 4, 7, 7), hex(0xF6C64A)).fill(poly({{0, 10}, {12, 34}, {0, 48}, {-12, 34}}), hex(0xF6C64A)).ink(ell(0, 32, 5, 6), hex(0x18A5B0)); else s.stroke(ell(0, 16, 13, 16), hex(0xF6C64A), 5); lay(F, s, 5); }
  if (k.sweat > 0) for (int i = 0; i < 3; i++) { float y = std::fmod(k.sweat * (46 + i * 9) + i * 40, 110.f); V2 p[3] = {{-86, -70}, {82, -84}, {94, -30}}; Sheet s(m * at(p[i].x + (i ? 1 : -1) * y * .1f, p[i].y + y, .9f)); s.alpha = clampf((110 - y) / 20); s.fill(P("M0,-16 C10,0 12,8 12,14 C12,26 -12,26 -12,14 C-12,8 -10,0 0,-16Z"), hex(0x7FD3EE)).ink(ell(-3, 13, 3, 5), {1, 1, 1}, .8f); lay(F, s, 5); } }
inline void person(Frame& F, M m, Who w, Look k, float h = 14) { torso(F, m, w, k, h); head(F, m, w, k); }

// all that is left of him: a scrunched ball with two eyes and the nose
inline void ball(Frame& F, M m, Look k) { { Sheet s(m); Path o; for (int i = 0; i < 15; i++) { float a = i * 2 * PI / 15, r = 104 * (.93f + .16f * hash(i + 3)); i ? o.l(std::cos(a) * r, std::sin(a) * r) : o.m(std::cos(a) * r, std::sin(a) * r); } o.z(); s.fill(o, of(SON).skin); s.ink(P("M-130,-130 L130,-130 L120,-46 L50,-70 L-10,-38 L-60,-66 L-130,-30Z"), of(SON).hair).ink(P("M-130,130 L130,130 L130,40 L60,66 L10,48 L-50,72 L-130,44Z"), of(SON).top).ink(poly({{-14, 50}, {30, 58}, {14, 120}, {-20, 120}}), hex(0xFBF4E4)).ink(poly({{0, 66}, {-26, 52}, {-24, 82}}), hex(0xC8322E)).ink(poly({{0, 66}, {30, 56}, {26, 86}}), hex(0xC8322E)); s.bend = {.3f, .35f}; crease(s, -115, -115, 115, 115, 6, 91, 1.25f); lay(F, s, 16); }
  Sheet e(m); e.shadow = false; e.tex = .3f; for (int g : {-1, 1}) { float x = g * 32.f + k.lx * 14, y = -8; if (k.blink > .5f) e.stroke(line({{x - 13, y}, {x + 13, y}}), hex(0x35202A), 5); else e.fill(ell(x, y, 19, 21), {1, 1, .98f}).fill(ell(x + k.gaze * 8, y + 2, 7.5f, 9), hex(0x35202A)).fill(ell(x + k.gaze * 8 + 2, y - 2, 2.6f, 2.8f), {1, 1, 1}); e.stroke(line({{x - g * 16.f, y - 36}, {x + g * 14.f, y - 27}}), hex(0x2A1D26), 7); }
  if (k.open > .1f) e.fill(ell(k.lx * 14, 40, 10, 4 + 10 * k.open), hex(0x5E1E2A)); else e.stroke(Path().m(-14 + k.lx * 14, 42).b(-6 + k.lx * 14, 34, 6 + k.lx * 14, 34, 14 + k.lx * 14, 42), hex(0x8E3B36), 5); lay(F, e, 0); Look q = k; q.ly = -.9f; longNose(F, m, q, of(SON).skin); }

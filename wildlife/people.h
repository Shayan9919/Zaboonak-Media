// The paper people. Each stands at the base of the neck (0,0), head up, shoulders down; built from separate cut pieces.
#pragma once
#include "paper.h"
enum Who { DOC, PAT, PROF, STU, GPA, GMA, DAD, KID, LADY, MAN, GUIDE, EMMA, ARASH, TEACH, SARA };
struct Cast { C skin, hair, top, accent; };
inline Cast cast(Who w) { switch (w) {
  case DOC: return {hex(0xE9B896), hex(0x8C8A92), hex(0xF7F3EA), hex(0x17A2AE)};
  case PAT: return {hex(0xEFC09A), hex(0x3A2230), hex(0x1C8F9B), hex(0xF3AE22)};
  case PROF: return {hex(0xD9A27A), hex(0xB9B4AE), hex(0x8A5636), hex(0xE8D9BC)};
  case STU: return {hex(0xE0A878), hex(0x2B1E2A), hex(0xF5B324), hex(0x12AFBB)};
  case GPA: return {hex(0xE6B48E), hex(0xF1ECE4), hex(0x5F7452), hex(0xF1E3C4)};
  case GMA: return {hex(0xEDC3A0), hex(0xEDE7E0), hex(0x7C3A5C), hex(0xD9583F)};
  case DAD: return {hex(0xDCA67C), hex(0x2C2028), hex(0x2F6E9E), hex(0xE9E0CE)};
  case KID: return {hex(0xEDBC94), hex(0x35212B), hex(0xF7B52B), hex(0xE4573D)};
  case LADY: return {hex(0xE9E4DA), hex(0x33323A), hex(0x8C8A90), hex(0xC9C5BE)};
  case MAN: return {hex(0xD8D3CA), hex(0x26252C), hex(0x4A4951), hex(0x77757C)};
  case EMMA: return {hex(0xF4CBAA), hex(0xC4562A), hex(0xFBF1DC), hex(0x3F8A63)};
  case ARASH: return {hex(0xE2AC80), hex(0x2A1D26), hex(0x1F7480), hex(0xFBF1DC)};
  case TEACH: return {hex(0x9C6544), hex(0x241A20), hex(0x6B4B94), hex(0xF8B010)};
  case SARA: return {hex(0xE8B48A), hex(0x40232A), hex(0xE9654C), hex(0xFFF3DC)};
  default: return {hex(0xE4A97E), hex(0x43242A), hex(0xE4573D), hex(0xF6E7C8)}; } }
struct Look { float lx = 0, ly = 0, tilt = 0, blink = 0, brow = 0, smile = .5f, open = 0; float bud = 0; };  // bud: 0..1, the earphone in the ear that faces us

inline void hand(Frame& F, M m, C skin, float h = 5) {
  Sheet q(m); q.fill(P("M-16,-22 C10,-31 40,-31 62,-20 C75,-12 75,10 62,19 C38,30 8,29 -16,22Z"), skin).fill(P("M2,-16 C6,-42 26,-58 38,-50 C46,-42 36,-28 32,-14Z"), skin)
    .pen(line({{42, -7}, {68, -8}}), dark(skin, .35f), 2.6f, .6f).pen(line({{42, 6}, {67, 6}}), dark(skin, .35f), 2.6f, .6f).fold(P("M-16,4 C10,8 40,10 72,2 C70,14 40,30 -16,24Z"), -.10f); lay(F, q, h); }
// shoulder, elbow pull, wrist: a sleeve with a cuff and a hand
inline void arm(Frame& F, M m, V2 a, V2 e, V2 b, C top, C cuff, C skin, float rot, float w = 74, float flip = 1, float h = 11) {
  float d = std::atan2(b.y - e.y, b.x - e.x) * 180 / PI; hand(F, m * at(b.x, b.y, w / 74.f) * at(0, 0, 1, d + rot, 1, flip) * at(8, 0), skin, h);
  Sheet s(m); Path p = limb(a, e, b, w * 1.12f, w * .74f); s.fill(p, top).fold(limb(a + V2{10, w * .3f}, e + V2{6, w * .30f}, b + V2{0, w * .24f}, w * .5f, w * .3f), -.10f); lay(F, s, h);
  Sheet c(m * at(b.x, b.y, w / 74.f, d)); c.fill(box(-20, -31, 24, 62, 5), cuff); lay(F, c, 3); }

inline Path curls(std::initializer_list<V2> v, float r) { Path p; int i = 0; for (auto q : v) { float k = r * (1 + .16f * std::sin(i * 2.3f)); p.add(ell(q.x, q.y, k, k)); i++; } return p; }

inline void torso(Frame& F, M m, Who w, float h = 14) { Cast c = cast(w); Path b = P("M-46,-6 C-70,34 -132,44 -164,82 C-196,130 -204,300 -210,520 L210,520 C204,300 196,130 164,82 C132,44 70,34 46,-6Z");
  Sheet s(m); s.bend = {.14f, 0}; s.fill(b, c.top).fold(P("M0,-10 L46,-6 C70,34 132,44 164,82 C196,130 204,300 210,520 L30,520Z"), -.08f)
    .fold(P("M-150,150 L-96,520 L-140,520Z"), -.10f).fold(P("M150,150 L104,520 L146,520Z"), -.12f); lay(F, s, h);
  auto lapels = [&](C k, float spread, float len2) { for (int g : {-1, 1}) { Sheet l(m); float q = g; l.fill(poly({{q * 40, -14}, {q * (spread + 34), 40}, {q * (spread + 8), 84}, {q * (spread + 22), 104}, {q * 6, len2}}), k).fold(poly({{q * 40, -14}, {q * 30, 60}, {q * 6, len2}, {q * 20, 40}}), g > 0 ? -.14f : .22f); lay(F, l, 6); } };
  if (w == DOC) { Sheet v(m); v.fill(poly({{-42, -10}, {42, -10}, {8, 210}, {-8, 210}}), c.accent).fold(poly({{0, 0}, {42, -10}, {8, 210}, {0, 210}}), -.14f); lay(F, v, 1.5f); lapels(light(c.top, .3f), 62, 236);
    Sheet p(m); p.fill(box(70, 230, 84, 92, 8), light(c.top, .2f)).pen(line({{76, 248}, {148, 248}}), hex(0xC9C2B4), 3); lay(F, p, 3);
    Sheet pn(m); pn.fill(box(96, 208, 11, 50, 4), hex(0xF3AE22)).fill(box(120, 212, 11, 46, 4), hex(0x17A2AE)); lay(F, pn, 3);
    Sheet st(m); st.stroke(P("M-62,20 C-70,110 -40,170 -18,196 C4,170 60,110 60,20"), hex(0x34414E), 10).stroke(P("M-18,196 C-20,250 -50,262 -56,300"), hex(0x34414E), 10); lay(F, st, 6);
    Sheet d(m); d.fill(ell(-58, 318, 27, 27), hex(0xC8CDD2)).ink(ell(-58, 318, 17, 17), hex(0x8D99A3)); lay(F, d, 6); }
  if (w == PAT) { Sheet n(m); n.fill(poly({{-40, -10}, {40, -10}, {0, 130}}), hex(0xF6EBDA)); lay(F, n, 1); lapels(light(c.top, .14f), 26, 210);
    for (int i = 0; i < 3; i++) { Sheet u(m); u.fill(ell(4, 236 + i * 78, 11, 11), hex(0xF6E9CE)); lay(F, u, 3); } }
  if (w == PROF) { Sheet v(m); v.fill(poly({{-42, -10}, {42, -10}, {6, 200}, {-6, 200}}), c.accent); lay(F, v, 1.5f); Sheet t(m); t.fill(poly({{-15, 20}, {15, 20}, {10, 44}, {22, 160}, {0, 192}, {-22, 160}, {-10, 44}}), hex(0xC8402F)).fold(poly({{0, 44}, {10, 44}, {22, 160}, {0, 192}}), -.16f); lay(F, t, 4);
    lapels(light(c.top, .12f), 58, 230); Sheet e(m); e.fill(box(84, 160, 60, 14, 2), hex(0xF1E4C8)); lay(F, e, 2); }
  if (w == STU) { Sheet h1(m); h1.fill(P("M-104,40 C-90,-30 90,-30 104,40 C70,96 -70,96 -104,40Z"), light(c.top, .16f)).fold(P("M-70,38 C-50,8 50,8 70,38 C40,66 -40,66 -70,38Z"), -.22f); lay(F, h1, 6);
    for (int g : {-1, 1}) { Sheet r(m); r.stroke(line({{g * 26.f, 70}, {g * 30.f, 170}}), hex(0xFFF6E0), 8); lay(F, r, 4); }
    Sheet pk(m); pk.fill(poly({{-110, 330}, {110, 330}, {140, 470}, {-140, 470}}), light(c.top, .08f)); lay(F, pk, 4); }
  if (w == GPA) { Sheet v(m); v.fill(poly({{-42, -10}, {42, -10}, {4, 170}, {-4, 170}}), c.accent); lay(F, v, 1.5f); lapels(light(c.top, .12f), 34, 220); for (int i = 0; i < 3; i++) { Sheet u(m); u.fill(ell(0, 244 + i * 70, 11, 11), hex(0x4A3324)); lay(F, u, 3); } }
  if (w == GMA) { for (int i = 0; i < 9; i++) { V2 q{-130.f + (i % 3) * 120 + (i / 3 % 2) * 50, 150.f + (i / 3) * 110}; Sheet f(m * at(q.x, q.y)); for (int k = 0; k < 5; k++) { float a = k * 1.2566f; f.ink({}, c.top).fill(ell(std::cos(a) * 11, std::sin(a) * 11, 8, 8), hex(0xE9A6B4)); } f.fill(ell(0, 0, 6, 6), hex(0xF6C945)); lay(F, f, 1.5f); } }
  if (w == DAD) { lapels(light(c.top, .16f), 30, 130); Sheet p(m); p.stroke(line({{0, 130}, {0, 520}}), dark(c.top, .2f), 5); lay(F, p, 1); for (int i = 0; i < 4; i++) { Sheet u(m); u.fill(ell(0, 170 + i * 78, 9, 9), hex(0xF1EADB)); lay(F, u, 2); } }
  if (w == KID) { Sheet cl(m); cl.fill(P("M-86,20 C-60,70 -14,74 0,34 C14,74 60,70 86,20 C40,-10 -40,-10 -86,20Z"), hex(0xFFF6E6)); lay(F, cl, 5); for (int i = 0; i < 10; i++) { Sheet u(m); u.fill(ell(-120 + (i % 4) * 80 + (i / 4 % 2) * 40, 150 + (i / 4) * 90, 11, 11), hex(0xFFF3D6)); lay(F, u, 1); } }
  if (w == LADY || w == MAN) lapels(light(c.top, .14f), 60, 210);
  if (w == EMMA) { Sheet n(m); n.fill(P("M-44,-8 C-30,40 30,40 44,-8Z"), dark(c.skin, .13f)); lay(F, n, 1);
    Sheet b(m); b.fill(P("M-84,150 C-40,164 40,164 84,150 L128,520 L-128,520Z"), c.accent).fold(P("M20,160 C50,160 70,154 84,150 L128,520 L40,520Z"), -.12f); lay(F, b, 5); for (int g : {-1, 1}) { Sheet r(m); r.fill(poly({{g * 112.f, 46}, {g * 146.f, 62}, {g * 88.f, 190}, {g * 58.f, 178}}), c.accent); lay(F, r, 5); Sheet u(m); u.fill(ell(g * 72.f, 176, 14, 14), hex(0xF8B010)); lay(F, u, 3); }
    Sheet pk(m); pk.fill(box(-46, 236, 92, 80, 10), light(c.accent, .12f)); lay(F, pk, 4); }
  if (w == ARASH) { Sheet v(m); v.fill(poly({{-46, -12}, {46, -12}, {62, 520}, {-62, 520}}), c.accent).pen(P("M-40,2 C-24,34 24,34 40,2"), dark(c.accent, .22f), 6, .7f); lay(F, v, 1.5f);
    for (int g : {-1, 1}) { Sheet l(m); l.fill(poly({{g * 46.f, -14}, {g * 104.f, 30}, {g * 74.f, 118}, {g * 40.f, 60}}), light(c.top, .14f)).fold(poly({{g * 46.f, -14}, {g * 60.f, 20}, {g * 40.f, 60}}), g > 0 ? -.14f : .2f); lay(F, l, 6); Sheet p(m); p.fill(box(g * 116.f - 38, 190, 76, 84, 8), light(c.top, .08f)); lay(F, p, 4); } }
  if (w == TEACH) { Sheet v(m); v.fill(poly({{-42, -10}, {42, -10}, {6, 200}, {-6, 200}}), hex(0xFBF1DC)); lay(F, v, 1.5f); lapels(light(c.top, .14f), 40, 230); for (int g : {-1, 1}) { Sheet b(m); b.fill(poly({{0, 26}, {g * 50.f, 2}, {g * 50.f, 58}}), c.accent).fold(poly({{0, 26}, {g * 50.f, 30}, {g * 50.f, 58}}), -.18f); lay(F, b, 5); } Sheet k(m); k.fill(box(-12, 14, 24, 28, 7), dark(c.accent, .12f)); lay(F, k, 4); for (int i = 0; i < 3; i++) { Sheet u(m); u.fill(ell(0, 250 + i * 74, 11, 11), c.accent); lay(F, u, 3); } }
  if (w == SARA) { Sheet cl(m); cl.fill(P("M-88,18 C-66,78 -16,82 0,36 C16,82 66,78 88,18 C40,-12 -40,-12 -88,18Z"), c.accent); lay(F, cl, 5); }
  if (w == GUIDE) { Sheet n(m); n.fill(poly({{-40, -10}, {40, -10}, {0, 110}}), c.accent); lay(F, n, 1); } }

inline V2 earAt(Look k) { int g = k.lx < 0 ? 1 : -1; return {g * 92.f - k.lx * 12, 6 + k.ly * 12 * .3f}; }        // in the head's own space
inline M headAt(M base, Look k) { return base * at(0, 0, 1, k.tilt) * at(k.lx * 7, -122 + k.ly * 5); }
// a wireless earphone, folded from white paper; g is the side of the head it sits on
inline void earbud(Frame& F, M m, int g, float h = 5) { Sheet s(m); s.tex = .5f; s.glow = .18f; s.fill(P(g > 0 ? "M-9,-2 L7,-2 L1,46 C0,53 -12,53 -12,46Z" : "M9,-2 L-7,-2 L-1,46 C0,53 12,53 12,46Z"), hex(0xFFFFFF)).fill(ell(0, 0, 17, 16), hex(0xFFFFFF)).fold(ell(g * 5.f, 2, 9, 11), -.16f).ink(ell(-g * 5.f, -3, 4.5f, 7), hex(0x33414D)); lay(F, s, h); }

inline void head(Frame& F, M base, Who w, Look k) { Cast c = cast(w); M n = base * at(0, 6, 1, k.tilt * .5f), m = base * at(0, 0, 1, k.tilt) * at(k.lx * 7, -122 + k.ly * 5);
  float fx = k.lx * 25, fy = k.ly * 12; C ink = w == LADY || w == MAN ? hex(0x2A2930) : hex(0x35202A);
  // hair behind
  { Sheet s(m); C h = dark(c.hair, .14f);
    if (w == DOC) { Sheet bn(m); bn.fill(ell(-k.lx * 26, -128, 50, 42), c.hair).pen(P("M-34,-132 C-10,-150 20,-146 34,-122"), dark(c.hair, .3f), 4, .6f); lay(F, bn, 6); s.fill(ell(-k.lx * 10, -28, 105, 102), h); }
    if (w == PAT) s.fill(P("M-112,-40 C-118,-132 -46,-150 0,-148 C52,-150 120,-130 114,-36 C122,30 146,80 122,176 C100,206 60,196 40,176 L-40,176 C-64,200 -104,204 -122,170 C-142,90 -122,40 -112,-40Z"), h).pen(P("M-104,20 C-120,80 -112,120 -96,176"), light(c.hair, .16f), 5, .7f).pen(P("M106,20 C122,80 114,120 98,176"), light(c.hair, .16f), 5, .5f);
    if (w == PROF || w == GPA) s.fill(P("M-104,-50 C-122,-40 -126,20 -104,46 L104,46 C126,20 122,-40 104,-50Z"), c.hair).fold(P("M-104,-10 L104,-10 L104,46 L-104,46Z"), -.08f);
    if (w == STU) s.fill(curls({{-90, -60}, {-104, -14}, {-94, 28}, {90, -60}, {104, -14}, {94, 28}, {-60, -106}, {0, -124}, {60, -106}}, 40), h);
    if (w == GMA) s.fill(P("M-116,110 C-150,-60 -100,-154 0,-156 C100,-154 150,-60 116,110 C70,150 -70,150 -116,110Z"), dark(c.accent, .22f));
    if (w == DAD) s.fill(ell(0, -44, 100, 84), h);
    if (w == KID) { s.fill(ell(0, -36, 106, 98), h); for (int g : {-1, 1}) { Sheet b(m); for (int i = 0; i < 4; i++) b.fill(ell(g * (112.f + i * 7), 34 + i * 40, 25 - i * 2, 28), i % 2 ? c.hair : light(c.hair, .10f)); b.fill(ell(g * 140.f, 196, 15, 26), c.hair); lay(F, b, 7);
        Sheet r(m * at(g * 136.f, 176)); r.fill(poly({{0, 0}, {-34, -20}, {-30, 20}}), c.accent).fill(poly({{0, 0}, {34, -20}, {30, 20}}), light(c.accent, .12f)).fill(ell(0, 0, 9, 9), dark(c.accent, .2f)); lay(F, r, 5); } }
    if (w == LADY) s.fill(P("M-110,-40 C-116,-130 110,-130 112,-36 C128,30 120,96 92,112 L-92,112 C-122,96 -126,30 -110,-40Z"), h);
    if (w == MAN) s.fill(ell(0, -30, 98, 84), h);
    if (w == EMMA) s.fill(curls({{-92, -70}, {-116, -22}, {-120, 32}, {-110, 84}, {-84, 126}, {92, -70}, {116, -22}, {120, 32}, {110, 84}, {84, 126}, {-54, -112}, {0, -126}, {54, -112}}, 44), h).fill(ell(0, -20, 100, 110), h);
    if (w == ARASH) s.fill(ell(0, -48, 97, 84), h);
    if (w == TEACH) s.fill(curls({{-84, -58}, {-90, -22}, {84, -58}, {90, -22}, {-58, -100}, {0, -116}, {58, -100}}, 28), h);
    if (w == SARA) { s.fill(ell(0, -36, 104, 100), h); Sheet pt(m); pt.fill(P("M44,-132 C110,-186 196,-130 196,-40 C198,30 176,82 150,118 C146,60 132,10 104,-50Z"), c.hair).fold(P("M120,-150 C196,-130 196,-40 196,-20 C190,40 176,82 150,118 C160,30 160,-60 120,-150Z"), -.14f).pen(P("M90,-140 C150,-120 160,-20 150,60"), light(c.hair, .22f), 5, .6f); lay(F, pt, 9); Sheet bd(m * at(84, -112, 1, 40)); bd.fill(box(-15, -30, 30, 58, 10), hex(0xF8B010)); lay(F, bd, 5); }
    if (w == GUIDE) s.fill(P("M-112,-40 C-118,-132 -46,-150 0,-148 C52,-150 120,-130 114,-36 C140,30 146,80 118,130 L-118,130 C-142,90 -122,40 -112,-40Z"), h);
    if (!s.ops.empty()) lay(F, s, 9); }
  { Sheet s(n); s.fill(P("M-36,-70 L36,-70 C34,-20 40,0 54,14 C30,44 -30,44 -54,14 C-40,0 -34,-20 -36,-70Z"), dark(c.skin, .13f)); lay(F, s, 4); }
  if (w != GMA && w != LADY && w != EMMA) for (int g : {-1, 1}) { Sheet s(m); s.fill(ell(g * 92.f - k.lx * 12, 6 + fy * .3f, 17, 26), dark(c.skin, .07f)).ink(ell(g * 93.f - k.lx * 12, 8 + fy * .3f, 8, 15), dark(c.skin, .28f), .6f); lay(F, s, 3); }
  // face: one sheet folded down the middle
  { float cx = k.lx * 30; Sheet s(m); s.bend = {.16f, .10f}; s.fill(P("M-92,-30 C-93,-95 -50,-118 0,-118 C50,-118 93,-95 92,-30 C93,36 66,82 32,104 C13,114 -13,114 -32,104 C-66,82 -93,36 -92,-30Z"), c.skin);
    Path half; half.m(cx * .5f, -120).l(cx, -10).l(cx + 9 + k.lx * 7, 34).l(cx * .9f, 46).l(cx * .7f, 116).l(130, 116).l(130, -120).z(); s.fold(half, -.075f);
    float bl = w == LADY || w == MAN ? .0f : .34f; if (w == PAT) bl = .5f; for (int g : {-1, 1}) s.ink(ell(g * 54.f + fx * .7f, 40 + fy, 21, 14), hex(0xE8604A), bl);
    if (w == GPA || w == GMA || w == PROF) { for (int g : {-1, 1}) { s.pen(P(g < 0 ? "M-76,-4 C-72,4 -70,8 -64,12" : "M76,-4 C72,4 70,8 64,12"), dark(c.skin, .3f), 3, .6f); s.pen(P(g < 0 ? "M-34,32 C-44,44 -44,54 -42,60" : "M34,32 C44,44 44,54 42,60"), dark(c.skin, .3f), 3, .55f); }
      s.pen(P("M-34,-66 C-12,-72 12,-72 34,-66"), dark(c.skin, .3f), 3, .45f).pen(P("M-26,-82 C-8,-87 8,-87 26,-82"), dark(c.skin, .3f), 3, .35f); }
    lay(F, s, 8); }
  // beard under the mouth
  if (w == PROF) { Sheet s(m); s.fill(P("M-95,-14 C-96,70 -64,140 0,152 C64,140 96,70 95,-14 C88,26 64,40 36,36 C14,28 -14,28 -36,36 C-64,40 -88,26 -95,-14Z"), c.hair).fold(P("M0,30 L36,36 C64,40 88,26 95,-14 C96,70 64,140 0,152Z"), -.09f); for (int i = -3; i < 4; i++) s.pen(line({{i * 22.f, 92.f - std::abs(i) * 8}, {i * 17.f, 130.f - std::abs(i) * 12}}), dark(c.hair, .25f), 3, .5f); lay(F, s, 4); }
  if (w == DAD) { Sheet s(m); s.fill(P("M-94,-24 C-96,60 -62,112 0,120 C62,112 96,60 94,-24 C86,18 66,38 38,38 C14,32 -14,32 -38,38 C-66,38 -86,18 -94,-24Z"), light(c.hair, .10f)).fold(P("M0,33 L38,38 C66,38 86,18 94,-24 C96,60 62,112 0,120Z"), -.10f); lay(F, s, 2.5f); }
  if (w == ARASH || w == TEACH) { Sheet s(m); s.shadow = false; s.tex = .6f; s.fill(P("M-91,-10 C-90,56 -62,102 -30,105 C-12,115 12,115 30,105 C62,102 90,56 91,-10 C84,24 66,42 38,42 C14,36 -14,36 -38,42 C-66,42 -84,24 -91,-10Z"), dark(c.hair, .1f), w == TEACH ? .55f : .30f); lay(F, s, 0); }
  // eyes, brows and mouth
  { Sheet s(m); s.shadow = false; s.tex = .3f; for (int g : {-1, 1}) { float ex = g * 38.f + fx, ey = -10 + fy, open = 1 - k.blink; C bc = w == GPA || w == PROF ? c.hair : w == DOC ? hex(0x6E6A72) : w == GMA ? hex(0xA79E98) : dark(c.hair, .1f);
      if (open < .35f) s.stroke(Path().m(ex - 13, ey).b(ex - 6, ey + 9, ex + 6, ey + 9, ex + 13, ey), ink, 5.5f);
      else { s.fill(ell(ex, ey, 9.5f, 12.5f * open), ink).fill(ell(ex + 3 + k.lx * 2, ey - 4, 3.2f, 3.6f * open), {1, 1, 1});
        if (w == DOC || w == PAT || w == GMA || w == LADY || w == GUIDE || w == KID || w == EMMA || w == SARA) s.stroke(line({{ex + g * 8, ey - 7}, {ex + g * 17, ey - 13}}), ink, 4); }
      float by = ey - 33 - max(0.f, k.brow) * 9, in = k.brow < 0 ? k.brow * -9 : k.brow * 3; s.stroke(Path().m(ex - g * 17, by + 3 - in).b(ex - g * 6, by - 8 - in * .4f, ex + g * 8, by - 8, ex + g * 20, by + 5), bc, w == GPA || w == PROF ? 12 : w == DAD ? 10 : 7); }
    float mx = k.lx * 27, my = 66 + fy * .9f, sm = k.smile; 
    if (k.open > .10f) { float r = 23 + sm * 5 - k.open * 5, d = 4 + 17 * k.open; Path q; q.m(mx - r, my - 3 - sm * 3).b(mx - r * .5f, my - 6, mx + r * .5f, my - 6, mx + r, my - 3 - sm * 3).b(mx + r * .8f, my + d, mx - r * .8f, my + d, mx - r, my - 3 - sm * 3).z(); Sheet mo(m); mo.shadow = false; mo.tex = .3f; mo.fill(q, w == LADY || w == MAN ? hex(0x2E2A30) : hex(0x5E1E2A));
      mo.ink(box(mx - r, my - 9, r * 2, 5 + d * .34f), hex(0xFFF8EE)); if (k.open > .3f) mo.ink(ell(mx, my + d * .85f, r * .5f, d * .34f), w == LADY || w == MAN ? hex(0x8D8890) : hex(0xD9645A)); lay(F, mo, 0); }
    else s.stroke(Path().m(mx - 21, my - sm * 5).b(mx - 9, my + sm * 10, mx + 9, my + sm * 10, mx + 21, my - sm * 5), w == LADY ? hex(0x2A2930) : hex(0x8E3B36), 5.5f);
    lay(F, s, 0); }
  { float nx = k.lx * 34, d = k.lx >= 0 ? 1 : -1; Sheet s(m * at(nx, 24 + fy)); C nc = w == PAT ? mix(c.skin, hex(0xE4573D), .42f) : light(c.skin, .06f); s.fill(poly({{-3 * d, -34}, {15 * d + 5 * k.lx, 10}, {-11 * d, 12}}), nc).fold(poly({{-3 * d, -34}, {-11 * d, 12}, {1 * d, 11}}), -.16f); lay(F, s, 5); }
  // moustache, hair in front, glasses, scarf
  if (w == GPA || w == PROF) { Sheet s(m * at(k.lx * 28, 45 + fy)); s.fill(P("M0,-6 C-16,-14 -44,-4 -54,16 C-34,14 -12,14 0,6 C12,14 34,14 54,16 C44,-4 16,-14 0,-6Z"), light(c.hair, .3f)); lay(F, s, 4); }
  { Sheet s(m); C h = c.hair; float q = k.lx * 8;
    if (w == DOC) s.fill(P("M-100,0 C-108,-108 -44,-136 4,-134 C62,-136 110,-104 101,6 C96,-40 76,-72 36,-90 C-6,-58 -76,-58 -100,0Z"), h).fold(P("M36,-90 C76,-72 96,-40 101,6 C110,-104 62,-136 4,-134Z"), -.12f).pen(P("M30,-94 C-10,-76 -60,-74 -88,-36"), light(h, .4f), 4, .7f);
    if (w == PAT) s.fill(P("M-102,30 C-114,-90 -54,-134 0,-134 C56,-134 116,-92 102,34 C98,-10 86,-58 34,-94 C10,-58 -58,-52 -84,-26 C-94,-10 -98,8 -102,30Z"), h).fold(P("M34,-94 C86,-58 98,-10 102,34 C116,-92 56,-134 0,-134Z"), -.14f).pen(P("M28,-98 C4,-70 -50,-66 -82,-40"), light(h, .3f), 4, .7f);
    if (w == STU) s.fill(curls({{-74 + q, -76}, {-44 + q, -98}, {-8 + q, -108}, {30 + q, -104}, {64 + q, -86}, {84 + q, -58}, {-88 + q, -46}, {-24 + q, -84}, {16 + q, -82}, {48 + q, -74}}, 29), h);
    if (w == GMA) { Sheet g(m); g.fill(P("M-84,-20 C-84,-92 -40,-108 4,-108 C46,-108 84,-90 84,-20 C70,-60 44,-74 6,-78 C-34,-74 -66,-60 -84,-20Z"), c.hair); lay(F, g, 3);
      s.evenodd = false; s.fill(P("M-104,104 C-140,-50 -98,-146 0,-148 C98,-146 140,-50 104,104 C102,40 98,-24 70,-66 C36,-98 -36,-98 -70,-66 C-98,-24 -102,40 -104,104Z"), c.accent).fold(P("M0,-148 C98,-146 140,-50 104,104 C102,40 98,-24 70,-66 C50,-86 20,-92 0,-92Z"), -.12f);
      for (int i = 0; i < 9; i++) { float a = PI * (1.02f + i * .12f); s.ink(ell(std::cos(a) * 104, -28 + std::sin(a) * 98, 9, 9), hex(0xF8D9A0)); } }
    if (w == DAD) s.fill(P("M-98,-16 C-112,-104 -54,-142 6,-138 C70,-142 112,-96 97,-14 C92,-44 84,-60 70,-70 C40,-62 -40,-64 -72,-80 C-86,-60 -94,-40 -98,-16Z"), h).fold(P("M20,-138 C70,-142 112,-96 97,-14 C92,-44 84,-60 70,-70Z"), .10f);
    if (w == KID) s.fill(P("M-102,16 C-112,-96 -50,-134 0,-134 C50,-134 112,-96 102,16 C98,-20 92,-44 80,-54 C40,-40 -40,-40 -80,-54 C-92,-44 -98,-20 -102,16Z"), h).pen(line({{0, -132}, {0, -50}}), light(h, .3f), 4, .6f).pen(line({{-40, -122}, {-46, -50}}), light(h, .2f), 3, .5f).pen(line({{40, -122}, {46, -50}}), light(h, .2f), 3, .5f);
    if (w == LADY) { s.fill(P("M-102,40 C-114,-90 -54,-132 0,-132 C56,-132 116,-92 102,44 C92,10 96,-40 52,-74 C10,-54 -60,-60 -84,-26 C-96,0 -92,20 -102,40Z"), h); }
    if (w == EMMA) s.fill(curls({{-86 + q, -52}, {-62 + q, -86}, {-26 + q, -104}, {14 + q, -106}, {52 + q, -94}, {82 + q, -62}, {-34 + q, -78}, {4 + q, -84}, {96, -22}, {-98, -14}}, 31), h).pen(P("M-60,-100 C-30,-116 0,-112 20,-96"), light(h, .3f), 5, .7f);
    if (w == ARASH) s.fill(P("M-96,-14 C-110,-88 -92,-146 -30,-150 C20,-176 104,-150 100,-70 C104,-46 99,-26 96,-12 C92,-36 88,-52 78,-68 C44,-60 6,-66 -20,-88 C-34,-70 -56,-60 -76,-62 C-88,-48 -92,-32 -96,-14Z"), h).fold(P("M20,-158 C74,-160 104,-126 100,-70 C104,-46 99,-26 96,-12 C92,-36 88,-52 78,-68 C66,-66 50,-66 40,-68Z"), -.10f).pen(P("M-14,-94 C20,-104 50,-104 76,-90"), light(h, .3f), 5, .6f).pen(P("M-24,-118 C10,-140 50,-138 78,-116"), light(h, .3f), 5, .5f);
    if (w == TEACH) s.fill(curls({{-76 + q * .6f, -66}, {-50 + q * .6f, -90}, {-20 + q * .6f, -102}, {14 + q * .6f, -104}, {46 + q * .6f, -94}, {76 + q * .6f, -68}, {-30, -78}, {0, -82}, {32, -78}}, 23), h);
    if (w == SARA) s.fill(P("M-101,26 C-114,-92 -54,-134 0,-134 C56,-134 112,-96 97,-12 C94,-44 78,-70 30,-98 C6,-62 -56,-54 -84,-28 C-95,-10 -98,6 -101,26Z"), h).fold(P("M30,-98 C78,-70 94,-44 97,-12 C112,-96 56,-134 0,-134Z"), -.14f).pen(P("M24,-102 C0,-72 -50,-66 -82,-42"), light(h, .3f), 4, .7f).pen(P("M40,-104 C66,-92 82,-76 90,-54"), light(h, .3f), 4, .6f);
    if (w == GUIDE) s.fill(P("M-102,30 C-114,-90 -54,-134 0,-134 C56,-134 116,-92 102,34 C98,-10 86,-58 34,-94 C10,-58 -58,-52 -84,-26 C-94,-10 -98,8 -102,30Z"), h);
    if (!s.ops.empty()) lay(F, s, 7); }
  if (w == LADY) { Sheet s(m * at(-10, -104, 1, -10)); s.fill(P("M-118,10 C-60,-14 60,-14 118,10 C60,30 -60,30 -118,10Z"), hex(0x5B5A62)).fill(P("M-66,4 C-66,-62 66,-62 66,4Z"), hex(0x5B5A62)).fill(box(-66, -14, 132, 18), hex(0xD8D4CB)); lay(F, s, 8); }
  if (w == MAN) { Sheet s(m * at(0, -84, 1, 4)); s.fill(P("M-140,12 C-70,-12 70,-12 140,12 C70,36 -70,36 -140,12Z"), hex(0x3C3B43)).fill(P("M-84,8 C-90,-78 -40,-92 0,-72 C40,-92 90,-78 84,8Z"), hex(0x3C3B43)).fill(box(-84, -16, 168, 22), hex(0x18171C)); lay(F, s, 9); }
  if (w == DOC || w == GPA || w == PROF || w == GMA || w == TEACH) { Sheet s(m); C g = w == DOC ? hex(0x2D4552) : w == GMA ? hex(0x9A6A2E) : w == TEACH ? hex(0xF6E3B4) : hex(0x4A3428); for (int q : {-1, 1}) s.stroke(ell(q * 38.f + fx, -8 + fy, 29, w == DOC ? 27 : 24), g, 6); s.stroke(line({{-9 + fx, -11 + fy}, {9 + fx, -11 + fy}}), g, 6); lay(F, s, 4); }
  if (k.bud > 0) { V2 e = earAt(k); int g = k.lx < 0 ? 1 : -1; earbud(F, m * at(e.x - g * 3 + g * 60 * (1 - k.bud), e.y + 4, 1), g); }
  if (w == GMA) for (int g : {-1, 1}) { Sheet s(m * at(0, 122)); s.fill(poly({{0, -8}, {g * 58.f, 16}, {g * 34.f, 60}}), g < 0 ? c.accent : dark(c.accent, .12f)); lay(F, s, 6); } }
inline void person(Frame& F, M m, Who w, Look k, float h = 14) { // long hair falls behind the shoulders
  torso(F, m, w, h); head(F, m, w, k); }

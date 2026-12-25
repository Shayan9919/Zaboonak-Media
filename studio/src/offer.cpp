// "Offer": a gift box opens and shows what people get. 30 s, a bar of the music is 1.5 s
// (score: reels/make_santur_score.py offer). Every scene starts on a bar line.
//    0.0  the box lands, shakes and opens             (bars 0-1)
//    3.0  free minutes every week                     (bars 2-4)
//    7.5  a two-way conversation                      (bars 5-7)
//   12.0  live Farsi subtitles on any video           (bars 8-9)
//   15.0  the video turns over: dubbed into Farsi     (bars 10-11)
//   18.0  a lecture, line by line                     (bars 12-13)
//   21.0  seven days of Premium free                  (bars 14-16)
//   25.5  the logo                                    (bars 17-19)
// The free offer (10 minutes a week, 7 trial days) must match the live app: ask the owner before reusing it.
#include "kit.h"

namespace {
constexpr float FREE = 3, TALK = 7.5f, SUBS = 12, DUB = 15, CLASS = 18, TRIAL = 21, LOGO = 25.5f, END = 30;
constexpr float OPEN = 1.5f;                 // the lid flies off
const V3 INK = rgb(0x14283C);

class Offer : public Film, Brand {
  std::vector<std::pair<Line, std::pair<float, float>>> lines;
  Text weekly, minutes, free;
  std::vector<Text> them, you, subs, voice, lesson, days;
  int wallSide, wallFront, floor, lid, band, bandTop, bow, tick, screen, plate, row, tile, bar, play;
  int movie, coast;
  static constexpr V2 SCREEN{3.86f, 2.17f};

  int picture(Renderer& r, const std::string& file) {
    Sprite s = loadSprite(file);
    std::vector<V3> px(size_t(s.w) * s.h);
    for (size_t i = 0; i < px.size(); i++) px[i] = rgb(uint32_t(s.rgba[i * 4]) << 16 | s.rgba[i * 4 + 1] << 8 | s.rgba[i * 4 + 2]);
    return r.addPicture(s.w, s.h, std::move(px));
  }

 public:
  Offer(Renderer& r, const std::string& root) : Brand(r, root) {
    duration = END;
    cover = 5.6;

    // the gift box: 2.3 wide, 1.5 high, open at the top
    wallSide = r.add(block({.12f, 1.5f, 2.3f}, .045f));
    wallFront = r.add(block({2.3f, 1.5f, .12f}, .045f));
    floor = r.add(block({2.2f, .1f, 2.2f}, .04f));
    lid = r.add(block({2.5f, .42f, 2.5f}, .07f));
    band = r.add(block({.42f, 1.5f, .05f}, .02f));
    bandTop = r.add(block({.42f, .46f, 2.56f}, .03f));
    bow = r.add(torus(.3f, .085f));

    tick = r.add(slab(roundRect(.1f, .34f, .05f), .06f, .05f, .008f));
    Shape frame = roundRect(SCREEN.x + .14f, SCREEN.y + .14f, .2f);
    screen = r.add(slab(frame, .08f, .07f, .014f));
    plate = r.add(slab(roundRect(3.5f, .62f, .31f), .09f, .14f, .012f));
    row = r.add(slab(roundRect(3.85f, .86f, .3f), .12f, .16f, .012f));
    tile = r.add(slab(roundRect(.5f, .62f, .13f), .09f, .11f, .008f));
    bar = r.add(slab(roundRect(.13f, 1, .065f), .065f, .065f, .008f));
    Path tri;
    tri.moveTo(-.2f, .3f).curveTo(-.27f, .1f, -.27f, -.1f, -.2f, -.3f).curveTo(-.17f, -.36f, -.1f, -.35f, -.05f, -.32f)
        .curveTo(.1f, -.24f, .24f, -.14f, .33f, -.05f).curveTo(.37f, -.01f, .37f, .01f, .33f, .05f)
        .curveTo(.24f, .14f, .1f, .24f, -.05f, .32f).curveTo(-.1f, .35f, -.17f, .36f, -.2f, .3f);
    play = r.add(puffy(tri.shape(), .35f, .02f, .008f));

    movie = picture(r, root + "/studio/assets/movie.png");
    coast = picture(r, root + "/studio/assets/coast.png");

    weekly = text("۱۰", .8f, .05f, .007f);
    minutes = text("دقیقه", .7f, .03f, .009f);
    free = text("رایگان", .8f, .05f, .008f);
    for (auto s : {"Nice to meet you!", "از دیدنتان خوشحالم!"}) them.push_back(text(s, .62f, 0, .009f));
    for (auto s : {"من هم همین طور!", "You too!"}) you.push_back(text(s, .62f, 0, .009f));
    for (auto s : {"I told you I’d be back.", "بهت گفته بودم که برمی\u00a0گردم."}) subs.push_back(text(s, .5f, 0, .01f));
    for (auto s : {"English", "فارسی"}) voice.push_back(text(s, .5f, 0, .01f));
    for (auto s : {"Good morning, everyone.", "صبح همگی بخیر.", "Our topic is the heart.", "امروز درباره قلب صحبت می\u00a0کنیم.",
                   "It never takes a day off.", "حتی یک روز هم استراحت نمی\u00a0کند."}) lesson.push_back(text(s, .5f, 0, .01f));
    for (auto s : {"۱", "۲", "۳", "۴", "۵", "۶", "۷"}) days.push_back(text(s, .6f, 0, .009f));

    const uint32_t navy = 0x0F1D33, white = 0xFFFFFF, sun = 0xFFB92E;
    auto say = [&](const char* a, const char* b, uint32_t ca, uint32_t cb, float in, float out, float sizeB = 80) {
      lines.push_back({Line(a, 296, 80, ca), {in, out - .05f}});
      lines.push_back({Line(b, 416, sizeB, cb), {in + .4f, out}});
    };
    say("زبونک را باز کنید،", "ببینید چه چیز\u00a0هایی می\u00a0گیرید.", navy, white, -.3f, FREE - .15f, 74);
    say("هر هفته، ۱۰ دقیقه ترجمه زنده", "رایگان، و هفته بعد دوباره.", navy, navy, FREE + .4f, TALK - .35f, 78);
    say("رو در رو حرف بزنید،", "هر کدام به زبان خودتان.", navy, 0x0A7C87, TALK + .35f, SUBS - .15f);
    say("زیرنویس فارسی زنده،", "روی هر فیلم و ویدیو.", white, sun, SUBS + .3f, DUB - .1f);
    say("ویدیو\u00a0های انگلیسی را", "با صدای فارسی بشنوید.", navy, navy, DUB + .3f, CLASS - .25f);
    say("کلاس و سخنرانی را", "خط به خط به فارسی بخوانید.", navy, white, CLASS + .3f, TRIAL - .1f, 76);
    say("۷ روز اشتراک ویژه،", "با همه امکانات.", white, sun, TRIAL + .3f, LOGO - .4f);
  }

  World world(double time) const override {
    float t = float(time);
    World w;
    auto& o = w.objects;
    w.set = backdrop(TEAL, {{FREE, AMBER, {0, 2.6f, 0}}, {TALK, CREAM, {.6f, 3.4f, 0}}, {SUBS, DEEP, {0, 2.8f, 0}}, {DUB, AMBER, {0, 2.8f, 0}},
                            {CLASS, TEAL, {0, 2.6f, 0}}, {TRIAL, DEEP, {0, 3, 0}}, {LOGO, CREAM, {0, LOGO_Y, 0}}}, t);

    // ---- camera: drifts from side to side, with a small kick on each new scene
    float bump = 0;
    for (float a : {OPEN, FREE, TALK, SUBS, DUB, CLASS, TRIAL, LOGO}) if (t > a) bump += std::exp(-(t - a) * 6) * std::sin((t - a) * 26);
    float calm = 1 - smooth(LOGO - 1, LOGO + 1, t);
    float side = (1.1f * std::sin(t * .52f - 1.1f)) * calm + (.55f - .5f * smooth(LOGO, END + 1, t)) * (1 - calm);
    w.cam.height = 7.5f - .1f * bump;
    w.cam.eye = {side * 1.5f, 3.9f, 15};
    w.cam.target = {side * .06f, 2.7f + .03f * bump, 0};

    auto in = [&](float at, float d = .7f) { return spring(t - at, d); };
    auto drops = [&](float at, V3 from, int n, int seed) {        // small glossy drops thrown from a point
      float h = t - at;
      if (h <= 0 || h > 2) return;
      for (int i = 0; i < n; i++) {
        float a = noise(i, seed) * 2 * PI, v = 1.2f + 2.6f * noise(i, seed + 1);
        V3 p = from + V3{std::cos(a) * v * h, (4.2f + 3.6f * noise(i, seed + 2)) * h - 6 * h * h, (noise(i, seed + 3) * 3.4f - 1.2f) * h};
        float rad = (.04f + .07f * noise(i, seed + 4)) * smooth(0, .1f, h);
        const V3 cs[] = {WHITE, AMBER, ORANGE, DEEP};
        if (p.y > rad && rad > .002f) o.push_back({sphere, move(p) * scale(rad), cs[i % 4], .16f});
      }
    };

    // ---- the gift box
    if (t < FREE + .4f) {
      float fall = std::max(0.f, 1 - (t + .35f) / .6f), land = std::max(0.f, t - .25f);
      float squash = 1 - .16f * std::exp(-land * 7) * std::cos(land * 22) * (land > 0);
      float ready = smooth(OPEN - .75f, OPEN - .05f, t) * (t < OPEN);
      squash *= 1 - .1f * ready + (t > OPEN ? .16f * std::exp(-(t - OPEN) * 7) * std::cos((t - OPEN) * 20) : 0);
      float shake = .06f * ready * std::sin(t * 48), gone = easeIn((t - FREE + .3f) / .7f);
      Xf box = move({0, 5.2f * fall * fall, 0}) * rotY(.42f + .25f * fall) * rotZ(shake) *
               scale(1 - .999f * gone) * scale(1.12f / std::sqrt(squash), 1.12f * squash, 1.12f / std::sqrt(squash));
      const V3 paper = AMBER;
      for (float s : {-1.f, 1.f}) {
        o.push_back({wallSide, box * move({1.09f * s, .75f, 0}), paper});
        o.push_back({wallFront, box * move({0, .75f, 1.09f * s}), paper});
        o.push_back({band, box * move({0, .75f, 1.155f * s}), WHITE});
        o.push_back({band, box * move({1.155f * s, .75f, 0}) * rotY(PI / 2), WHITE});
      }
      Object base{floor, box * move({0, .06f, 0}), rgb(0xFFE2A0)};
      base.glow = 1.1f * smooth(OPEN - .02f, OPEN + .15f, t);
      o.push_back(base);
      float up = std::max(0.f, t - OPEN);
      Xf cap = box * move({up * 2.2f, 1.58f + 9.5f * up - 2 * up * up, -up * 2.4f}) * rotZ(-up * 3.4f) * rotX(-up * 2);
      if (up < 1.1f) {
        o.push_back({lid, cap, paper});
        o.push_back({bandTop, cap, WHITE});
        o.push_back({bandTop, cap * rotY(PI / 2), WHITE});
        for (float s : {-1.f, 1.f}) o.push_back({bow, cap * move({.3f * s, .42f, 0}) * rotZ(.5f * s) * scale(1, .72f, 1.3f), WHITE});
        o.push_back({sphere, cap * move({0, .3f, 0}) * scale(.13f), WHITE});
      }
      drops(OPEN, {0, 1.7f, 0}, 30, 20);
    }

    // ---- what flies out of it: one thing for each scene to come
    if (t > OPEN && t < FREE + .7f) {
      const V3 spot[] = {{-1.2f, 3.0f, .2f}, {1.2f, 3.05f, .1f}, {-1.05f, 4.2f, -.2f}, {1.1f, 4.2f, -.2f}};
      for (int i = 0; i < 4; i++) {
        float k = in(OPEN + .04f + i * .07f, .8f), b = std::max(0.f, t - FREE + .25f);
        if (k <= .01f) continue;
        V3 at = mix({0, 1.1f, 0}, spot[i], k) + V3{0, .06f * std::sin(t * 2.6f + i * 1.7f), 0};
        at += V3{(spot[i].x > 0 ? 1.f : -1.f), .35f, .8f} * (b * b * 18 + b);
        Xf x = move(at) * rotZ((i % 2 ? -.1f : .1f) + (1 - k) * 2) * rotY(.22f * std::sin(t * 1.5f + i)) * scale(std::min(k, 1.1f));
        if (i == 0) {
          o.push_back({teal, x * scale(1.35f), WHITE, .2f});
          for (int j = 0; j < 3; j++) o.push_back({dot, x * scale(1.35f) * move({(j - 1) * .17f, 0, .0735f}) * scale(1.5f), INK});
        } else if (i == 1) {
          Object s{screen, x * scale(.38f, .38f, .7f), WHITE, .14f, movie, SCREEN, .35f};
          o.push_back(s);
          o.push_back({play, x * move({0, 0, .055f}) * scale(.75f), WHITE});
        } else if (i == 2) {
          for (int j = 0; j < 7; j++) {
            float h = .3f + .5f * std::abs(std::sin(t * 5 + j * 1.1f));
            o.push_back({bar, x * move({(j - 3) * .19f, 0, 0}) * scale(1, h, 1), j % 2 ? WHITE : AMBER});
          }
        } else {
          for (int j = 0; j < 3; j++) o.push_back({row, x * move({0, .3f - j * .3f, 0}) * scale(j == 2 ? .24f : .32f, .24f, .5f), j == 1 ? AMBER : WHITE});
        }
      }
    }

    // ---- free minutes every week: the digit comes out of the box and a ring of ticks fills round it
    if (t > OPEN + .1f && t < TALK + .19f) {
      float k = in(OPEN + .15f, .8f), grow = easeInOut((t - FREE + .2f) / .6f), out = easeIn((t - TALK + .45f) / .5f);
      V3 at = mix(mix({0, 1.1f, 0}, {0, 3.0f, .5f}, k), {0, 2.95f, .3f}, grow);
      float turnIn = (1 - grow) * std::sin(grow * PI) * 2;
      Xf x = move(at) * rotY(turnIn + .18f * std::sin(t * 1.3f)) * scale(k * mix(1.1f, 2.35f, grow) * (1 - .999f * out));
      o.push_back({weekly.mesh, x, mix(WHITE, INK, grow), .2f});
      float m = in(FREE + .55f, .6f);
      if (m > .01f) o.push_back({minutes.mesh, move({0, 1.62f, .3f}) * rotX(-(1 - m) * 1.4f) * scale(.58f * m * (1 - .999f * out)), INK, .22f});
      const int N = 48;
      for (int i = 0; i < N; i++) {
        float f = float(i) / N, a = PI / 2 - f * 2 * PI, k2 = in(FREE + .15f + f * .35f, .5f);
        if (k2 < .01f) continue;
        // fills once, empties at the end of the week, and fills again
        float full = smooth(0, .12f, t - (FREE + .75f + f * 1.1f)) * (1 - smooth(0, .1f, t - (FREE + 2.45f + f * .3f))) + smooth(0, .12f, t - (FREE + 3.0f + f * .8f));
        float pulse = std::sin(PI * clamp01((t - (FREE + .75f + f * 1.1f)) / .3f)) + std::sin(PI * clamp01((t - (FREE + 3.0f + f * .8f)) / .3f));
        float R = 1.62f * (1 + 2.2f * out);
        V3 p{R * std::cos(a), 2.6f + R * std::sin(a), .12f * pulse + 2 * out};
        o.push_back({tick, move(p) * rotZ(a - PI / 2) * scale(k2 * (1 + .25f * pulse)), mix(WHITE, rgb(0x0E9AA6), clamp01(full)), .2f});
      }
    }

    // ---- the conversation
    if (t > TALK - .25f && t < SUBS + .4f) {
      float out = easeIn((t - SUBS + .3f) / .5f);
      auto bubble = [&](int mesh, V3 color, V3 at, float prog, float sway) {
        int f;
        float ang = turn(prog, f);
        Xf x = move(at) * rotZ(.03f * std::sin(t * 1.3f + sway)) * rotY(ang + .09f * std::sin(t * .9f + sway)) * scale(2.5f);
        o.push_back({mesh, x, color, .2f});
        return std::pair<Xf, int>(x * move({0, 0, .0735f}), f);
      };
      float a = in(TALK - .05f), b = in(TALK + .25f);
      auto [x1, f1] = bubble(amber, AMBER, {.62f + (1 - a) * 4 + 5 * out, 3.4f + .05f * std::sin(t * 1.8f), -.2f}, flips(t, {TALK + 1.2f}, .6f), 1);
      put(o, them[f1], x1, .22f, NAVY, .8f);
      auto [x2, f2] = bubble(teal, TEAL, {-.6f - (1 - b) * 4 - 5 * out, 1.4f + .05f * std::sin(t * 2), .35f}, flips(t, {TALK + 2.1f, TALK + 3.1f}, .6f), 2);
      if (f2 == 0) for (int i = 0; i < 3; i++)
        o.push_back({dot, x2 * move({(i - 1) * .17f, .025f * std::sin(t * 7 - i * .9f), 0}) * scale(1.5f), WHITE, .3f});
      else put(o, you[f2 - 1], x2, .22f, WHITE, .8f);
      soundRing(o, t - TALK - 1.55f, {.62f, 3.4f, -.6f}, 1.22f, AMBER);
      soundRing(o, t - TALK - 3.45f, {-.6f, 1.4f, -.3f}, 1.25f, TEAL);
    }

    // ---- the video: first with live subtitles, then it turns over and speaks Farsi
    if (t > SUBS - .15f && t < CLASS + .5f) {
      float k = in(SUBS - .1f, .8f), out = easeIn((t - CLASS + .3f) / .5f);
      int f;
      float ang = turn(flips(t, {DUB - .2f}, .8f), f);
      V3 at{0, 3.0f - (1 - k) * 4.5f, -6 * out * 0};
      at.y += 7 * out;
      Xf x = move(at) * rotX(-(1 - k) * .9f) * rotY(ang + .1f * std::sin(t * 1.1f));
      o.push_back({screen, x, WHITE, .12f, f ? coast : movie, SCREEN, .5f});

      float p = in(SUBS + .35f, .6f);
      if (p > .01f) {                                     // the plate in front: subtitle, then the voice's language
        int g;
        float prog = flips(t, {SUBS + 1.15f}, .55f) + flips(t, {DUB - .15f}, .7f) + flips(t, {DUB + 1.15f}, .55f);
        float pa = turn(prog, g), small = smooth(1.4f, 1.6f, prog);
        Xf y = move({0, mix(2.12f, 1.62f, smooth(DUB - .2f, DUB + .4f, t)) - (1 - p) * .8f - 6 * out, .42f}) * rotY(pa);
        float width = mix(1, .5f, small);
        o.push_back({plate, y * scale(p * width, p, p), g == 0 || g == 2 ? INK : g == 1 ? WHITE : TEAL, .2f});
        const Text& s = g < 2 ? subs[g] : voice[g - 2];
        put(o, s, y * move({0, 0, .088f}) * scale(p), .34f, g == 1 ? NAVY : WHITE, g < 2 ? 3.0f : 1.4f);
      }
      if (t > DUB) for (int i = 0; i < 19; i++) {         // the voice, as moving bars
        float b = in(DUB + .25f + std::abs(i - 9) * .03f, .5f);
        if (b < .01f) continue;
        float talk = .5f + .5f * std::sin(t * 9 + i * .9f) * std::sin(t * 5.3f + i * 1.7f), hill = std::exp(-(i - 9) * (i - 9) / 45.f);
        float fa = smooth(DUB + 1.3f, DUB + 1.6f, t - std::abs(i - 9) * .03f);
        o.push_back({bar, move({(i - 9) * .2f, .72f - 6 * out, .1f}) * scale(b, b * (.14f + .86f * talk * hill), b), mix(WHITE, TEAL, fa), .2f});
      }
    }

    // ---- the lecture: every line turns into Farsi
    if (t > CLASS - .1f && t < TRIAL + .5f) for (int i = 0; i < 3; i++) {
      float k = in(CLASS + .02f + i * .12f), out = easeIn((t - TRIAL + .3f - i * .04f) / .45f), prog = flips(t, {CLASS + .75f + i * .5f}, .6f);
      int f;
      float ang = turn(prog, f), lift = std::sin(PI * clamp01(prog));
      Xf x = move({(1 - k) * 5 * (i % 2 ? 1 : -1) + 6 * out * (i % 2 ? 1 : -1), 3.75f - i * 1.12f, .5f * lift}) * rotX(ang) * rotY(.05f * std::sin(t * 1.2f + i));
      const V3 to[] = {WHITE, AMBER, WHITE};
      o.push_back({row, x, mix(INK, to[i], smooth(.35f, .65f, prog)), .2f});
      put(o, lesson[i * 2 + f], x * move({0, 0, .118f}), .34f, f ? NAVY : WHITE, 3.3f);
    }

    // ---- seven free days
    if (t > TRIAL - .1f && t < LOGO + .2f) {
      float k = in(TRIAL + .1f, .9f), out = easeIn((t - LOGO + .45f) / .45f);
      Xf x = move({0, 3.05f, .2f}) * rotX(-(1 - k) * 1.4f) * rotY(.16f * std::sin(t * 1.4f)) * scale(3.4f / free.w * k * (1 - out));
      if (k * (1 - out) > .01f) o.push_back({free.mesh, x, AMBER, .18f});
      for (int i = 0; i < 7; i++) {
        float b = in(TRIAL + .3f + i * .05f, .6f) * (1 - out), prog = flips(t, {TRIAL + .95f + i * .17f}, .5f);
        if (b < .01f) continue;
        int f;
        float ang = turn(prog, f), hop = std::sin(PI * clamp01(prog));
        Xf y = move({(3 - i) * .55f, 1.15f + .22f * hop, .3f}) * rotY(ang) * scale(b * .95f);
        o.push_back({tile, y, f ? WHITE : SLATE, .2f});
        put(o, days[i], y * move({0, 0, .088f}), .4f, f ? NAVY : PALE);
      }
      drops(TRIAL + 2.3f, {0, 2.9f, .3f}, 26, 60);
    }

    // ---- the logo
    float hit = std::max(0.f, t - LOGO);
    if (t > LOGO - .55f) {
      float meet = easeIn((t - LOGO + .55f) / .55f), squash = logoSquash(hit);
      for (float s : {-1.f, 1.f}) {
        V3 at = mix({3.6f * s, LOGO_Y - 1.1f * s, 0}, {LOGO_GAP / 2 * LOGO_SIZE * s, LOGO_Y, 0}, meet);
        if (s > 0 && hit <= 0) at.z = -.12f;
        Xf x = move(at) * rotZ(.5f * s * (1 - meet)) * scale(LOGO_SIZE * squash, LOGO_SIZE / squash, LOGO_SIZE);
        o.push_back({s < 0 ? teal : amber, x, s < 0 ? TEAL : AMBER, .2f});
        for (int i = 0; i < 3; i++) {
          float k = spring(hit + .02f - i * .06f, .5f);
          if (hit > 0 && k > .01f) o.push_back({s < 0 ? dot : diamond, x * move({(s < 0 ? -266.f + 78.5f * i : 110.f + 73 * i) / LOGO_W, 0, .0735f}) * scale(k), WHITE, .3f});
        }
      }
    }
    if (hit > 0) logoFace(o, t, LOGO);
    return w;
  }

  void overlay(Canvas& c, double t) const override {
    for (auto& [l, at] : lines) l.draw(c, t, at.first, at.second);
    endCard(c, t, LOGO);
  }
};
}  // namespace

std::unique_ptr<Film> makeOffer(Renderer& r, const std::string& root) { return std::make_unique<Offer>(r, root); }

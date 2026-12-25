// "Flip": speech bubbles in a bright studio turn over, and the other language becomes yours.
// A bar of the music is 1.6 s; every scene starts on a bar line (score: reels/make_reel_scores.py flip).
//   0.0  other languages rain down into a heap        (bars 0-1)
//   3.2  colour spreads, every bubble flips to Farsi  (bars 2-3)
//   6.4  you say it in Farsi, it turns into theirs    (bars 4-5)
//   9.6  a two-way conversation                       (bars 6-8)
//  14.4  the two bubbles meet and become the logo     (bar 9)
#include <btBulletDynamicsCommon.h>

#include "film.h"

namespace {
constexpr float FLIP = 3.2f, HERO = 6.4f, TALK = 9.6f, LOGO = 14.4f, END = 18.8f;

const V3 CREAM = rgb(0xF3E9DA), TEAL = rgb(0x12AFBB), AMBER = rgb(0xFFB000), DEEP = rgb(0x0B4A57), WHITE = rgb(0xF7F5F0),
         NAVY = rgb(0x0F1D33), ORANGE = rgb(0xF08A24), SLATE = rgb(0x5E6B78), STONE = rgb(0xA9A59C), PALE = rgb(0xD9D3C7);

Shape transformed(Shape s, V2 offset, float k, bool flipX = false) {
  for (auto& c : s.contours) for (V2& p : c) { p = (p + offset) * k; if (flipX) p.x = -p.x; }
  return s;
}

// The left bubble of the logo, traced from brand/logo.png (its pixels, y down).
Path logoBubble() {
  Path p;
  p.moveTo(656, 294).curveTo(598, 267, 527, 253, 458, 253).curveTo(260, 253, 100, 395, 100, 571).curveTo(100, 660, 140, 745, 195, 797)
      .curveTo(207, 808, 213, 815, 212, 832).curveTo(211, 862, 209, 897, 208, 930).curveTo(207, 945, 217, 952, 230, 951)
      .curveTo(243, 950, 250, 945, 262, 935).curveTo(282, 918, 305, 898, 325, 881).curveTo(338, 870, 350, 867, 372, 871)
      .curveTo(412, 878, 450, 881, 490, 881).curveTo(548, 881, 605, 868, 656, 845).curveTo(770, 793, 842, 690, 842, 571)
      .curveTo(842, 452, 770, 349, 656, 294);
  return p;
}
constexpr float LOGO_W = 742, LOGO_CX = 471, LOGO_CY = 571, LOGO_GAP = 369.f / LOGO_W;   // bubble width, centre, distance between the two
Shape logoUnits(Shape s, float cx) {                                                        // logo pixels → 1 = bubble width, y up
  for (auto& c : s.contours) for (V2& p : c) p = {(p.x - cx) / LOGO_W, -(p.y - LOGO_CY) / LOGO_W};
  return s;
}

// A rounded bubble with a small tail, for the heap. Centred; the tail hangs below.
Shape chatBubble(float w, float h, float tail) {
  float x = w / 2, y = h / 2, r = y * .98f, k = r * .5f, tx = tail * w * .2f;
  Path p;
  p.moveTo(-x + r, y).curveTo(-x + k, y, -x, y - k, -x, 0).curveTo(-x, -y + k, -x + k, -y, -x + r, -y);
  p.curveTo(-x + r, -y, tx - .2f, -y, tx - .13f, -y);
  p.curveTo(tx - .1f, -y - .06f, tx - .14f, -y - .13f, tx - .17f, -y - .17f).curveTo(tx - .06f, -y - .17f, tx + .08f, -y - .1f, tx + .15f, -y);
  p.curveTo(tx + .2f, -y, x - r, -y, x - r, -y);
  p.curveTo(x - k, -y, x, -y + k, x, 0).curveTo(x, y - k, x - k, y, x - r, y);
  p.pts.pop_back();
  p.pts.push_back({x - r, y});
  return p.shape();
}

Mesh torus(float R, float r) {
  Mesh m;
  const int A = 160, B = 20;
  for (int i = 0; i < A; i++) for (int j = 0; j < B; j++) {
    float a = i * 2 * PI / A, b = j * 2 * PI / B;
    V3 n{std::cos(a) * std::cos(b), std::sin(a) * std::cos(b), std::sin(b)};
    m.pos.push_back(V3{std::cos(a) * R, std::sin(a) * R, 0} + n * r);
    m.nrm.push_back(n);
    uint32_t p = i * B + j, q = i * B + (j + 1) % B, s = (i + 1) % A * B + j, t = (i + 1) % A * B + (j + 1) % B;
    m.tri.push_back({p, s, t});
    m.tri.push_back({p, t, q});
  }
  return m;
}
Mesh ball() {
  Mesh m;
  const int A = 48, B = 24;
  for (int j = 0; j <= B; j++) for (int i = 0; i <= A; i++) {
    float a = i * 2 * PI / A, b = j * PI / B;
    V3 n{std::cos(a) * std::sin(b), std::cos(b), std::sin(a) * std::sin(b)};
    m.pos.push_back(n); m.nrm.push_back(n);
    if (j < B && i < A) { uint32_t p = j * (A + 1) + i; m.tri.push_back({p, p + 1, p + A + 2}); m.tri.push_back({p, p + A + 2, p + A + 1}); }
  }
  return m;
}
float noise(int i, int k) { float x = std::sin(i * 127.1f + k * 311.7f) * 43758.5453f; return x - std::floor(x); }

struct Text { int mesh; float w, h; };

class Flip : public Film {
  static constexpr float EM = .345f, THICK = .14f;      // lettering size and half thickness in the heap
  struct Pose { V2 p; float a; };
  struct Chat { int body; Text from, to; V3 before, after; bool lightBefore = true; float at = 0; std::vector<Pose> path; };
  static constexpr double PHYS0 = -1.8, STEP = 1 / 120.;

  Renderer& r;
  std::vector<Chat> heap;
  int teal, amber, lens, eye, smile, dot, diamond, ring, sphere;
  Text name;
  std::vector<Text> hero, them, you;
  std::vector<std::pair<Line, std::pair<float, float>>> lines;
  Sprite stores;

  Text text(const std::string& s, float puff = .62f, float wall = 0, float cell = .012f) {
    Shape sh = shapeText(s);
    Box b = bounds(sh);
    return {r.add(puffy(sh, puff, wall, cell)), b.hi.x - b.lo.x, b.hi.y - b.lo.y};
  }

  void drop() {      // the heap is a real rigid-body simulation, held to the picture plane and nudged upright
    btDefaultCollisionConfiguration conf;
    btCollisionDispatcher disp(&conf);
    btDbvtBroadphase broad;
    btSequentialImpulseConstraintSolver solver;
    btDiscreteDynamicsWorld w(&disp, &broad, &solver, &conf);
    w.setGravity({0, -11, 0});
    std::vector<std::unique_ptr<btCollisionShape>> shapes;
    std::vector<std::unique_ptr<btRigidBody>> bodies;
    auto body = [&](btCollisionShape* s, float mass, V2 p, float a) {
      shapes.emplace_back(s);
      btVector3 inertia(0, 0, 0);
      if (mass > 0) s->calculateLocalInertia(mass, inertia);
      btRigidBody::btRigidBodyConstructionInfo ci(mass, nullptr, s, inertia);
      ci.m_startWorldTransform.setOrigin({p.x, p.y, 0});
      ci.m_startWorldTransform.setRotation(btQuaternion(btVector3(0, 0, 1), a));
      ci.m_friction = .35f; ci.m_restitution = .18f; ci.m_linearDamping = .05f; ci.m_angularDamping = .5f;
      auto* b = new btRigidBody(ci);
      bodies.emplace_back(b);
      if (mass == 0) w.addRigidBody(b);
      return b;
    };
    body(new btStaticPlaneShape({0, 1, 0}, 0), 0, {}, 0);
    body(new btStaticPlaneShape({1, 0, 0}, -2.02f), 0, {}, 0);
    body(new btStaticPlaneShape({-1, 0, 0}, -2.02f), 0, {}, 0);
    std::vector<btRigidBody*> chat;
    for (size_t i = 0; i < heap.size(); i++) {
      auto* hull = new btConvexHullShape();
      for (V2 p : outlines[i].contours[0]) for (float z : {-.3f, .3f}) hull->addPoint({p.x, p.y, z}, false);
      hull->recalcLocalAabb();
      hull->setMargin(.012f);
      float room = 2.0f - sizes[i].x / 2;
      auto* b = body(hull, sizes[i].x, {(i % 2 ? 1 : -1) * room * (.25f + .75f * noise(int(i), 1)), 8.6f}, (noise(int(i), 2) - .5f) * 1.1f);
      b->setLinearFactor({1, 1, 0});
      b->setAngularFactor({0, 0, 1});
      b->setActivationState(DISABLE_DEACTIVATION);
      chat.push_back(b);
    }
    int steps = int((HERO + 1 - PHYS0) / STEP);
    size_t in = 0;
    for (int k = 0; k <= steps; k++) {
      double t = PHYS0 + k * STEP;
      while (in < chat.size() && t >= PHYS0 + in * .3) { chat[in]->setLinearVelocity({0, -5, 0}); w.addRigidBody(chat[in++]); }
      for (size_t i = 0; i < in; i++) {
        btScalar yaw, pitch, a;
        chat[i]->getWorldTransform().getBasis().getEulerZYX(a, yaw, pitch);
        chat[i]->applyTorque({0, 0, -a * 14.f * sizes[i].x});
      }
      w.stepSimulation(STEP, 4, 1 / 480.);
      for (size_t i = 0; i < chat.size(); i++) {
        auto& x = chat[i]->getWorldTransform();
        heap[i].path.push_back({{x.getOrigin().x(), x.getOrigin().y()}, std::atan2(x.getBasis()[1][0], x.getBasis()[0][0])});
      }
    }
    for (auto* b : chat) w.removeRigidBody(b);
    for (size_t i = 0; i < 3; i++) w.removeRigidBody(bodies[i].get());
  }
  std::vector<Shape> outlines;
  std::vector<V2> sizes;

  Pose pose(const Chat& c, double t) const {
    double k = std::clamp((t - PHYS0) / STEP, 0., double(c.path.size() - 2));
    size_t i = size_t(k);
    float f = float(k - i);
    return {c.path[i].p * (1 - f) + c.path[i + 1].p * f, mix(c.path[i].a, c.path[i + 1].a, f)};
  }

  static void put(std::vector<Object>& o, const Text& t, const Xf& at, float em, V3 color, float maxW = 1e9f) {
    float k = std::min(em, maxW / t.w);
    o.push_back({t.mesh, at * scale(k), color, .3f});
  }

  // The bubble shows face k while turned by angle - k·π, so the picture is never mirrored:
  // the faces change places at the moment the bubble is edge-on.
  static float turn(float progress, int& face) {
    face = int(std::floor(progress + .5f));
    return (progress - face) * PI;
  }
  static float flips(float t, std::initializer_list<float> at, float d = .62f) {
    float p = 0;
    for (float a : at) p += easeInOut((t - a) / d);
    return p;
  }

 public:
  Flip(Renderer& r, const std::string& root) : r(r) {
    duration = END;
    cover = 5.6;
    stores = loadSprite(root + "/studio/assets/stores.png");

    const char* words[][2] = {{"Hello!", "سلام!"}, {"Teşekkürler", "متشکرم"}, {"Guten Morgen", "صبح بخیر"}, {"Merci", "ممنون"},
        {"¿Qué tal?", "چطوری؟"}, {"Bon appétit", "نوش جان"}, {"谢谢", "مرسی"}, {"Je t’aime", "دوستت دارم"}, {"Привет", "سلام"},
        {"こんにちは", "روز بخیر"}};
    const V3 before[] = {SLATE, STONE, NAVY, PALE}, after[] = {WHITE, AMBER, ORANGE, WHITE, AMBER};
    int i = 0;
    for (auto& w : words) {
      Chat c;
      c.from = text(w[0]);
      c.to = text(w[1]);
      V2 size{std::max(c.from.w, c.to.w) * EM + .48f, .65f};
      outlines.push_back(chatBubble(size.x, size.y, i % 2 ? .7f : -.7f));
      sizes.push_back(size);
      c.body = r.add(slab(outlines.back(), THICK, .2f, .012f));
      c.before = before[i % 4]; c.lightBefore = i % 4 != 3;
      c.after = after[i % 5];
      heap.push_back(c);
      i++;
    }
    drop();
    for (auto& c : heap) {
      V2 p = pose(c, FLIP + .3).p;
      c.at = FLIP + .02f + .2f * std::sqrt(p.x * p.x + (p.y - 1.6f) * (p.y - 1.6f));
    }

    Shape left = logoUnits(logoBubble().shape(), LOGO_CX);
    teal = r.add(slab(left, .075f, .12f, .0045f));
    amber = r.add(slab(transformed(left, {}, 1, true), .075f, .12f, .0045f));
    Path a;
    a.moveTo(656, 845).curveTo(770, 793, 842, 690, 842, 571).curveTo(842, 452, 770, 349, 656, 294)
        .curveTo(541, 349, 470, 452, 470, 571).curveTo(470, 690, 541, 793, 656, 845);
    lens = r.add(slab(logoUnits(a.shape(), 656), .09f, .1f, .004f));
    eye = r.add(puffy(logoUnits(ellipse(0, LOGO_CY, 26, 37), 0), .5f, 0, .0014f));
    Contour sm;                                        // smile: a thick arc with round ends
    auto arc = [](float k) { return V2{-32 + 64 * k, LOGO_CY + 15 * 4 * k * (1 - k) * .95f}; };
    auto side = [&](float k, float off) { V2 d = arc(k + .01f) - arc(k - .01f); float l = std::hypot(d.x, d.y); return arc(k) + V2{-d.y, d.x} * (off / l); };
    for (int j = 0; j <= 20; j++) sm.push_back(side(j / 20.f, 7.5f));
    for (int j = 1; j < 10; j++) { float b = PI / 2 - j * PI / 10 + .75f; sm.push_back(arc(1) + V2{std::cos(b - 1.5f), std::sin(b - 1.5f)} * 7.5f); }
    for (int j = 20; j >= 0; j--) sm.push_back(side(j / 20.f, -7.5f));
    for (int j = 1; j < 10; j++) { float b = -PI / 2 - j * PI / 10 + .75f; sm.push_back(arc(0) + V2{std::cos(b), std::sin(b)} * 7.5f); }
    smile = r.add(puffy(logoUnits({{sm}}, 0), .6f, 0, .001f));
    dot = r.add(puffy(logoUnits(ellipse(0, LOGO_CY, 23, 23), 0), .45f, 0, .0012f));
    Contour di;                                        // the right bubble's dots are soft diamonds
    for (int j = 0; j < 72; j++) {
      float b = j * 2 * PI / 72, x = std::cos(b), y = std::sin(b), l = std::pow(std::pow(std::abs(x), 1.3f) + std::pow(std::abs(y), 1.3f), -1 / 1.3f);
      di.push_back({x * l * 26, LOGO_CY + y * l * 26});
    }
    diamond = r.add(puffy(logoUnits({{di}}, 0), .45f, 0, .0012f));
    ring = r.add(torus(1, .012f));
    sphere = r.add(ball());
    name = text("زبونک", .8f, .04f, .008f);

    for (auto s : {"سلام", "Hello", "Hola", "你好"}) hero.push_back(text(s, .62f, 0, .009f));
    for (auto s : {"How are you?", "حالتان چطور است؟"}) them.push_back(text(s, .62f, 0, .009f));
    for (auto s : {"خوبم، ممنون!", "I’m good, thanks!"}) you.push_back(text(s, .62f, 0, .009f));

    auto line = [&](const char* s, float y, float size, uint32_t c, float in, float out, Weight w = Weight::Bold) { lines.push_back({Line(s, y, size, c, w), {in, out}}); };
    const uint32_t navy = 0x0F1D33;
    line("هر طرف را نگاه می\u00a0کنید،", 296, 80, navy, -.25f, FLIP - .2f);
    line("یک زبان دیگر می\u00a0شنوید.", 416, 80, 0x0A7C87, .35f, FLIP - .15f);
    line("زبونک همه را", 296, 80, navy, FLIP + .35f, HERO - .25f);
    line("به فارسی تبدیل می\u00a0کند.", 416, 80, 0xFFFFFF, FLIP + .7f, HERO - .2f);
    line("شما فارسی بگویید،", 296, 80, navy, HERO + .25f, TALK - .25f);
    line("آن ها به زبان خودشان می\u00a0شنوند.", 416, 72, navy, HERO + .75f, TALK - .2f);
    line("یک گفتگوی واقعی،", 296, 80, 0xFFFFFF, TALK + .5f, LOGO - .45f);
    line("با هر کسی، هر جای دنیا.", 416, 80, 0xFFB92E, TALK + .95f, LOGO - .4f);
    line("ترجمه همزمان، مکالمه آسان", 1300, 62, navy, LOGO + 1.15f, 99, Weight::SemiBold);
    line("دانلود رایگان", 1392, 44, 0x0A7C87, LOGO + 1.6f, 99, Weight::SemiBold);
  }

  World world(double time) const override {
    float t = float(time);
    World w;
    auto& o = w.objects;

    // ---- backdrop colours: each new one spreads like paint from where things happen
    struct Wash { float at; V3 color, from; };
    const Wash wash[] = {{FLIP, TEAL, {0, 1.6f, 0}}, {HERO, AMBER, {0, 2.7f, 0}}, {TALK, DEEP, {.5f, 3.2f, 0}}, {LOGO, CREAM, {0, 4.2f, 0}}};
    w.set.color = w.set.next = CREAM;
    for (auto& s : wash) if (t > s.at) {
      w.set.color = w.set.next;
      w.set.next = s.color;
      w.set.from = s.from;
      float k = (t - s.at) / 1.15f;
      w.set.radius = 60 * k * k * k + 13 * k + .01f;
    }

    // ---- camera: slow drift, small push on the big hits
    float bump = 0;
    for (float a : {FLIP, HERO, LOGO}) if (t > a) bump += std::exp(-(t - a) * 6) * std::sin((t - a) * 26);
    float side = mix(-1.5f, -.5f, smooth(-1, FLIP, t)) + 1.7f * smooth(FLIP - .3f, HERO, t) - 2.2f * smooth(HERO - .3f, TALK, t) +
                 1.9f * smooth(TALK - .3f, LOGO, t) - 1.f * smooth(LOGO - .5f, END + .8f, t);
    w.cam.height = 7.5f - .35f * smooth(FLIP, HERO, t) + .35f * smooth(HERO - .2f, HERO + .5f, t) - .3f * smooth(TALK, LOGO, t) +
                   .3f * smooth(LOGO - .2f, LOGO + .5f, t) - .12f * bump;
    w.cam.eye = {side * 1.5f, 3.9f, 15};
    w.cam.target = {side * .06f, 2.7f + .03f * bump, 0};

    // ---- the heap
    if (t < HERO + .7f) for (size_t i = 0; i < heap.size(); i++) {
      const Chat& c = heap[i];
      Pose p = pose(c, t);
      if (p.p.y > 8) continue;
      int face;
      float prog = flips(t, {c.at}, .7f), ang = turn(prog, face), lift = std::sin(PI * clamp01(prog));
      V3 at{p.p.x, p.p.y, .75f * lift};
      float roll = p.a;
      if (float b = t - (HERO - .28f); b > 0) {        // burst away, past the camera
        float k = b * b * 16 + b * 1.5f;
        V2 d{p.p.x + .3f * (noise(int(i), 5) - .5f), std::max(p.p.y - 2.3f, .1f)};
        float l = std::max(.35f, std::hypot(d.x, d.y));
        at += V3{d.x / l * k, d.y / l * k, k * (.5f + noise(int(i), 6))};
        roll += (noise(int(i), 7) - .5f) * b * 5;
      }
      Xf x = move(at) * rotZ(roll) * rotY(ang);
      V3 col = mix(c.before, c.after, smooth(.35f, .65f, prog));
      o.push_back({c.body, x, col, .22f});
      bool light = face ? false : c.lightBefore;
      put(o, face ? c.to : c.from, x * move({0, 0, THICK * .97f}), EM, light ? WHITE : NAVY);
    }

    // ---- you (turquoise): alone at first; then listening (three dots) and answering; then half of the logo
    const float LOGO_SIZE = 1.96f, LOGO_Y = 4.2f;
    float meet = easeIn((t - (LOGO - .5f)) / .5f), hit = std::max(0.f, t - LOGO);
    float squash = hit > 0 ? 1 + .16f * std::exp(-hit * 7) * std::sin(hit * 24) : 1;
    if (t > HERO - .1f) {
      float in = spring(t - HERO + .1f, .75f), go = easeInOut((t - TALK + .1f) / .75f);
      float size = mix(3.45f * in, 2.5f, go);
      V3 at = mix({0, 2.6f + .06f * std::sin(t * 2.1f), .3f}, {-.6f, 1.4f + .05f * std::sin(t * 2.f), .35f}, go);
      at = mix(at, {-LOGO_GAP / 2 * LOGO_SIZE, LOGO_Y, 0}, meet);
      size = mix(size, LOGO_SIZE, meet);
      int a, b;
            float p1 = flips(t, {HERO + .7f, HERO + 1.5f, HERO + 2.3f}, .55f), p2 = flips(t, {TALK + .1f, TALK + 2.05f, TALK + 3.2f}, .6f);
      float ang = turn(p1 + p2, a);
      turn(p2, b);
      Xf x = move(at) * rotZ(.03f * std::sin(t * 1.3f) * (1 - meet)) * rotY(ang + .1f * std::sin(t * .9f) * (1 - meet)) * scale(size * squash, size / squash, size);
      o.push_back({teal, x, TEAL, .2f});
      float show = 1 - smooth(LOGO - .45f, LOGO - .15f, t);
      Xf front = x * move({0, 0, .0735f}) * scale(show, show, show);
      const Text& tx = b == 0 ? hero[std::min(a, 3)] : you[std::max(b - 2, 0)];
      if (show > .01f && b == 1) for (int i = 0; i < 3; i++)
        o.push_back({dot, front * move({(i - 1) * .17f, .025f * std::sin(t * 7 - i * .9f), 0}) * scale(1.5f), WHITE, .3f});
      else if (show > .01f) put(o, tx, front, b == 0 ? .3f : .21f, WHITE, .8f);
      if (t > LOGO - .1f) for (int i = 0; i < 3; i++) {
        float k = spring(t - LOGO + .02f - i * .06f, .5f);
        if (k > .01f) o.push_back({dot, x * move({(-266.f + 78.5f * i) / LOGO_W, 0, .0735f}) * scale(k), WHITE, .3f});
      }
    }

    // ---- them (amber)
    if (t > TALK - .05f) {
      float in = spring(t - TALK + .05f, .7f);
      V3 at = mix(V3{.62f + (1 - in) * 4, 3.4f + .05f * std::sin(t * 1.8f + 1), 0}, {LOGO_GAP / 2 * LOGO_SIZE, LOGO_Y, 0}, meet);
      at.z = hit > 0 ? 0 : -.12f * meet - 1.4f * (1 - smooth(TALK + .55f, TALK + 1.2f, t));   // arrives behind the other one
      float size = mix(2.5f, LOGO_SIZE, meet);
      int a;
      float ang = turn(flips(t, {TALK + 1.05f}, .6f), a);
      Xf x = move(at) * rotZ(-.03f * std::sin(t * 1.2f) * (1 - meet)) * rotY(ang - .1f * std::sin(t * .8f + 1) * (1 - meet)) * scale(size * squash, size / squash, size);
      o.push_back({amber, x, AMBER, .2f});
      float show = 1 - smooth(LOGO - .45f, LOGO - .15f, t);
      if (show > .01f) put(o, them[a], x * move({0, 0, .0735f}) * scale(show), .21f, NAVY, .8f);
      if (t > LOGO - .1f) for (int i = 0; i < 3; i++) {
        float k = spring(t - LOGO + .02f - i * .06f, .5f);
        if (k > .01f) o.push_back({diamond, x * move({(110.f + 73 * i) / LOGO_W, 0, .0735f}) * scale(k), WHITE, .3f});
      }
    }

    // ---- where they meet: the smiling face
    if (hit > 0) {
      float k = spring(hit, .55f), s = LOGO_SIZE;
      Xf x = move({0, LOGO_Y, .05f}) * scale(s * mix(.55f, 1, k) * squash, s * mix(.55f, 1, k) / squash, s);
      o.push_back({lens, x, rgb(0xFBFAF7), .22f});
      float blink = 1;
      for (float b : {LOGO + 1.5f, LOGO + 3.3f}) blink -= .92f * std::max(0.f, 1 - std::abs(t - b) / .09f);
      float f = spring(hit - .12f, .5f);
      if (f > .01f) {
        for (float e : {-84.f, 84.f}) o.push_back({eye, x * move({e / LOGO_W, 26 / LOGO_W, .088f}) * scale(f, f * blink, f), NAVY, .18f});
        o.push_back({smile, x * move({0, -42 / LOGO_W, .088f}) * scale(f), NAVY, .18f});
      }
      // the name stands up under it
      float n = spring(hit - .45f, .8f);
      if (n > .01f) o.push_back({name.mesh, move({0, 2.32f - (1 - n) * .5f, .1f}) * rotX(-(1 - n) * 1.45f) * scale(2.35f / name.w * clamp01(n * 3)), NAVY, .2f});
      // and small glossy drops of both colours fly off
      for (int i = 0; i < 34; i++) {
        float a = noise(i, 1) * 2 * PI, v = 3.5f + 5 * noise(i, 2), h = hit;
        V3 p{std::cos(a) * v * h, LOGO_Y + (std::sin(a) * v + 1.6f) * h - 5.5f * h * h, -.4f + (noise(i, 3) * 5 - 1.5f) * h};
        float rad = (.045f + .085f * noise(i, 4)) * smooth(0, .12f, h);
        if (p.y < rad || rad < .002f) continue;
        const V3 cs[] = {TEAL, AMBER, WHITE, ORANGE};
        o.push_back({sphere, move(p) * scale(rad), cs[i % 4], .16f});
      }
    }

    // ---- a ring of sound each time something is said
    auto say = [&](float at, V3 p, float size, V3 color) {
      float k = (t - at) / .95f;
      if (k <= 0 || k >= 1) return;
      float R = size * mix(.45f, 1.12f, easeOut(k)), thin = (1 - k) * 3.2f;
      o.push_back({ring, move(p) * scale(R, R * .9f, R * thin * .6f), color, .25f});
    };
    for (float a : {.3f, 1.0f, 1.8f, 2.6f}) say(HERO + a, {0, 2.6f, -.5f}, 1.95f, WHITE);
    say(TALK + .3f, {.62f, 3.4f, -1.8f}, 1.22f, AMBER);
    say(TALK + 1.4f, {.62f, 3.4f, -.5f}, 1.22f, AMBER);
    for (float a : {2.4f, 3.55f}) say(TALK + a, {-.6f, 1.4f, -.3f}, 1.25f, TEAL);
    return w;
  }

  void overlay(Canvas& c, double t) const override {
    for (auto& [l, at] : lines) l.draw(c, t, at.first, at.second);
    float k = easeOut(float((t - LOGO - 1.75) / .5));
    c.draw(stores, 540, 1450 + (1 - k) * 40, 640, k);
  }
};
}  // namespace

std::unique_ptr<Film> makeFlip(Renderer& r, const std::string& root) { return std::make_unique<Flip>(r, root); }

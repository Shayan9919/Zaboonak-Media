// "Flip": speech bubbles in a bright studio turn over, and the other language becomes yours.
// A bar of the music is 1.6 s; every scene starts on a bar line (score: reels/make_santur_score.py flip).
//   0.0  other languages rain down into a heap        (bars 0-1)
//   3.2  colour spreads, every bubble flips to Farsi  (bars 2-3)
//   6.4  you say it in Farsi, it turns into theirs    (bars 4-5)
//   9.6  a two-way conversation                       (bars 6-8)
//  14.4  the two bubbles meet and become the logo     (bar 9)
#include <btBulletDynamicsCommon.h>

#include "kit.h"

namespace {
constexpr float FLIP = 3.2f, HERO = 6.4f, TALK = 9.6f, LOGO = 14.4f, END = 18.8f;

class Flip : public Film, Brand {
  static constexpr float EM = .345f, THICK = .14f;      // lettering size and half thickness in the heap
  struct Pose { V2 p; float a; };
  struct Chat { int body; Text from, to; V3 before, after; bool lightBefore = true; float at = 0; std::vector<Pose> path; };
  static constexpr double PHYS0 = -1.8, STEP = 1 / 120.;

  Renderer& r;
  std::vector<Chat> heap;
  std::vector<Text> hero, them, you;
  std::vector<std::pair<Line, std::pair<float, float>>> lines;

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

 public:
  Flip(Renderer& r, const std::string& root) : Brand(r, root), r(r) {
    duration = END;
    cover = 5.6;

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

    for (auto s : {"سلام", "Hello", "Hola", "你好"}) hero.push_back(text(s, .62f, 0, .009f));
    for (auto s : {"How are you?", "حالتان چطور است؟"}) them.push_back(text(s, .62f, 0, .009f));
    for (auto s : {"خوبم، ممنون!", "I’m good, thanks!"}) you.push_back(text(s, .62f, 0, .009f));

    const uint32_t navy = 0x0F1D33;
    lines.push_back({Line("هر طرف را نگاه می\u00a0کنید،", 296, 80, navy), {-.25f, FLIP - .2f}});
    lines.push_back({Line("یک زبان دیگر می\u00a0شنوید.", 416, 80, 0x0A7C87), {.35f, FLIP - .15f}});
    lines.push_back({Line("زبونک همه را", 296, 80, navy), {FLIP + .35f, HERO - .25f}});
    lines.push_back({Line("به فارسی تبدیل می\u00a0کند.", 416, 80, 0xFFFFFF), {FLIP + .7f, HERO - .2f}});
    lines.push_back({Line("شما فارسی بگویید،", 296, 80, navy), {HERO + .25f, TALK - .25f}});
    lines.push_back({Line("آن ها به زبان خودشان می\u00a0شنوند.", 416, 72, navy), {HERO + .75f, TALK - .2f}});
    lines.push_back({Line("یک گفتگوی واقعی،", 296, 80, 0xFFFFFF), {TALK + .5f, LOGO - .45f}});
    lines.push_back({Line("با هر کسی، هر جای دنیا.", 416, 80, 0xFFB92E), {TALK + .95f, LOGO - .4f}});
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
    float meet = easeIn((t - (LOGO - .5f)) / .5f), hit = std::max(0.f, t - LOGO);
    float squash = logoSquash(hit);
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

    if (hit > 0) logoFace(o, t, LOGO);

    // ---- a ring of sound each time something is said
    auto say = [&](float at, V3 p, float size, V3 color) { soundRing(o, t - at, p, size, color); };
    for (float a : {.3f, 1.0f, 1.8f, 2.6f}) say(HERO + a, {0, 2.6f, -.5f}, 1.95f, WHITE);
    say(TALK + .3f, {.62f, 3.4f, -1.8f}, 1.22f, AMBER);
    say(TALK + 1.4f, {.62f, 3.4f, -.5f}, 1.22f, AMBER);
    for (float a : {2.4f, 3.55f}) say(TALK + a, {-.6f, 1.4f, -.3f}, 1.25f, TEAL);
    return w;
  }

  void overlay(Canvas& c, double t) const override {
    for (auto& [l, at] : lines) l.draw(c, t, at.first, at.second);
    endCard(c, t, LOGO);
  }
};
}  // namespace

std::unique_ptr<Film> makeFlip(Renderer& r, const std::string& root) { return std::make_unique<Flip>(r, root); }

// SCREAMWARE: the scenes' life. Everything here happens INSIDE the picture - nothing slides, nothing is laid over
// the plate that is not part of it (it replaces High Peaks' layers.js / skyfx.js / scenefx.js: pines, lift, flag, snow,
// northern lights):
//
//   every scene    hacked windows and monitors: a window flickers off and on like a bad tube, or is "hacked" - its
//                  spot colour swaps to a second one behind a few frames of slice tear; a slow drift of xerox dust
//   the city       the billboard glitches between two states; the moon's halo breathes
//   OUTBREAK /     the monitors run scanlines and a rolling bar and throw pixel blocks now and then; the warning
//   ZERO DAY       triangles blink, the server racks' lights twinkle, the jar and the big eye breathe
//   MELTDOWN       the city in violet under forked lightning, a new fork each time, the sky lit by it, thunder after
//
// How: assets/scene/life.json (tools/screamware/install_front.py `life`) lists each plate's lit things as rects in
// plate px, and for each plate one small MASK atlas (life_<plate>.webp): the pixels of those rects that are printed
// in the spot colour. The masks are tinted once (ink black with scanline gaps, white, the scene's second colour) and
// drawn over the plate on ONE canvas at ~30 fps - so only the spot-coloured ink of a screen ever changes, at the
// exact shape it was drawn, and the ink lines round it are never touched.
//
// Desktop only. A phone (window.MOBILE), reduced motion or a hidden tab gets the still plate: no canvas is made.
//
//   SceneLife.start(host)   once, with #bgwall
//   SceneLife.scene(name)   "normal" | "zombie" (OUTBREAK) | "midnight" (ZERO DAY) | "nitro" (MELTDOWN) | "fillup"
//   SceneLife.layout()      the plate moved or changed size
//   SceneLife.surge()       every screen tears at once for a moment (a big win, a bonus trigger)
(function () {
  "use strict";
  const BASE = "assets/scene/";
  const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const OFF = RM || !!window.MOBILE;
  const PW = 3840, PH = 2160;
  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = a => a[Math.floor(Math.random() * a.length)];

  let host = null, root = null, cv = null, g = null, cfg = null, mode = "normal";
  let live = !document.hidden, raf = 0, last = 0, K = 1, surgeUntil = 0;
  let screens = [], tints = null, dust = [], bolt = null, nextBolt = 0;
  const atlasImg = {}, tintCache = {};

  // the plate's box inside host, from host's own computed background (cover / contain, and where it is placed)
  function plateBox() {
    const W = host.clientWidth, H = host.clientHeight, cs = getComputedStyle(host);
    const size = (cs.backgroundSize || "cover").split(",").pop().trim();
    const s = size === "contain" ? Math.min(W / PW, H / PH) : Math.max(W / PW, H / PH);
    const pw = PW * s, ph = PH * s;
    const pos = (cs.backgroundPosition || "50% 50%").split(",").pop().trim().split(/\s+/);
    const at = (v, room) => v.endsWith("%") ? room * parseFloat(v) / 100 : parseFloat(v) || 0;
    return { x: at(pos[0] || "50%", W - pw), y: at(pos[1] || "50%", H - ph), w: pw, h: ph };
  }

  function layout() {
    if (!root) return;
    const b = plateBox();
    Object.assign(root.style, { left: b.x + "px", top: b.y + "px", width: b.w + "px", height: b.h + "px" });
    // drawn at the size it is shown, never above 1920 across: it is scenery
    const w = Math.max(320, Math.min(1920, Math.round(b.w))), h = Math.round(w * PH / PW);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    K = w / PW;
  }

  // one mask atlas, tinted: black with scanline gaps (a tube that is off or dim), white (a hot bar), the second colour
  function tinted(img, colour, gaps) {
    const c = document.createElement("canvas");
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    const x = c.getContext("2d");
    x.drawImage(img, 0, 0);
    x.globalCompositeOperation = "source-in";
    x.fillStyle = colour; x.fillRect(0, 0, c.width, c.height);
    if (gaps) {
      x.globalCompositeOperation = "destination-out";
      x.fillStyle = "rgba(0,0,0,.34)";
      for (let y = 0; y < c.height; y += 3) x.fillRect(0, y, c.width, 1);
    }
    return c;
  }
  function useAtlas(name, alt) {
    const key = name + alt, A = cfg.atlases[name];
    if (tintCache[key]) { tints = tintCache[key]; return; }
    tints = null;
    let im = atlasImg[name];
    const build = () => {
      for (const k of Object.keys(tintCache)) delete tintCache[k];       // only the scene that is up is kept
      tintCache[key] = { off: tinted(im, "#07070a", true), hot: tinted(im, "#ffffff", false), alt: tinted(im, alt, false) };
      const sc = cfg.scenes[mode];
      if (sc && sc.atlas + sc.alt === key) tints = tintCache[key];
    };
    if (im && im.complete && im.naturalWidth) { build(); return; }
    if (!im) { im = atlasImg[name] = new Image(); im.decoding = "async"; im.src = BASE + A.src; }
    im.addEventListener("load", build, { once: true });
  }

  function seed() {
    const sc = cfg.scenes[mode] || cfg.scenes.normal, A = cfg.atlases[sc.atlas];
    const now = performance.now();
    screens = A.screens.map(s => {
      const o = { k: s.k, r: s.r, a: s.a, next: now + rand(600, 9000), ev: null, ph: rand(0, 6.28), sp: rand(.8, 1.3) };
      if (s.k === "led") o.cells = Array.from({ length: 9 }, () => ({ x: rand(0, .8), y: rand(0, .85), w: rand(.1, .3), h: rand(.06, .16), per: rand(260, 1500), ph: rand(0, 6.28) }));
      return o;
    });
    useAtlas(sc.atlas, sc.alt);
    bolt = null; nextBolt = now + rand(900, 2600);
  }
  function seedDust() {
    dust = Array.from({ length: 46 }, () => ({ x: rand(0, PW), y: rand(0, PH), vx: rand(-14, 14), vy: rand(-9, 5), s: rand(3, 9),
      a: rand(.1, .42), ph: rand(0, 6.28), dark: Math.random() < .25 }));
  }

  // rows y0..y1 (0..1) of a screen from a tinted atlas, shifted dx plate px; a block of it (fx, fy, fw, fh in 0..1)
  function put(t, s, alpha, y0 = 0, y1 = 1, dx = 0) {
    if (alpha <= .01 || y1 <= y0) return;
    const r = s.r, a = s.a;
    g.globalAlpha = Math.min(1, alpha);
    g.drawImage(t, a[0], a[1] + a[3] * y0, a[2], a[3] * (y1 - y0), r[0] + dx, r[1] + r[3] * y0, r[2], r[3] * (y1 - y0));
  }
  function block(t, s, alpha, fx, fy, fw, fh) {
    const r = s.r, a = s.a;
    g.globalAlpha = Math.min(1, alpha);
    g.drawImage(t, a[0] + a[2] * fx, a[1] + a[3] * fy, a[2] * fw, a[3] * fh, r[0] + r[2] * fx, r[1] + r[3] * fy, r[2] * fw, r[3] * fh);
  }
  // a few frames of tear: slices of the second colour and of black, knocked sideways
  function tear(s, strength = 1) {
    const n = 3 + Math.floor(Math.random() * 4);
    for (let i = 0; i < n; i++) {
      const y0 = Math.random() * .9, h = rand(.04, .22);
      put(Math.random() < .6 ? tints.alt : tints.off, s, rand(.6, 1), y0, Math.min(1, y0 + h), rand(-26, 26) * strength);
    }
  }

  // ---- what each kind of screen does this frame
  const FLICK = [[1, 70], [0, 50], [1, 110], [0, 40], [.7, 60], [0, 90], [1, 50], [0, 0]];
  function startEvent(s, now) {
    const r = Math.random();
    // a hacked screen shows the scene's SECOND colour only for a moment: the plate stays one spot colour, the other
    // is a flash of interference (it sat there for up to 3 s and the green city read as green-and-pink)
    if (s.k === "bill") s.ev = r < .7 ? { type: "hack", t0: now, hold: rand(320, 800) } : { type: "flick", t0: now };
    else if (r < .5) s.ev = { type: "flick", t0: now };
    else if (r < .8) s.ev = { type: "hack", t0: now, hold: rand(220, 650) };
    else s.ev = { type: "dark", t0: now, hold: rand(1200, 4200) };
  }
  function drawWin(s, now) {
    if (!s.ev) {
      if (now > s.next) startEvent(s, now);
      return;
    }
    const e = s.ev, t = now - e.t0;
    let done = false;
    if (e.type === "flick") {
      let acc = 0, a = 0;
      done = true;
      for (const [al, ms] of FLICK) { if (t < acc + ms) { a = al; done = false; break; } acc += ms; }
      if (!done) put(tints.off, s, a);
    } else if (e.type === "hack") {
      const IN = 150;
      if (t < IN) tear(s);
      else if (t < IN + e.hold) {
        put(tints.alt, s, .92);
        if (s.k === "bill" && Math.random() < .07) tear(s, .6);
      } else if (t < IN * 2 + e.hold) tear(s);
      else done = true;
    } else {
      if (t < e.hold) put(tints.off, s, .88);
      else if (t < e.hold + 260) put(tints.off, s, Math.random() < .5 ? .9 : 0);      // it sputters back
      else done = true;
    }
    if (done) { s.ev = null; s.next = now + (s.k === "bill" ? rand(3500, 9000) : rand(3500, 15000)); }
  }
  function drawCrt(s, now) {
    put(tints.off, s, .2 + .07 * Math.sin(now / 90 + s.ph) + .05 * Math.random());         // scanlines, a nervous tube
    const bh = .16, y = ((now / 2600 * s.sp + s.ph) % (1 + bh)) - bh;                       // the rolling bar
    put(tints.hot, s, .34, Math.max(0, y), Math.min(1, y + bh));
    if (!s.ev && now > s.next) s.ev = { t0: now, life: rand(110, 260), bl: Array.from({ length: 3 + Math.floor(Math.random() * 4) },
      () => [rand(0, .8), rand(0, .85), rand(.12, .38), rand(.05, .16)]), roll: Math.random() < .25 };
    if (s.ev) {
      if (now - s.ev.t0 > s.ev.life) { s.ev = null; s.next = now + rand(1400, 6500); }
      else if (s.ev.roll) tear(s, .7);
      else for (const b of s.ev.bl) block(Math.random() < .7 ? tints.alt : tints.off, s, .95, b[0], b[1], b[2], b[3]);
    }
  }
  function drawLed(s, now) {
    for (const c of s.cells) if (Math.sin(now / c.per + c.ph) > .1) block(tints.off, s, .92, c.x, c.y, c.w, c.h);
  }
  function drawScreens(now) {
    const surging = now < surgeUntil;
    for (const s of screens) {
      if (surging && s.k !== "led") { tear(s, 1.4); continue; }
      if (s.k === "win" || s.k === "bill") drawWin(s, now);
      else if (s.k === "crt") drawCrt(s, now);
      else if (s.k === "led") drawLed(s, now);
      else if (s.k === "glow") put(tints.hot, s, .13 + .12 * Math.sin(now / 1300 * s.sp + s.ph));
      else if (s.k === "blink") { if (Math.sin(now / 520 + s.ph) > .25) put(tints.off, s, .82); }
    }
    g.globalAlpha = 1;
  }

  // ---- MELTDOWN's lightning: a fork from the top of the sky, new each time
  function fork(x, y, yEnd, spread, n) {
    const pts = [[x, y]];
    let vx = rand(-1, 1) * spread;
    for (let i = 1; i <= n; i++) {
      vx = vx * .55 + rand(-1, 1) * spread;
      x += vx; y += (yEnd - pts[0][1]) / n * rand(.7, 1.3);
      pts.push([x, y]);
    }
    return pts;
  }
  function strike(now, L) {
    const x = rand(L.x[0], L.x[1]), main = fork(x, -20, rand(L.y[1] * .5, L.y[1]), 150, 12);
    const arms = [];
    for (let i = 0; i < 2 + Math.floor(Math.random() * 3); i++) {
      const p = main[2 + Math.floor(Math.random() * 7)];
      arms.push(fork(p[0], p[1], p[1] + rand(180, 520), 110, 5));
    }
    bolt = { t0: now, main, arms, life: rand(380, 560), again: Math.random() < .3 };
    if (typeof window.sfx === "function" && Math.random() < .7) {      // its thunder, a moment after, from where it struck
      setTimeout(() => { try { window.sfx("thunder", rand(.9, 1.12), { vol: rand(.45, .85), pan: (x / PW - .5) * 1.3 }); } catch (e) { /* no sound is no harm */ } }, rand(140, 460));
    }
  }
  function drawBolt(now, L, spot) {
    if (!bolt) {
      if (now > nextBolt) strike(now, L);
      return;
    }
    const t = now - bolt.t0;
    if (t > bolt.life) {
      nextBolt = now + (bolt.again ? rand(120, 260) : rand(2400, 7800));
      bolt = null;
      return;
    }
    const env = t < 60 ? 1 : t < 115 ? .22 : t < 200 ? .95 : Math.max(0, 1 - (t - 200) / (bolt.life - 200));
    g.globalAlpha = .17 * env; g.fillStyle = spot; g.fillRect(0, 0, PW, PH * .8);        // the sky takes its light
    const line = (pts, w, col, a) => {
      g.globalAlpha = a * env; g.strokeStyle = col; g.lineWidth = w; g.lineJoin = "miter"; g.lineCap = "round";
      g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
      g.stroke();
    };
    for (const [pts, k] of [[bolt.main, 1], ...bolt.arms.map(a => [a, .55])]) {
      line(pts, 46 * k, spot, .22); line(pts, 20 * k, spot, .6); line(pts, 8 * k, "#ffffff", 1);
    }
    g.globalAlpha = 1;
  }

  function draw(now, dt) {
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, cv.width, cv.height);
    if (!cfg) return;
    g.setTransform(K, 0, 0, K, 0, 0);
    const sc = cfg.scenes[mode] || cfg.scenes.normal;
    if (sc.moon) {                                             // the halo breathes
      const [mx, my, mr] = sc.moon, b = .5 + .5 * Math.sin(now / 2700);
      const rg = g.createRadialGradient(mx, my, mr * .85, mx, my, mr * (1.9 + .5 * b));
      rg.addColorStop(0, sc.spot + "55"); rg.addColorStop(.35, sc.spot + "22"); rg.addColorStop(1, sc.spot + "00");
      g.globalAlpha = .55 + .45 * b; g.fillStyle = rg;
      g.fillRect(mx - mr * 2.6, my - mr * 2.6, mr * 5.2, mr * 5.2);
      g.globalAlpha = 1;
    }
    if (sc.lightning) drawBolt(now, sc.lightning, sc.spot);
    if (tints) drawScreens(now);
    for (const d of dust) {                                    // xerox dust, adrift
      d.x += d.vx * dt; d.y += d.vy * dt;
      if (d.x < -20) d.x = PW + 10; else if (d.x > PW + 20) d.x = -10;
      if (d.y < -20) d.y = PH + 10; else if (d.y > PH + 20) d.y = -10;
      g.globalAlpha = d.a * (.55 + .45 * Math.sin(now / 900 + d.ph));
      g.fillStyle = d.dark ? "#0b0b0d" : "#f4f1e8";
      g.fillRect(d.x, d.y, d.s, d.s * (.6 + .4 * Math.sin(d.ph)));
    }
    g.globalAlpha = 1;
  }

  function step(t) {
    raf = 0;
    if (!live) return;
    if (t - last >= 30 || !last) { draw(t, Math.min(.1, (t - (last || t)) / 1000)); last = t; }   // ~30 fps is plenty for scenery
    raf = requestAnimationFrame(step);
  }
  const kick = () => { if (!raf && live && root) raf = requestAnimationFrame(step); };

  function start(h) {
    if (OFF || root || !h) return;
    host = h;
    root = document.createElement("div");
    root.id = "scenelife";
    root.setAttribute("aria-hidden", "true");
    Object.assign(root.style, { position: "absolute", pointerEvents: "none", zIndex: "5" });
    cv = document.createElement("canvas");
    Object.assign(cv.style, { width: "100%", height: "100%", display: "block" });
    root.appendChild(cv);
    host.appendChild(root);
    g = cv.getContext("2d");
    seedDust();
    layout();
    if (typeof ResizeObserver === "function") new ResizeObserver(layout).observe(host);
    document.addEventListener("visibilitychange", () => { live = !document.hidden; last = 0; kick(); });
    fetch(BASE + "life.json").then(r => r.json()).then(c => { cfg = c; seed(); }).catch(() => {});
    kick();
  }
  function scene(name) {
    mode = name;
    if (!root) return;
    if (cfg) { if (!cfg.scenes[mode]) mode = "normal"; seed(); }
    if (root.parentElement === host) host.appendChild(root);   // stay over a bonus plate laid in after us
  }
  function surge(ms = 420) { surgeUntil = performance.now() + ms; }

  window.SceneLife = { start, layout, scene, surge, get on() { return !!root; } };
})();

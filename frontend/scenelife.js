// SCREAMWARE: the scenes' life. Everything here happens INSIDE the picture, in the comic ink of the plate: one canvas
// laid exactly over the plate (#bgwall's background, cover-fitted), drawn at ~30 fps on a desktop.
//
//   every scene    hacked windows and monitors flicker, get "hacked" to a second colour, roll; xerox dust drifts; a
//                  photocopy grain shimmers; now and then the whole scene tears (slices of the plate knocked sideways
//                  - never in a round; surge() is the page asking for one)
//   the city       halftone ink clouds drift in two depths (in front of the moon, behind the billboard and the roofs);
//   (+ MELTDOWN)   two searchlights sweep the sky from behind the roofs; a drone or a police chopper crosses, hangs
//                  by the moon and scans; hex "data rain" falls in the sky; the billboard face glitches all the time
//                  (scanlines, a rolling bar, RGB split, slice tears, a V-hold roll, a negative flash) under stuttering
//                  floodlights; the CCTV cameras' tally lights blink; sparks run along the power lines; the street
//                  lamps and the far city twinkle; the chimney smokes. MELTDOWN: a storm - faster, lower clouds, rain,
//                  and forked lightning behind the roofs with the sky lit by it.
//   OUTBREAK /     the giant eye looks round and blinks (its iris moves over its own painted-in white, a lid comes
//   DATA DUMP      down); the eye on the CRT does too; the hypno CRT's spiral turns; a cursor clicks the pop-ups'
//                  buttons; the starbursts pop, the bolt flashes; the dish sends signal rings; the reaper's eyes
//                  light; the scythe and the goggles glint; bubbles rise in the jar; the screamer sweats; a torn
//                  corner lifts in the draught
//   ZERO DAY       the hanging lamps swing with their light; the big lamp stutters; the rack LEDs chase and blink;
//                  the skull monitors black out in sequence and a scan sweeps across them; the mug steams; the
//                  starbursts pop, the bolt flashes
//
// Data: assets/scene/life.json (tools/screamware/install_front.py `life`: the windows / monitors and their spot-colour
// masks) and assets/scene/life2.json + motion_<scene>.webp + sky_city.webp (tools/screamware/scene_motion.py: every
// moving thing's place, read off the plates, and the cut-outs of the plate's own pixels). Nothing is generated art.
//
// A phone (window.MOBILE) gets the still plate: no canvas is made. Reduced motion: one still frame. Hidden tab: paused.
//
//   SceneLife.start(host)   once, with #bgwall
//   SceneLife.scene(name)   "normal" | "zombie" (OUTBREAK) | "midnight" (ZERO DAY) | "nitro" (MELTDOWN) | "fillup"
//   SceneLife.layout()      the plate moved or changed size
//   SceneLife.surge(ms)     every screen tears at once and the scene tears with them (a big win, a bonus trigger)
(function () {
  "use strict";
  const BASE = "assets/scene/";
  const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const OFF = !!window.MOBILE;
  const PW = 3840, PH = 2160, SKYROWS = 1800, SPR = .5;      // SPR: sprite px per plate px
  const TAU = Math.PI * 2, DEG = Math.PI / 180;
  const INK = "#0B0B0D", PAPER = "#F4F1E8", RED = "#FF3B2F";
  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
  const easeIO = t => t < .5 ? 2 * t * t : 1 - (-2 * t + 2) * (-2 * t + 2) / 2;
  const mk = (w, h) => { const c = document.createElement("canvas"); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
  const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
  const qpt = (q, t) => { const u = 1 - t; return [u * u * q[0] + 2 * u * t * q[2] + t * t * q[4], u * u * q[1] + 2 * u * t * q[3] + t * t * q[5]]; };

  let host = null, root = null, cv = null, g = null, cfg = null, cfg2 = null, mode = "normal";
  let live = !document.hidden, raf = 0, last = 0, K = 1, surgeUntil = 0, calm = RM;
  let screens = [], swapped = [], tints = null, dust = [], bolt = null, nextBolt = 0;
  const atlasImg = {}, tintCache = {};
  // this scene's motion: its config, geometry, parts table, cut-out atlas, the sky mask, the small plate, sprites
  let S = null, G = null, P = null, atlas = null, skyImg = null, small = null, spr = null, st = null;
  let skyCv = null, skyG = null;
  const perf = [];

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
    const sh = Math.ceil(SKYROWS * K);
    if (skyCv && (skyCv.width !== w || skyCv.height !== sh)) { skyCv.width = w; skyCv.height = sh; }
    if (RM) paintStill();
  }

  // ------------------------------------------------------------------ the windows and monitors (life.json)
  // one mask atlas, tinted: black with scanline gaps (a tube that is off or dim), white (a hot bar), the second colour
  function tinted(img, colour, gaps) {
    const c = mk(img.naturalWidth, img.naturalHeight), x = c.getContext("2d");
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
      if (RM) paintStill();
    };
    if (im && im.complete && im.naturalWidth) { build(); return; }
    if (!im) { im = atlasImg[name] = new Image(); im.decoding = "async"; im.src = BASE + A.src; }
    im.addEventListener("load", build, { once: true });
  }
  // a screen the new motion redraws itself (the spiral, the eyes) is left out of the old flicker
  function inSpiral(r) {
    const cx = r[0] + r[2] / 2, cy = r[1] + r[3] / 2, p = G.spiral.poly;
    return cx > p[0][0] && cx < p[1][0] && cy > p[0][1] && cy < p[2][1];
  }
  function replaced(r) {
    if (!G) return false;
    const cx = r[0] + r[2] / 2, cy = r[1] + r[3] / 2;
    if (G.spiral && inSpiral(r)) return true;
    if (G.eyes) for (const e of G.eyes) if (Math.hypot(cx - e.c[0], cy - e.c[1]) < e.r * 1.6) return true;
    return false;
  }
  function seedScreens() {
    const sc = cfg.scenes[mode] || cfg.scenes.normal, A = cfg.atlases[sc.atlas];
    const now = performance.now();
    swapped = A.screens.filter(s => s.k === "crt" && replaced(s.r) && !(G && G.spiral && inSpiral(s.r))).map(s => {
      const p = new Path2D(); p.rect(s.r[0], s.r[1], s.r[2], s.r[3]); return { r: s.r, path: p, ph: rand(0, 1) };
    });
    screens = A.screens.filter(s => !replaced(s.r)).map(s => {
      const o = { k: s.k, r: s.r, a: s.a, next: now + rand(300, 4000), ev: null, ph: rand(0, 6.28), sp: rand(.8, 1.3) };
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
  function putCols(t, s, alpha, x0, x1) {
    if (alpha <= .01 || x1 <= x0) return;
    const r = s.r, a = s.a;
    g.globalAlpha = Math.min(1, alpha);
    g.drawImage(t, a[0] + a[2] * x0, a[1], a[2] * (x1 - x0), a[3], r[0] + r[2] * x0, r[1], r[2] * (x1 - x0), r[3]);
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

  const FLICK = [[1, 70], [0, 50], [1, 110], [0, 40], [.7, 60], [0, 90], [1, 50], [0, 0]];
  function startEvent(s, now) {
    const r = Math.random();
    // a hacked screen shows the scene's SECOND colour only for a moment: the plate stays one spot colour, the other
    // is a flash of interference
    if (s.k === "bill") s.ev = r < .7 ? { type: "hack", t0: now, hold: rand(320, 800) } : { type: "flick", t0: now };
    else if (r < .4) s.ev = { type: "flick", t0: now };
    else if (r < .65) s.ev = { type: "hack", t0: now, hold: rand(220, 650) };
    else if (r < .85) s.ev = { type: "roll", t0: now, hold: rand(900, 1800) };       // a scan bar runs down it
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
    } else if (e.type === "roll") {
      if (t < e.hold) {
        put(tints.off, s, .32);
        const bh = .22, y = (t / e.hold) * (1 + bh) - bh;
        put(tints.hot, s, .5, Math.max(0, y), Math.min(1, y + bh));
      } else done = true;
    } else {
      if (t < e.hold) put(tints.off, s, .88);
      else if (t < e.hold + 260) put(tints.off, s, Math.random() < .5 ? .9 : 0);      // it sputters back
      else done = true;
    }
    // something is always happening somewhere: windows come round again in 2-8 s
    if (done) { s.ev = null; s.next = now + (s.k === "bill" ? rand(3000, 7000) : rand(2000, 8000)); }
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
      if (calm) { if (s.k === "crt") put(tints.off, s, .22); continue; }
      if (surging && s.k !== "led") { tear(s, 1.4); continue; }
      if (s.k === "win" || s.k === "bill") drawWin(s, now);
      else if (s.k === "crt") drawCrt(s, now);
      else if (s.k === "led") drawLed(s, now);
      else if (s.k === "glow") put(tints.hot, s, .13 + .12 * Math.sin(now / 1300 * s.sp + s.ph));
      else if (s.k === "blink") { if (Math.sin(now / 520 + s.ph) > .25) put(tints.off, s, .82); }
    }
    g.globalAlpha = 1;
  }

  // ------------------------------------------------------------------ sprites (built once per scene, in code)
  function sprite(wP, hP, fn) {
    const c = mk(wP * SPR, hP * SPR), x = c.getContext("2d");
    x.scale(SPR, SPR);
    fn(x, wP, hP);
    c.pw = wP; c.ph = hP;          // its size in plate px
    return c;
  }
  // a halftone cone (a searchlight, a lamp's light): dots that shrink along it and toward its edges, pointing +x
  // from (0, ph / 2)
  function wedge(len, half, col, o) {
    const t = Math.tan(half * DEG), hw = len * t + 8;
    return sprite(len, hw * 2, (x) => {
      x.fillStyle = col;
      const p = o.pitch, cy = hw;
      for (let u = p * .5, row = 0; u < len; u += p, row++) {
        const w = u * t + 3, f = u / len;
        for (let v = -w + (row & 1 ? p / 2 : 0); v <= w; v += p) {
          const a = Math.abs(v) / w;
          const r = o.r * Math.pow(1 - f, o.fall) * (1 - a * a * a) * (1 + (o.core || 0) * (1 - f) * (1 - f));
          if (r < .6) continue;
          x.beginPath(); x.arc(u, cy + v, r, 0, TAU); x.fill();
        }
      }
    });
  }
  // a halftone glow: a disc of dots, big in the middle
  function halo(R, col, p = 7, rmax = 3.4) {
    return sprite(R * 2, R * 2, (x) => {
      x.fillStyle = col;
      for (let y = -R; y <= R; y += p) for (let xx = -R + ((Math.round(y / p) & 1) ? p / 2 : 0); xx <= R; xx += p) {
        const d = Math.hypot(xx, y) / R;
        if (d >= 1) continue;
        const r = rmax * Math.pow(1 - d, 1.3);
        if (r < .5) continue;
        x.beginPath(); x.arc(R + xx, R + y, r, 0, TAU); x.fill();
      }
    });
  }
  // an ink cloud: round puffs heaped on a flat base (big in the middle), each with its own moon-lit top in Ben-Day
  // dots and an ink line over it, the heap rimmed in the paper's colour
  function cloud(w, h, storm, rim) {
    return sprite(w, h, (x) => {
      const L = [], base = h * .92, n = 7 + Math.floor(rand(0, 5));
      for (let i = 0; i < n; i++) {
        const f = (i + rand(.2, .8)) / n, bell = Math.sin(f * Math.PI);
        const r = h * (.13 + .24 * bell * rand(.75, 1.1));
        const cy = base - r * rand(.6, .9) - bell * h * rand(0, .2);
        L.push([w * (.06 + .88 * f), cy, Math.min(r * rand(1.15, 1.55), w * .16), r]);
      }
      // a few on top, the back row
      for (let i = 0, m = 1 + Math.floor(rand(0, 3)); i < m; i++) {
        const f = rand(.3, .7), r = h * rand(.16, .24);
        L.push([w * f, base - h * rand(.5, .62), r * rand(1.1, 1.4), r]);
      }
      L.sort((a, b) => a[1] - b[1]);                                  // back (higher) first, the base row in front
      const all = new Path2D();
      for (const [cx, cy, rx, ry] of L) all.ellipse(cx, cy, rx, ry, 0, 0, TAU);
      all.rect(w * .08, base - h * .12, w * .84, h * .12);
      x.strokeStyle = rim; x.lineWidth = 7; x.stroke(all);             // the outer half of this is the rim
      x.fillStyle = storm ? "#100d16" : INK; x.fill(all);
      const dot = storm ? "rgba(214,206,232,.8)" : PAPER, p = 8, rmax = storm ? 3.1 : 3.6;
      for (const [cx, cy, rx, ry] of L) {
        const lobe = new Path2D(); lobe.ellipse(cx, cy, rx, ry, 0, 0, TAU);
        x.fillStyle = storm ? "#100d16" : INK; x.fill(lobe);
        x.save(); x.clip(lobe); x.fillStyle = dot;
        for (let y = cy - ry, row = 0; y < Math.min(base, cy + ry); y += p * .87, row++) {
          const r = rmax * Math.pow(clamp(1 - (y - (cy - ry)) / (ry * 1.75)), .9);
          if (r < .55) continue;
          for (let xx = cx - rx + (row & 1 ? p / 2 : 0); xx < cx + rx; xx += p) { x.beginPath(); x.arc(xx, y, r, 0, TAU); x.fill(); }
        }
        x.restore();
        x.strokeStyle = INK; x.lineWidth = 3.5;                        // its top edge in ink, over the puff behind
        x.beginPath(); x.ellipse(cx, cy, rx, ry, 0, Math.PI * 1.1, Math.PI * 1.9); x.stroke();
      }
    });
  }
  // a surveillance drone / a police chopper, ink with a paper rim, facing +x
  function flyerSprite(kind, spot) {
    if (kind === "drone") return sprite(300, 140, (x) => {
      x.lineJoin = "round"; x.lineCap = "round";
      const body = () => {
        x.beginPath(); x.ellipse(150, 64, 62, 22, 0, 0, TAU);
        x.moveTo(96, 60); x.lineTo(40, 46); x.moveTo(204, 60); x.lineTo(260, 46);
        x.moveTo(110, 70); x.lineTo(62, 76); x.moveTo(190, 70); x.lineTo(238, 76);
      };
      x.strokeStyle = PAPER; x.lineWidth = 16; body(); x.stroke();
      x.fillStyle = INK; x.strokeStyle = INK; x.lineWidth = 9; body(); x.stroke();
      x.beginPath(); x.ellipse(150, 64, 62, 22, 0, 0, TAU); x.fill();
      for (const [cx, cy, rx] of [[40, 42, 34], [260, 42, 34], [62, 74, 30], [238, 74, 30]]) {  // the rotors, a blur
        x.strokeStyle = rgba(PAPER, .75); x.lineWidth = 3; x.beginPath(); x.ellipse(cx, cy, rx, 6, 0, 0, TAU); x.stroke();
        x.fillStyle = rgba(PAPER, .18); x.fill();
      }
      x.fillStyle = INK; x.strokeStyle = PAPER; x.lineWidth = 3;                // the camera pod
      x.beginPath(); x.arc(150, 96, 17, 0, TAU); x.fill(); x.stroke();
      x.fillStyle = spot; x.beginPath(); x.arc(152, 98, 7, 0, TAU); x.fill();
    });
    return sprite(420, 170, (x) => {
      x.lineJoin = "round"; x.lineCap = "round";
      const body = () => {
        x.beginPath();
        x.moveTo(300, 70); x.bezierCurveTo(350, 70, 372, 92, 370, 112); x.bezierCurveTo(366, 132, 330, 138, 280, 136);
        x.lineTo(200, 132); x.lineTo(130, 104); x.lineTo(40, 96); x.lineTo(20, 66); x.lineTo(36, 64); x.lineTo(56, 84);
        x.lineTo(150, 86); x.bezierCurveTo(190, 70, 240, 66, 300, 70); x.closePath();
      };
      x.strokeStyle = PAPER; x.lineWidth = 9; body(); x.stroke();
      x.fillStyle = INK; body(); x.fill();
      x.strokeStyle = INK; x.lineWidth = 6;                                     // skids, mast
      x.beginPath(); x.moveTo(214, 152); x.lineTo(352, 152); x.moveTo(240, 136); x.lineTo(236, 152); x.moveTo(320, 136); x.lineTo(324, 152);
      x.moveTo(268, 70); x.lineTo(268, 52); x.stroke();
      x.strokeStyle = PAPER; x.lineWidth = 2.5; x.stroke();
      x.fillStyle = rgba(spot, .9);                                              // the canopy glass
      x.beginPath(); x.moveTo(318, 78); x.bezierCurveTo(346, 80, 360, 96, 358, 110); x.lineTo(322, 108); x.closePath(); x.fill();
      x.fillStyle = spot; x.fillRect(176, 106, 92, 9);                         // a stripe down its side
      x.strokeStyle = rgba(PAPER, .8); x.lineWidth = 4;                          // the rotors, a blur
      x.beginPath(); x.ellipse(268, 48, 170, 8, 0, 0, TAU); x.stroke();
      x.fillStyle = rgba(PAPER, .16); x.fill();
      x.beginPath(); x.arc(32, 66, 24, 0, TAU); x.stroke();
    });
  }
  const ARROW = ["X", "XX", "X.X", "X..X", "X...X", "X....X", "X.....X", "X......X", "X.......X", "X........X",
    "X.....XXXXX", "X..X..X", "X.X X..X", "XX  X..X", "X    X..X", "     X..X", "      XX"];
  function cursorSprite() {
    const c = 8;
    return sprite(12 * c + 8, ARROW.length * c + 8, (x) => {
      ARROW.forEach((row, j) => [...row].forEach((ch, i) => {
        if (ch === " ") return;
        x.fillStyle = INK; x.fillRect(i * c + 5, j * c + 5, c, c);              // a hard drop shadow
      }));
      ARROW.forEach((row, j) => [...row].forEach((ch, i) => {
        if (ch === " ") return;
        x.fillStyle = ch === "X" ? INK : PAPER; x.fillRect(i * c, j * c, c, c);
      }));
    });
  }
  function glyphSheet(spot) {
    const CH = "0123456789ABCDEF", W = 15, H = 20, c = mk(W * 16, H * 2), x = c.getContext("2d");
    x.font = "bold 18px Consolas, 'Courier New', monospace"; x.textAlign = "center"; x.textBaseline = "middle";
    for (let i = 0; i < 16; i++) {
      x.fillStyle = spot; x.fillText(CH[i], i * W + W / 2, H / 2 + 1);
      x.fillStyle = "#ffffff"; x.fillText(CH[i], i * W + W / 2, H + H / 2 + 1);
    }
    c.gw = W; c.gh = H;
    return c;
  }
  // the hypno CRT's spiral: arms of the spot colour on ink, a little toner
  function spiralSprite(R, arms, spot) {
    return sprite(R * 2, R * 2, (x) => {
      x.fillStyle = INK; x.fillRect(0, 0, R * 2, R * 2);
      x.translate(R, R);
      const b = .23, th = Math.log(R * 1.05 / 3) / b, per = TAU / arms;
      x.fillStyle = spot;
      for (let k = 0; k < arms; k++) {
        const ph = k * per;
        x.beginPath();
        for (let t = 0; t <= th; t += .05) { const r = 3 * Math.exp(b * t); x.lineTo(Math.cos(t + ph) * r, Math.sin(t + ph) * r); }
        for (let t = th; t >= 0; t -= .05) { const r = 3 * Math.exp(b * t); x.lineTo(Math.cos(t + ph + per * .5) * r, Math.sin(t + ph + per * .5) * r); }
        x.closePath(); x.fill();
      }
      x.fillStyle = rgba(INK, .55);
      for (let i = 0; i < 160; i++) { const a = rand(0, TAU), r = rand(10, R); x.beginPath(); x.arc(Math.cos(a) * r, Math.sin(a) * r, rand(1, 3), 0, TAU); x.fill(); }
      x.fillStyle = INK; x.beginPath(); x.arc(0, 0, 7, 0, TAU); x.fill();
    });
  }
  function star(r, col, edge) {
    return sprite(r * 2 + 8, r * 2 + 8, (x) => {
      x.translate(r + 4, r + 4);
      x.beginPath();
      for (let i = 0; i < 16; i++) { const a = i / 16 * TAU, rr = i & 1 ? r * .38 : r * (i % 4 === 0 ? 1 : .7); x.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
      x.closePath();
      x.lineJoin = "round"; x.strokeStyle = edge; x.lineWidth = 5; x.stroke();
      x.fillStyle = col; x.fill();
    });
  }
  function puffSprite() {
    return sprite(100, 100, (x) => {
      x.save(); x.beginPath(); x.arc(50, 50, 46, 0, TAU); x.clip();
      x.fillStyle = rgba(PAPER, .95);
      for (let y = 4, row = 0; y < 100; y += 9, row++) for (let xx = row & 1 ? 5 : 0; xx < 100; xx += 10) {
        const d = Math.hypot(xx - 38, y - 36) / 62, r = 5.4 * (1 - d * .8);
        if (r > .6) { x.beginPath(); x.arc(xx, y, r, 0, TAU); x.fill(); }
      }
      x.restore();
      x.strokeStyle = rgba(PAPER, .75); x.lineWidth = 4; x.beginPath(); x.arc(50, 50, 45, -2.8, -.3); x.stroke();
    });
  }
  function tintPart(name, colour) {
    const p = P[name];
    if (!p || !atlas) return null;
    const c = mk(p[2], p[3]), x = c.getContext("2d");
    x.drawImage(atlas, p[0], p[1], p[2], p[3], 0, 0, p[2], p[3]);
    x.globalCompositeOperation = "source-in"; x.fillStyle = colour; x.fillRect(0, 0, p[2], p[3]);
    return c;
  }
  function patterns() {
    // grain: toner specks, ink and paper
    const gr = mk(180, 180), gx = gr.getContext("2d");
    for (let i = 0; i < 260; i++) { gx.fillStyle = rgba(INK, rand(.25, .6)); gx.fillRect(rand(0, 180), rand(0, 180), rand(1, 2.4), rand(1, 2.4)); }
    for (let i = 0; i < 150; i++) { gx.fillStyle = rgba(PAPER, rand(.12, .32)); gx.fillRect(rand(0, 180), rand(0, 180), rand(1, 2), rand(1, 2)); }
    const sl = mk(1, 3), sx = sl.getContext("2d");
    sx.fillStyle = "rgba(0,0,0,.3)"; sx.fillRect(0, 0, 1, 1);
    const dots = mk(9, 9), dx = dots.getContext("2d");
    dx.fillStyle = INK; dx.beginPath(); dx.arc(4.5, 4.5, 1.6, 0, TAU); dx.fill();
    const dp = g.createPattern(dots, "repeat");
    dp.setTransform(new DOMMatrix([2.2, 0, 0, 2.2, 0, 0]));          // a Ben-Day screen ~20 plate px apart
    return { grain: g.createPattern(gr, "repeat"), scan: g.createPattern(sl, "repeat"), dots: dp };
  }
  function rainTile(n, len, alpha) {
    const c = mk(220, 220), x = c.getContext("2d");
    x.strokeStyle = rgba(PAPER, alpha); x.lineWidth = 1.2; x.lineCap = "round";
    for (let i = 0; i < n; i++) {
      const px = rand(0, 220), py = rand(0, 220), l = rand(len * .6, len);
      for (const ox of [-220, 0, 220]) for (const oy of [-220, 0, 220]) { x.beginPath(); x.moveTo(px + ox, py + oy); x.lineTo(px + ox - l * .28, py + oy + l); x.stroke(); }
    }
    return g.createPattern(c, "repeat");
  }

  // ------------------------------------------------------------------ the scene's motion: load + set up
  function img(src, cb) {
    const im = new Image();
    im.decoding = "async";
    im.onload = () => cb(im);
    im.src = BASE + src;
    return im;
  }
  function setupMotion() {
    S = cfg2 && (cfg2.scenes[mode] || cfg2.scenes.normal);
    if (!S) return;
    G = cfg2.geos[S.geo]; P = cfg2.parts[S.geo];
    atlas = null; small = null; spr = null; st = null;
    if (S.geo !== "city") skyImg = null;
    const want = mode;
    img(S.atlas, im => { if (mode !== want) return; atlas = im; build(); });
    img(S.small, im => { if (mode === want) small = im; });
    if (S.geo === "city") {
      if (!skyImg) img(G.sky, im => { if (S && S.geo === "city") { skyImg = im; if (RM) paintStill(); } });
      if (!skyCv) { skyCv = mk(cv.width, Math.ceil(SKYROWS * K)); skyG = skyCv.getContext("2d"); }
    }
    seedState();
  }
  // everything that is drawn in code, in this scene's colours - built once per scene and kept (a scene comes back
  // without the cost; the first visit's ~tens of ms fall under the page's scene wipe)
  const built = {};
  let buildMs = 0;
  function build() {
    if (built[mode]) { spr = built[mode]; if (RM) paintStill(); return; }
    const t0 = performance.now(), spot = S.spot, storm = !!S.storm;
    const o = { pat: patterns() };
    if (S.geo === "city") {
      const rim = storm ? rgba(spot, .6) : rgba(PAPER, .5);
      o.far = Array.from({ length: storm ? 4 : 3 }, () => cloud(rand(420, 620), rand(120, 170), storm, rim));
      o.near = Array.from({ length: storm ? 4 : 3 }, () => cloud(rand(620, 880), rand(170, 240), storm, rim));
      o.beam = wedge(2500, 7.5, rgba(spot, .55), { pitch: 17, r: 5.4, fall: .75, core: .6 });
      o.scan = wedge(950, 14, rgba(spot, .6), { pitch: 15, r: 4.6, fall: .9, core: .4 });
      o.flood = wedge(440, 21, rgba(PAPER, .55), { pitch: 15, r: 6, fall: .75 });
      o.drone = flyerSprite("drone", spot); o.chopper = flyerSprite("chopper", spot);
      o.glyphs = glyphSheet(spot);
      o.lampHalo = halo(70, rgba(spot, .8), 8, 3.4);
      o.ledHalo = halo(40, rgba(RED, .95), 8, 3.8);
      o.spark = star(22, "#ffffff", spot);
      o.puff = puffSprite();
      o.billFrame = (() => { const q = G.bill.quad, p = new Path2D(); p.moveTo(q[0][0], q[0][1]); for (let i = 1; i < 4; i++) p.lineTo(q[i][0], q[i][1]); p.closePath(); return p; })();
      if (storm) { o.rainA = rainTile(26, 34, .42); o.rainB = rainTile(40, 20, .26); }
    } else if (S.geo === "wall") {
      o.spiral = spiralSprite(268, G.spiral.arms, spot);
      o.cursor = cursorSprite();
      o.spark = star(26, "#ffffff", spot);
      o.redHalo = halo(30, rgba(RED, .95), 5, 2.6);
      o.eyes = G.eyes.map(e => { const p = new Path2D(); p.moveTo(e.L[0], e.L[1]); p.quadraticCurveTo(e.up[0], e.up[1], e.R[0], e.R[1]); p.quadraticCurveTo(e.lo[0], e.lo[1], e.L[0], e.L[1]); p.closePath(); return p; });
      o.screen = (() => { const q = G.spiral.poly, p = new Path2D(); p.moveTo(q[0][0], q[0][1]); for (let i = 1; i < 4; i++) p.lineTo(q[i][0], q[i][1]); p.closePath(); return p; })();
    } else {
      o.cone = wedge(760, 24, rgba(PAPER, .62), { pitch: 16, r: 7, fall: .85 });
      o.redHalo = halo(22, rgba(spot, .9), 5, 2.2);
    }
    if (G.bursts) {
      o.burst = G.bursts.map((b, i) => ({ hot: tintPart("burst" + i, "#ffffff"), ring: tintPart("burst" + i + "_ring", spot) }));
      o.bolt = { hot: tintPart("bolt", "#ffffff"), ring: tintPart("bolt_ring", spot) };
    }
    spr = built[mode] = o;
    buildMs = performance.now() - t0;
    if (RM) paintStill();
  }
  function seedState() {
    const now = performance.now();
    const s = { tear: null, nextTear: now + rand(7000, 14000) };
    if (S.geo === "city") {
      const C = G.clouds, storm = !!S.storm;
      const lane = (L, n, k) => Array.from({ length: n }, (_, i) => ({ i: i % 9, x: (i + rand(0, .6)) / n * (PW + 900) - 450,
        y: rand(L.y[0], L.y[1] + (storm ? 220 : 0)), v: rand(L.v[0], L.v[1]) * (storm ? 2.6 : 1),
        s: rand(L.s[0], L.s[1]), k }));
      s.clouds = [...lane(C.far, C.far.n + (storm ? 2 : 0), "far"), ...lane(C.near, C.near.n + (storm ? 2 : 0), "near")];
      s.beamPh = G.beams.map(() => rand(0, TAU));
      s.flight = null; s.nextFlight = now + rand(300, 900); s.flown = 0;
      s.streams = []; s.rainUntil = 0; s.nextRain = now + rand(2500, 6000);
      s.bill = { ev: null, next: now + rand(400, 1500) };
      s.floods = G.floods.map(() => ({ ev: null, next: now + rand(1500, 7000) }));
      s.cams = G.cams.map(() => ({ per: rand(900, 1500), ph: rand(0, 2000) }));
      s.spark = null; s.nextSpark = now + rand(800, 2500);
      s.lamps = G.lamps.map(() => ({ ph: rand(0, TAU), dip: 0 }));
      s.lights = G.lights.map(() => ({ ph: rand(0, TAU), per: rand(700, 2600) }));
      s.puffs = []; s.nextPuff = 0;
    } else if (S.geo === "wall") {
      s.eyes = G.eyes.map(e => ({ cur: [0, 0], from: [0, 0], to: [0, 0], t0: 0, dur: 1, next: now + rand(300, 1500), blink: null, nextBlink: now + rand(900, 3000) }));
      s.cur = { at: G.cursor.home.slice(), from: G.cursor.home.slice(), to: null, t0: now, dur: 1, phase: "wait", until: now + 600, stop: -1, press: 0, flash: null };
      s.bursts = G.bursts.map(() => ({ t0: now - rand(0, 3000), per: rand(2300, 3600) }));
      s.bolt = { ev: null, next: now + rand(1500, 4000) };
      s.sweat = G.sweat.map(() => ({ drops: [], next: now + rand(500, 3000) }));
      s.reaper = { t0: 0, next: now + rand(1500, 4500) };
      s.glint = { t0: 0, next: now + rand(1000, 3000) };
      s.gog = { t0: 0, next: now + rand(1800, 4000) };
      s.bubbles = Array.from({ length: 9 }, () => ({ x: rand(0, 1), y: rand(0, 1), r: rand(5, 13), v: rand(.08, .2), ph: rand(0, TAU) }));
      s.flap = { gust: 0, nextGust: now + rand(1500, 4000) };
    } else {
      s.lamps = G.lamps.map(() => ({ ph: rand(0, TAU) }));
      s.big = { ev: null, next: now + rand(2500, 6000) };
      s.leds = G.leds.map(l => ({ per: rand(500, 2400), ph: rand(0, TAU), col: Math.round(l[0] / 90) }));
      s.wave = { t0: 0, next: now + rand(1500, 3500) };
      s.sweep = { t0: 0, next: now + rand(3000, 5000) };
      s.bursts = G.bursts.map(() => ({ t0: now - rand(0, 3000), per: rand(2300, 3600) }));
      s.bolt = { ev: null, next: now + rand(1500, 4000) };
      s.sweat = G.sweat.map(() => ({ drops: [], next: now + rand(500, 3000) }));
    }
    st = s;
  }

  // atlas cut-out at the plate place it was cut from (+ dx, dy)
  function part(name, dx = 0, dy = 0, alpha = 1) {
    const p = P[name];
    if (!p || !atlas || alpha <= .01) return;
    g.globalAlpha = Math.min(1, alpha);
    g.drawImage(atlas, p[0], p[1], p[2], p[3], p[4] + dx, p[5] + dy, p[2] / cfg2.hs, p[3] / cfg2.hs);
  }
  function drawSpr(x, c, px, py, alpha = 1, w = c.pw, h = c.ph) {
    if (alpha <= .01) return;
    x.globalAlpha = Math.min(1, alpha);
    x.drawImage(c, px, py, w, h);
  }

  // ------------------------------------------------------------------ the city: the sky layer
  function drawSky(now, dt) {
    if (!skyImg || !skyCv) return;
    const s = skyG, o = spr, T = now / 1000;
    s.setTransform(1, 0, 0, 1, 0, 0);
    s.globalCompositeOperation = "source-over"; s.globalAlpha = 1;
    s.clearRect(0, 0, skyCv.width, skyCv.height);
    s.setTransform(K, 0, 0, K, 0, 0);
    const sc = cfg && cfg.scenes[mode];
    if (sc && sc.moon) {                                             // the moon's halo breathes
      const [mx, my, mr] = sc.moon, b = .5 + .5 * Math.sin(now / 2700);
      const rg = s.createRadialGradient(mx, my, mr * .85, mx, my, mr * (1.9 + .5 * b));
      rg.addColorStop(0, sc.spot + "55"); rg.addColorStop(.35, sc.spot + "22"); rg.addColorStop(1, sc.spot + "00");
      s.globalAlpha = .55 + .45 * b; s.fillStyle = rg;
      s.fillRect(mx - mr * 2.6, my - mr * 2.6, mr * 5.2, mr * 5.2);
    }
    const clouds = k => {
      for (const c of st.clouds) {
        if (c.k !== k) continue;
        const sp = (k === "far" ? o.far : o.near)[c.i % (k === "far" ? o.far.length : o.near.length)];
        if (!calm) c.x -= c.v * dt;
        const w = sp.pw * c.s;
        if (c.x < -w - 40) { c.x = PW + rand(40, 600); c.y = rand(G.clouds[k].y[0], G.clouds[k].y[1] + (S.storm ? 220 : 0)); }
        drawSpr(s, sp, c.x, c.y, k === "far" ? (S.storm ? .9 : .72) : (S.storm ? 1 : .94), w, sp.ph * c.s);
      }
    };
    clouds("far");
    G.beams.forEach((b, i) => {                                      // searchlights from behind the roofs
      const u = .5 + .5 * Math.sin(T * TAU / b.per * (S.storm ? 1.7 : 1) + st.beamPh[i]);
      const a = (b.a[0] + (b.a[1] - b.a[0]) * u) * DEG;
      s.save(); s.translate(b.o[0], b.o[1]); s.rotate(a);
      drawSpr(s, o.beam, 0, -o.beam.ph / 2, S.storm ? .75 : .9, b.len, o.beam.ph * b.len / o.beam.pw);
      s.restore();
    });
    drawFlyer(s, now);
    clouds("near");
    drawRainGlyphs(s, now, dt);
    if (sc && sc.lightning && !calm) drawBolt(s, now, sc.lightning, sc.spot);
    // cut to the sky: behind the billboard, the poles, the roofs
    s.setTransform(1, 0, 0, 1, 0, 0); s.globalAlpha = 1;
    s.globalCompositeOperation = "destination-in";
    s.drawImage(skyImg, 0, 0, skyImg.width, skyImg.height * SKYROWS / PH, 0, 0, skyCv.width, skyCv.height);
    s.globalCompositeOperation = "source-over";
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
    g.drawImage(skyCv, 0, 0);
    g.setTransform(K, 0, 0, K, 0, 0);
  }

  function drawFlyer(s, now) {
    const F = G.flyer;
    if (calm) return;
    if (!st.flight) {
      if (now < st.nextFlight) return;
      const first = !st.flown++;
      const dir = first || Math.random() < .5 ? -1 : 1, x0 = dir < 0 ? PW + 300 : -300, x1 = dir < 0 ? -300 : PW + 300;
      const hover = first || Math.random() < .65 ? rand(F.hover[0], F.hover[1]) : null, sp = rand(380, 460);
      const kind = S.storm || Math.random() < .35 ? "chopper" : "drone";
      st.flight = { t0: now, x0, x1, dir, y: rand(F.y[0], F.y[1]), sp, hover, hold: rand(2400, 4200), kind, ph: rand(0, TAU),
        d1: hover === null ? Math.abs(x1 - x0) / sp * 1000 : Math.abs(hover - x0) / sp * 1300, d2: hover === null ? 0 : Math.abs(x1 - hover) / sp * 1300 };
    }
    const f = st.flight, t = now - f.t0;
    let x, hov = 0, tilt = 1;
    if (f.hover === null) {
      if (t > f.d1) { st.flight = null; st.nextFlight = now + rand(F.every[0], F.every[1]) * 1000; return; }
      x = f.x0 + (f.x1 - f.x0) * t / f.d1;
    } else if (t < f.d1) {
      const u = t / f.d1; x = f.x0 + (f.hover - f.x0) * (1 - (1 - u) * (1 - u)); hov = clamp((u - .7) / .3); tilt = 1 - u;
    } else if (t < f.d1 + f.hold) {
      x = f.hover + Math.sin((t - f.d1) / 700) * 16; hov = 1; tilt = 0;
    } else {
      const u = (t - f.d1 - f.hold) / f.d2;
      if (u > 1) { st.flight = null; st.nextFlight = now + rand(F.every[0], F.every[1]) * 1000; return; }
      x = f.hover + (f.x1 - f.hover) * u * u; hov = clamp(1 - u / .25); tilt = Math.min(1, u * 3);
    }
    const y = f.y + Math.sin(now / 420 + f.ph) * 9, sp = f.kind === "drone" ? spr.drone : spr.chopper;
    const sc = f.kind === "drone" ? 1.05 : 1.2;
    // its scan: a halftone cone swept over the roofs while it hangs there (the chopper's lamp is always on)
    const scanA = f.kind === "drone" ? hov : Math.max(hov, .7);
    if (scanA > .02) {
      const ox = x + (f.kind === "drone" ? 0 : f.dir * 150), oy = y + 34;
      const a = (90 + f.dir * (f.kind === "drone" ? 0 : 28) + 24 * Math.sin(now / 760 + f.ph)) * DEG;
      s.save(); s.translate(ox, oy); s.rotate(a);
      drawSpr(s, spr.scan, 0, -spr.scan.ph / 2, .85 * scanA);
      s.restore();
    }
    s.save(); s.translate(x, y); s.rotate(f.dir * 6 * tilt * DEG); s.scale(f.dir * sc, sc);
    drawSpr(s, sp, -sp.pw / 2, -sp.ph / 2, 1);
    // its light: a red strobe and a white one
    const strobe = (now + f.ph * 300) % 1000 < 110, strobe2 = (now + 500) % 1300 < 70;
    const hp = spr.ledHalo.pw * .6;
    if (strobe) drawSpr(s, spr.ledHalo, (f.kind === "drone" ? -14 : 40) - hp / 2, -sp.ph / 2 + 10 - hp / 2, 1, hp, hp);
    if (strobe2) { s.globalAlpha = 1; s.fillStyle = "#ffffff"; s.beginPath(); s.arc(f.kind === "drone" ? 120 : -190, -10, 7, 0, TAU); s.fill(); }
    s.restore();
  }

  function drawRainGlyphs(s, now, dt) {
    if (calm) return;
    const R = G.rain_glyphs;
    if (now > st.nextRain && now > st.rainUntil) { st.rainUntil = now + rand(3500, 6000); st.nextRain = st.rainUntil + rand(5000, 10000); }
    if (now < st.rainUntil && Math.random() < dt * 3.2) {
      st.streams.push({ x: Math.round(rand(R.x[0], R.x[1]) / 30) * 30, y: rand(-200, 400), v: rand(260, 460), n: 5 + Math.floor(rand(0, 8)),
        c: Array.from({ length: 13 }, () => Math.floor(Math.random() * 16)) });
    }
    const sh = spr.glyphs, GW = 36, GH = 48;
    s.globalAlpha = 1;
    for (let i = st.streams.length - 1; i >= 0; i--) {
      const q = st.streams[i];
      q.y += q.v * dt;
      if (q.y - q.n * GH > R.y[1]) { st.streams.splice(i, 1); continue; }
      if (Math.random() < .25) q.c[Math.floor(Math.random() * q.n)] = Math.floor(Math.random() * 16);
      const head = Math.floor(q.y / GH) * GH;                         // glyphs step down a cell at a time
      for (let k = 0; k < q.n; k++) {
        const gy = head - k * GH;
        if (gy < -GH || gy > R.y[1]) continue;
        s.globalAlpha = k === 0 ? 1 : .85 * (1 - k / q.n);
        s.drawImage(sh, q.c[k] * sh.gw, k === 0 ? sh.gh : 0, sh.gw, sh.gh, q.x, gy, GW, GH);
      }
    }
    s.globalAlpha = 1;
  }

  // ------------------------------------------------------------------ MELTDOWN's lightning: a fork from the top of the sky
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
  function boltEnv(now) {
    if (!bolt) return 0;
    const t = now - bolt.t0;
    return t < 60 ? 1 : t < 115 ? .22 : t < 200 ? .95 : Math.max(0, 1 - (t - 200) / (bolt.life - 200));
  }
  function drawBolt(s, now, L, spot) {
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
    const env = boltEnv(now);
    const line = (pts, w, col, a) => {
      s.globalAlpha = a * env; s.strokeStyle = col; s.lineWidth = w; s.lineJoin = "miter"; s.lineCap = "round";
      s.beginPath(); s.moveTo(pts[0][0], pts[0][1]);
      for (let i = 1; i < pts.length; i++) s.lineTo(pts[i][0], pts[i][1]);
      s.stroke();
    };
    for (const [pts, k] of [[bolt.main, 1], ...bolt.arms.map(a => [a, .55])]) {
      line(pts, 46 * k, spot, .22); line(pts, 20 * k, spot, .6); line(pts, 8 * k, "#ffffff", 1);
    }
    s.globalAlpha = 1;
  }

  // ------------------------------------------------------------------ the city: in front of the sky
  function drawBill(now) {
    if (!atlas || !P.bill) return;
    const o = spr, b = st.bill, T = now / 1000;
    g.save(); g.clip(o.billFrame);
    // a V-hold roll, a split, a slice tear, a negative flash: one of them every second or three
    if (!calm && !b.ev && now > b.next) {
      const r = Math.random();
      b.ev = { t0: now, type: r < .34 ? "split" : r < .62 ? "slice" : r < .82 ? "roll" : "neg",
        dur: r < .34 ? rand(220, 520) : r < .62 ? rand(140, 320) : r < .82 ? rand(380, 700) : rand(90, 150),
        sl: Array.from({ length: 4 + Math.floor(rand(0, 5)) }, () => [rand(0, 1), rand(.03, .14), rand(-60, 60)]) };
    }
    const p = P.bill, bx = p[4], by = p[5], bw = p[2] / cfg2.hs, bh = p[3] / cfg2.hs;
    if (b.ev) {
      const e = b.ev, t = (now - e.t0) / e.dur;
      if (t >= 1) { b.ev = null; b.next = now + rand(900, 3200); }
      else if (e.type === "split") {
        const d = rand(7, 22) * (1 - t * .5);
        part("bill_gb", -d, 0, 1);
        g.globalCompositeOperation = "lighter"; part("bill_r", d, rand(-3, 3), 1); g.globalCompositeOperation = "source-over";
      } else if (e.type === "slice") {
        g.globalAlpha = 1;
        for (const [y0, h, dx] of e.sl) {
          const sy = y0 * p[3], sh = Math.max(1, h * p[3]);
          g.drawImage(atlas, p[0], p[1] + sy, p[2], Math.min(sh, p[3] - sy), bx + dx * (Math.random() < .3 ? -1 : 1), by + sy / cfg2.hs, bw, Math.min(sh, p[3] - sy) / cfg2.hs);
        }
      } else if (e.type === "roll") {
        const dy = (easeIO(t) * bh) % bh;
        part("bill", 0, dy, 1); part("bill", 0, dy - bh, 1);
        g.globalAlpha = .9; g.fillStyle = INK; g.fillRect(bx, by + dy - 10, bw, 20);       // the frame bar rolling through
      } else {
        part("bill", 0, 0, 1);
        g.globalCompositeOperation = "difference"; g.globalAlpha = 1; g.fillStyle = "#ffffff"; g.fill(o.billFrame);
        g.globalCompositeOperation = "source-over";
      }
    }
    // always: a rolling bright band with its rows nudged sideways, and live scanlines
    const band = 110, y = by + ((T / 3.1) % 1) * (bh + band) - band;
    const sy = clamp((y - by) * cfg2.hs, 0, p[3]), ey = clamp((y + band - by) * cfg2.hs, 0, p[3]);
    if (ey > sy) {
      g.globalAlpha = 1;
      g.drawImage(atlas, p[0], p[1] + sy, p[2], ey - sy, bx + 7 * Math.sin(T * 9), by + sy / cfg2.hs, bw, (ey - sy) / cfg2.hs);
      g.globalCompositeOperation = "lighter"; g.globalAlpha = .22;
      g.drawImage(atlas, p[0], p[1] + sy, p[2], ey - sy, bx, by + sy / cfg2.hs, bw, (ey - sy) / cfg2.hs);
      g.globalCompositeOperation = "source-over";
    }
    scanFill(o.billFrame, .8, T);
    g.restore();
    g.globalAlpha = 1;
  }
  // crisp 1-px scanlines (every 3 screen px) over a shape, crawling down
  function scanFill(path, alpha, T) {
    const pat = spr.pat.scan;
    pat.setTransform(new DOMMatrix([1 / K, 0, 0, 1 / K, 0, ((T * 24) % 3) / K]));
    g.globalAlpha = alpha; g.fillStyle = pat; g.fill(path);
  }

  function drawCity(now, dt) {
    const o = spr, T = now / 1000;
    drawBill(now);
    // the floodlights over the billboard: a faulty one stutters now and then
    G.floods.forEach((f, i) => {
      const q = st.floods[i];
      let on = 1;
      if (!calm && !q.ev && now > q.next) q.ev = { t0: now, seq: Array.from({ length: 5 + Math.floor(rand(0, 5)) }, () => [Math.random() < .5 ? 0 : rand(.3, 1), rand(40, 140)]) };
      if (q.ev) {
        let acc = 0, t = now - q.ev.t0; on = -1;
        for (const [v, ms] of q.ev.seq) { if (t < acc + ms) { on = v; break; } acc += ms; }
        if (on < 0) { q.ev = null; q.next = now + rand(3000, 11000); on = 1; }
      }
      const [mx, my, rx, ry, tilt] = f.m;
      if (on > .05) {
        g.save(); g.translate(mx, my); g.rotate(f.a * DEG);
        drawSpr(g, o.flood, 0, -o.flood.ph / 2, on * (.85 + .15 * Math.sin(T * 7 + i)));
        g.restore();
        g.globalAlpha = .45 * on; g.fillStyle = "#ffffff";
        g.beginPath(); g.ellipse(mx, my, rx * .8, ry * .7, tilt * DEG, 0, TAU); g.fill();
      } else {
        g.globalAlpha = .85; g.fillStyle = INK;
        g.beginPath(); g.ellipse(mx, my, rx, ry, tilt * DEG, 0, TAU); g.fill();
      }
    });
    // CCTV: a tally light blinking on every camera, the big one's lens glinting
    G.cams.forEach((c, i) => {
      const q = st.cams[i], on = calm || ((now + q.ph) % q.per) < q.per * .45;
      const R = c.lens[2] > 20 ? 1.25 : .7;
      if (on) {
        drawSpr(g, o.ledHalo, c.led[0] - 40 * R, c.led[1] - 40 * R, .95, 80 * R, 80 * R);
        g.globalAlpha = 1; g.fillStyle = RED; g.beginPath(); g.arc(c.led[0], c.led[1], 10 * R, 0, TAU); g.fill();
        g.lineWidth = 3 * R; g.strokeStyle = INK; g.stroke();
        g.fillStyle = "#ffffff"; g.beginPath(); g.arc(c.led[0] - 2 * R, c.led[1] - 2 * R, 4 * R, 0, TAU); g.fill();
      } else {
        g.globalAlpha = 1; g.fillStyle = "#4a1210"; g.beginPath(); g.arc(c.led[0], c.led[1], 9 * R, 0, TAU); g.fill();
        g.lineWidth = 3 * R; g.strokeStyle = INK; g.stroke();
      }
      if (i === 0) {                                                    // the big camera's lens: an iris that hunts
        const [lx, ly, lr] = c.lens, f = .5 + .5 * Math.sin(T * 1.3);
        g.globalAlpha = .75; g.strokeStyle = INK; g.lineWidth = 7;
        g.beginPath(); g.arc(lx, ly, lr * (.42 + .3 * f), 0, TAU); g.stroke();
        g.globalAlpha = .55 + .45 * Math.sin(T * 2.1); g.fillStyle = "#ffffff";
        g.beginPath(); g.arc(lx - lr * .38, ly - lr * .38, 6, 0, TAU); g.fill();
      }
    });
    // a spark runs a power line
    if (!calm) {
      if (!st.spark && now > st.nextSpark) st.spark = { w: Math.floor(rand(0, G.wires.length)), t0: now, dur: rand(450, 800), back: Math.random() < .5 };
      if (st.spark) {
        const k = st.spark, t = (now - k.t0) / k.dur, q = G.wires[k.w];
        if (t >= 1.15) { st.spark = null; st.nextSpark = now + rand(1800, 5200); }
        else {
          for (let j = 5; j >= 0; j--) {
            const u = clamp(t - j * .035), pt = qpt(q, k.back ? 1 - u : u);
            if (j === 0 && t <= 1) drawSpr(g, o.spark, pt[0] - 22, pt[1] - 22, 1, 44 + 10 * Math.random(), 44 + 10 * Math.random());
            else { g.globalAlpha = (1 - j / 6) * (t > 1 ? 1.15 - t : 1) * 4; g.fillStyle = S.spot; g.beginPath(); g.arc(pt[0], pt[1], 6 - j * .6, 0, TAU); g.fill(); }
          }
        }
      }
    }
    // street lamps hum; one dips now and then
    G.lamps.forEach((l, i) => {
      const q = st.lamps[i];
      let a = .55 + .2 * Math.sin(T * 2.3 + q.ph);
      if (!calm && Math.random() < .004) q.dip = now + rand(80, 260);
      if (now < q.dip) a = Math.random() < .5 ? .05 : .3;
      drawSpr(g, o.lampHalo, l[0] - l[2] * 1.6, l[1] - l[2] * 1.6, a, l[2] * 3.2, l[2] * 3.2);
    });
    // the far city and the bridge twinkle
    g.globalAlpha = 1;
    G.lights.forEach((l, i) => {
      const q = st.lights[i], v = Math.sin(now / q.per + q.ph);
      if (v > .82) { g.fillStyle = "#ffffff"; g.fillRect(l[0] - 4, l[1] - 4, 8, 8); }
      else if (v < -.88) { g.fillStyle = INK; g.fillRect(l[0] - 6, l[1] - 6, 12, 12); }
    });
    // smoke from the chimney
    const src = G.smoke[0];
    if (!calm && now > st.nextPuff) { st.puffs.push({ x: src[0] + rand(-16, 16), y: src[1], vx: rand(-26, -10), vy: rand(-70, -50), t0: now, life: rand(4200, 5600), r0: rand(30, 42) }); st.nextPuff = now + rand(420, 640); }
    for (let i = st.puffs.length - 1; i >= 0; i--) {
      const p = st.puffs[i], u = (now - p.t0) / p.life;
      if (u >= 1) { st.puffs.splice(i, 1); continue; }
      p.x += p.vx * dt; p.y += p.vy * dt; p.vx -= 4 * dt;
      const r = p.r0 + u * 130;
      drawSpr(g, o.puff, p.x - r, p.y - r, .85 * (1 - u) * Math.min(1, u * 5), r * 2, r * 2);
    }
    g.globalAlpha = 1;
  }

  // ------------------------------------------------------------------ the poster wall
  function drawEye(e, q, i, now) {
    const o = spr, path = o.eyes[i];
    if (!calm && now > q.next) {                                       // a saccade to somewhere new
      q.from = q.cur.slice();
      const r = Math.random();
      q.to = r < .25 ? [0, 0] : r < .45 ? [-e.look[0], rand(-.3, .3) * e.look[1]] : [rand(-1, 1) * e.look[0], rand(-1, 1) * e.look[1]];
      q.t0 = now; q.dur = rand(90, 170); q.next = now + rand(600, 2800);
    }
    const u = easeIO(clamp((now - q.t0) / q.dur));
    q.cur = [q.from[0] + (q.to ? (q.to[0] - q.from[0]) * u : 0), q.from[1] + (q.to ? (q.to[1] - q.from[1]) * u : 0)];
    const jx = calm ? 0 : Math.sin(now / 97) * e.r * .006, jy = calm ? 0 : Math.cos(now / 131) * e.r * .006;
    g.save(); g.clip(path);
    part(e.part + "_clean");
    part(e.part + "_iris", q.cur[0] + jx, q.cur[1] + jy);
    // the lid: down in 70 ms, held, up in 120 - sometimes twice, sometimes a long suspicious squint
    if (!calm && !q.blink && now > q.nextBlink) {
      const r = Math.random();
      q.blink = { t0: now, kind: r < .2 ? "squint" : r < .45 ? "double" : "blink" };
    }
    let f = 0;
    if (q.blink) {
      const t = now - q.blink.t0, b = q.blink;
      const one = tt => tt < 70 ? easeIO(tt / 70) : tt < 120 ? 1 : tt < 240 ? 1 - easeIO((tt - 120) / 120) : 0;
      if (b.kind === "blink") { f = one(t); if (t > 240) q.blink = null; }
      else if (b.kind === "double") { f = t < 240 ? one(t) : one(t - 300); if (t > 540) q.blink = null; }
      else { f = t < 200 ? .42 * easeIO(t / 200) : t < 1300 ? .42 : t < 1500 ? .42 * (1 - easeIO((t - 1300) / 200)) : 0; if (t > 1500) q.blink = null; }
      if (!q.blink) q.nextBlink = now + rand(e.every[0], e.every[1]) * 1000;
    }
    if (f > .01) {
      const cx = e.up[0] + (e.lo[0] - e.up[0]) * f, cy = e.up[1] + (e.lo[1] - e.up[1]) * f;
      const lid = new Path2D();
      lid.moveTo(e.L[0], e.L[1]); lid.quadraticCurveTo(e.up[0], e.up[1], e.R[0], e.R[1]); lid.quadraticCurveTo(cx, cy, e.L[0], e.L[1]); lid.closePath();
      g.globalAlpha = 1; g.fillStyle = e.lid === "spot" ? S.spot : "#EDE7D7"; g.fill(lid);
      g.globalAlpha = .35; g.fillStyle = o.pat.dots; g.fill(lid);
      g.restore();
      // the lash line and lashes, over the edge (not clipped)
      const W = e.r > 80 ? 13 : 5, edge = [e.L[0], e.L[1], cx, cy, e.R[0], e.R[1]];
      g.globalAlpha = 1; g.strokeStyle = INK; g.lineWidth = W; g.lineCap = "round";
      g.beginPath(); g.moveTo(e.L[0], e.L[1]); g.quadraticCurveTo(cx, cy, e.R[0], e.R[1]); g.stroke();
      if (f > .2 && e.r > 80) {
        g.lineWidth = 5;
        g.beginPath();
        for (let t = .14; t < .9; t += .06) {                          // they hang off the lid, splayed outward
          const p0 = qpt(edge, t), out = (t - .5) * 1.5, len = 28 + 14 * Math.sin(t * 9), n = Math.hypot(out, 1);
          g.moveTo(p0[0], p0[1]); g.lineTo(p0[0] + out / n * len, p0[1] + len / n);
        }
        g.stroke();
      }
    } else g.restore();
  }

  function drawWall(now, dt) {
    const o = spr, T = now / 1000;
    // the hypno CRT turns, under its own scanlines
    const sp = G.spiral, R = o.spiral.pw / 2;
    g.save(); g.clip(o.screen);
    g.translate(sp.c[0], sp.c[1]); g.rotate(calm ? 0 : -T * 1.15); drawSpr(g, o.spiral, -R, -R, 1); g.setTransform(K, 0, 0, K, 0, 0);
    scanFill(o.screen, 1, T);
    const by = sp.poly[0][1] + ((T / 2.4) % 1) * 360 - 60;
    g.globalAlpha = .16; g.fillStyle = "#ffffff"; g.fillRect(sp.poly[0][0], by, 320, 46);
    g.restore();
    // eyes; the CRT the small one is on keeps its tube: scanlines and a rolling bar over the moving eye
    G.eyes.forEach((e, i) => drawEye(e, st.eyes[i], i, now));
    for (const w of swapped) {
      g.save(); g.clip(w.path);
      scanFill(w.path, 1, T);
      g.globalAlpha = .14; g.fillStyle = "#ffffff"; g.fillRect(w.r[0], w.r[1] + (((T / 2.8 + w.ph) % 1) * 1.3 - .3) * w.r[3], w.r[2], w.r[3] * .18);
      g.restore();
    }
    if (calm) { g.globalAlpha = 1; return; }
    // the starbursts pop and the bolt flashes
    drawBursts(now);
    // the dish talks: rings of signal off its feed
    const D = G.dish;
    g.lineCap = "round";
    for (let k = 0; k < 3; k++) {
      const u = ((T * .55 + k / 3) % 1), r = 34 + u * 200;
      g.globalAlpha = Math.min(1, (1 - u) * 1.4);
      g.beginPath(); g.arc(D.feed[0], D.feed[1], r, (D.dir - 30) * DEG, (D.dir + 30) * DEG);
      g.strokeStyle = INK; g.lineWidth = 16 - u * 6; g.stroke();
      g.strokeStyle = PAPER; g.lineWidth = 6 - u * 2.5; g.stroke();
    }
    D.beacons.forEach((b, i) => { if ((now + i * 377) % 1200 < 420) drawSpr(g, o.redHalo, b[0] - 22, b[1] - 22, 1, 44, 44); });
    // the reaper's eyes light up
    const re = st.reaper;
    if (now > re.next) { re.t0 = now; re.next = now + rand(4500, 8000); }
    const rt = now - re.t0;
    if (rt < 1700) {
      const a = (rt < 300 ? rt / 300 : rt < 1300 ? 1 : 1 - (rt - 1300) / 400) * (Math.random() < .12 ? .3 : 1);
      for (const p of G.reaper_eyes) { drawSpr(g, o.redHalo, p[0] - 30, p[1] - 30, a, 60, 60); g.globalAlpha = a; g.fillStyle = "#ffffff"; g.beginPath(); g.arc(p[0], p[1], 5, 0, TAU); g.fill(); }
    }
    // a glint runs along the scythe; the goggles catch the light
    const gl = st.glint;
    if (now > gl.next) { gl.t0 = now; gl.next = now + rand(3000, 6000); }
    const gt = (now - gl.t0) / 600;
    if (gt < 1) { const p = qpt(G.blade, gt), s = 26 + 30 * Math.sin(gt * Math.PI); drawSpr(g, o.spark, p[0] - s, p[1] - s, 1, s * 2, s * 2); }
    const gg = st.gog;
    if (now > gg.next) { gg.t0 = now; gg.next = now + rand(2600, 5200); }
    const go = (now - gg.t0) / 450;
    if (go < 1) G.goggles.forEach(([x, y, rx, ry]) => {
      g.save(); g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, TAU); g.clip();
      g.translate(x - rx * 1.6 + go * rx * 3.2, y); g.rotate(-.6);
      g.globalAlpha = .85; g.fillStyle = "#ffffff"; g.fillRect(-9, -ry * 2, 14, ry * 4); g.fillRect(12, -ry * 2, 6, ry * 4);
      g.restore();
    });
    // bubbles rise in the jar
    const J = G.jar;
    g.strokeStyle = rgba(PAPER, .8); g.lineWidth = 3.5;
    for (const b of st.bubbles) {
      b.y -= b.v * dt; if (b.y < 0) { b.y = 1; b.x = rand(0, 1); }
      g.globalAlpha = Math.min(1, b.y * 4) * .85;
      g.beginPath(); g.arc(J[0] + b.x * (J[2] - J[0]) + Math.sin(T * 3 + b.ph) * 6, J[1] + b.y * (J[3] - J[1]), b.r, 0, TAU); g.stroke();
    }
    drawSweat(now, dt);
    // a torn corner lifts in the draught
    const F = G.flaps[0], fs = st.flap;
    if (now > fs.nextGust) { fs.gust = now; fs.nextGust = now + rand(2500, 6000); }
    const gu = clamp(1 - (now - fs.gust) / 1400);
    const f = clamp(.26 + .08 * Math.sin(T * 2.6) + .05 * Math.sin(T * 6.3 + 1) + .3 * gu * gu * (.7 + .3 * Math.sin(T * 22)), .05, .8);
    const c = F.c, L = F.len, A = [c[0] + F.e1[0] * L * f * 1.3, c[1] + F.e1[1] * L * f * 1.3], B = [c[0] + F.e2[0] * L * f, c[1] + F.e2[1] * L * f];
    const mx = (A[0] + B[0]) / 2, my = (A[1] + B[1]) / 2, lift = .55 + .25 * Math.sin(T * 3.1);
    const C2 = [mx + (mx - c[0]) * lift, my + (my - c[1]) * lift];
    g.globalAlpha = .92; g.fillStyle = INK;
    g.beginPath(); g.moveTo(c[0], c[1]); g.lineTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.closePath(); g.fill();
    g.globalAlpha = .3; g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(C2[0] + 10, C2[1] + 12); g.lineTo(B[0], B[1]); g.closePath(); g.fill();
    g.globalAlpha = 1; g.fillStyle = "#E6E0CF";
    g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(C2[0], C2[1]); g.lineTo(B[0], B[1]); g.closePath(); g.fill();
    g.globalAlpha = .4; g.fillStyle = o.pat.dots; g.fill();
    g.globalAlpha = 1; g.strokeStyle = INK; g.lineWidth = 4; g.lineJoin = "round"; g.stroke();
    // the cursor clicks round the pop-ups
    drawCursor(now);
    g.globalAlpha = 1;
  }

  // comic sweat: drops spring off a screaming head in little arcs
  function drawSweat(now, dt) {
    if (!G.sweat) return;
    G.sweat.forEach((sw, i) => {
      const q = st.sweat[i];
      if (now > q.next) { for (let k = 0; k < 2; k++) q.drops.push({ x: sw[0], y: sw[1], vx: sw[2] * rand(90, 170), vy: rand(-160, -60), t0: now }); q.next = now + rand(1600, 3600); }
      for (let k = q.drops.length - 1; k >= 0; k--) {
        const d = q.drops[k], t = (now - d.t0) / 1000;
        if (t > .9) { q.drops.splice(k, 1); continue; }
        d.vy += 600 * dt; d.x += d.vx * dt; d.y += d.vy * dt;
        g.save(); g.translate(d.x, d.y); g.rotate(Math.atan2(d.vy, d.vx) - Math.PI / 2);
        g.globalAlpha = Math.min(1, (.9 - t) * 5);
        g.beginPath(); g.moveTo(0, -16); g.bezierCurveTo(9, -4, 10, 6, 0, 10); g.bezierCurveTo(-10, 6, -9, -4, 0, -16); g.closePath();
        g.fillStyle = "#ffffff"; g.fill(); g.lineWidth = 3.5; g.strokeStyle = INK; g.stroke();
        g.restore();
      }
    });
  }

  function drawBursts(now) {
    const o = spr;
    G.bursts.forEach((b, i) => {
      const q = st.bursts[i], t = ((now - q.t0) % q.per) / 520;
      if (t > 1) return;
      const pv = G.pivots[i], s = 1 + .3 * t, p = P["burst" + i];
      g.globalAlpha = .38 * (1 - t); g.drawImage(o.burst[i].hot, p[4], p[5], p[2] / cfg2.hs, p[3] / cfg2.hs);
      g.save(); g.translate(pv[0], pv[1]); g.scale(s, s); g.translate(-pv[0], -pv[1]);
      g.globalAlpha = .9 * (1 - t); g.drawImage(o.burst[i].ring, p[4], p[5], p[2] / cfg2.hs, p[3] / cfg2.hs);
      g.restore();
    });
    const q = st.bolt, p = P.bolt;
    if (!q.ev && now > q.next) q.ev = { t0: now, seq: [[1, 60], [0, 50], [1, 90], [0, 40], [.7, 70], [0, 0]] };
    if (q.ev) {
      let acc = 0, t = now - q.ev.t0, v = -1;
      for (const [a, ms] of q.ev.seq) { if (t < acc + ms) { v = a; break; } acc += ms; }
      if (v < 0) { q.ev = null; q.next = now + rand(2600, 6000); }
      else if (v > 0) {
        g.globalAlpha = .9 * v; g.drawImage(o.bolt.hot, p[4], p[5], p[2] / cfg2.hs, p[3] / cfg2.hs);
        const pv = G.pivots[G.bursts.length], s = 1 + .12 * (t / 310);
        g.save(); g.translate(pv[0], pv[1]); g.scale(s, s); g.translate(-pv[0], -pv[1]);
        g.globalAlpha = v; g.drawImage(o.bolt.ring, p[4], p[5], p[2] / cfg2.hs, p[3] / cfg2.hs);
        g.restore();
      }
    }
  }

  function drawCursor(now) {
    const C = G.cursor, c = st.cur, o = spr;
    if (c.phase === "wait" && now > c.until) {
      let k = Math.floor(rand(0, C.stops.length));
      if (k === c.stop) k = (k + 1) % C.stops.length;
      c.stop = k; c.from = c.at.slice(); c.to = C.stops[k].p; c.t0 = now; c.dur = rand(650, 1100); c.phase = "move";
      c.bend = rand(-120, 120);
    }
    if (c.phase === "move") {
      const u = clamp((now - c.t0) / c.dur), e = easeIO(u);
      c.at = [c.from[0] + (c.to[0] - c.from[0]) * e + Math.sin(u * Math.PI) * c.bend * .4, c.from[1] + (c.to[1] - c.from[1]) * e + Math.sin(u * Math.PI) * c.bend];
      if (u >= 1) { c.phase = "press"; c.t0 = now; c.flash = C.stops[c.stop]; }
    }
    if (c.phase === "press") {
      const t = now - c.t0, st0 = c.flash, x = st0.box;
      if (t < 90) { g.globalAlpha = .85; g.fillStyle = INK; g.fillRect(x[0], x[1], x[2], x[3]); }
      else if (t < 220) { g.globalAlpha = .75; g.fillStyle = S.spot; g.fillRect(x[0], x[1], x[2], x[3]); }
      if (t > 60 && t < 420 && st0.box[2] < 90) {                        // the X: the window's title bar flashes
        g.globalAlpha = (Math.floor(t / 60) & 1) ? .7 : .15; g.fillStyle = "#ffffff";
        g.fillRect(st0.bar[0], st0.bar[1], st0.bar[2], st0.bar[3]);
      }
      if (t < 300) { const r = 14 + t * .2; g.globalAlpha = 1 - t / 300; g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.arc(c.at[0], c.at[1], r, 0, TAU); g.stroke(); }
      if (t > 460) { c.phase = "wait"; c.until = now + rand(250, 1300); }
    }
    const down = c.phase === "press" && now - c.t0 < 140 ? 3 : 0;
    drawSpr(g, o.cursor, c.at[0] - 4 + down, c.at[1] - 4 + down, 1);
  }

  // ------------------------------------------------------------------ the lair
  function drawLair(now, dt) {
    const o = spr, T = now / 1000;
    // hanging lamps swing, and their light with them
    G.lamps.forEach((L, i) => {
      const q = st.lamps[i];
      const th = calm ? 0 : (L.amp * Math.sin(T * TAU / L.per + q.ph) + .35 * L.amp * Math.sin(T * TAU / (L.per * .43) + q.ph * 2)) * DEG;
      part("lamp" + i + "_clean");
      g.save(); g.translate(L.pivot[0], L.pivot[1]); g.rotate(th); g.translate(-L.pivot[0], -L.pivot[1]);
      g.save(); g.translate(L.m[0], L.m[1] + L.m[3] * .2); g.rotate(90 * DEG);
      const len = Math.min(900, 300 + L.m[2] * 3.6), wid = o.cone.ph * len / o.cone.pw * (L.m[2] / 140);
      drawSpr(g, o.cone, 0, -wid / 2, .88 + .12 * Math.sin(T * 9 + i), len, wid);
      g.restore();
      part("lamp" + i);
      g.globalAlpha = .28 + .08 * Math.sin(T * 7 + i * 2); g.fillStyle = "#ffffff";
      g.beginPath(); g.ellipse(L.m[0], L.m[1], L.m[2] * .8, L.m[3] * .6, 0, 0, TAU); g.fill();
      g.restore();
    });
    // the big lamp stutters (its pool of light goes with it)
    const bq = st.big;
    if (!calm && !bq.ev && now > bq.next) bq.ev = { t0: now, seq: Array.from({ length: 4 + Math.floor(rand(0, 5)) }, () => [Math.random() < .55 ? 0 : 1, rand(40, 160)]) };
    if (bq.ev) {
      let acc = 0, t = now - bq.ev.t0, v = -1;
      for (const [a, ms] of bq.ev.seq) { if (t < acc + ms) { v = a; break; } acc += ms; }
      if (v < 0) { bq.ev = null; bq.next = now + rand(3500, 9000); }
      else if (v === 0) {
        const p = P.pool, m = G.big_lamp.m;
        if (!spr.poolInk) spr.poolInk = tintPart("pool", "#151416");
        if (spr.poolInk) { g.globalAlpha = .82; g.drawImage(spr.poolInk, p[4], p[5], p[2] / cfg2.hs, p[3] / cfg2.hs); }
        g.globalAlpha = .8; g.fillStyle = INK; g.beginPath(); g.ellipse(m[0], m[1], m[2], m[3], 0, 0, TAU); g.fill();
      }
    }
    // rack LEDs: a chase runs down each rack, the rest blink on their own
    g.globalAlpha = 1;
    const off = new Path2D(), hot = new Path2D();
    G.leds.forEach((l, i) => {
      const q = st.leds[i];
      const chase = ((l[1] / 420 + q.col * .37 - T * 1.25) % 1 + 1) % 1;
      if (!calm && chase < .09) hot.rect(l[0] - l[2] / 2 - 1, l[1] - l[3] / 2 - 1, l[2] + 2, l[3] + 2);
      else if (!calm && Math.sin(now / q.per + q.ph) < -.35) off.rect(l[0] - l[2] / 2 - 2, l[1] - l[3] / 2 - 2, l[2] + 4, l[3] + 4);
    });
    g.fillStyle = "#170b10"; g.globalAlpha = .9; g.fill(off);
    g.fillStyle = "#ffffff"; g.globalAlpha = 1; g.fill(hot);
    // the skull monitors black out one after another; a scan sweeps across them
    if (tints && !calm) {
      const crts = screens.filter(s => s.k === "crt").sort((a, b) => a.r[1] - b.r[1] || a.r[0] - b.r[0]);
      const w = st.wave;
      if (now > w.next) { w.t0 = now; w.next = now + rand(4200, 7500); }
      crts.forEach((s, k) => {
        const t = now - w.t0 - k * 95;
        if (t > 0 && t < 160) put(tints.off, s, .92);
        else if (t >= 160 && t < 230) put(tints.hot, s, .6);
      });
      const sw = st.sweep;
      if (now > sw.next) { sw.t0 = now; sw.next = now + rand(5000, 8000); }
      const su = (now - sw.t0) / 1100;
      if (su < 1) {
        const x = -80 + su * 860;
        for (const s of crts) {
          const f0 = (x - s.r[0]) / s.r[2], f1 = (x + 70 - s.r[0]) / s.r[2];
          if (f1 > 0 && f0 < 1) putCols(tints.hot, s, .55, clamp(f0), clamp(f1));
        }
      }
    }
    // steam off the mug
    g.lineCap = "round";
    for (const m of G.steam) for (let k = 0; k < 3; k++) {
      const seg = 16, h = 270;
      for (let j = 0; j < seg; j++) {
        const u0 = j / seg, u1 = (j + 1) / seg, life = ((u0 - T * .32 - k / 3) % 1 + 1) % 1, a = Math.min(1, Math.sin(life * Math.PI) * (1 - u0 * .7) * 1.8);
        if (a < .04) continue;
        const pt = u => [m[0] + (k - 1) * 16 + Math.sin(u * 7 + T * 2.2 + k * 2) * (6 + u * 26), m[1] - u * h];
        const p0 = pt(u0), p1 = pt(u1);
        g.globalAlpha = a; g.strokeStyle = INK; g.lineWidth = 15; g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.stroke();
        g.strokeStyle = PAPER; g.lineWidth = 7.5; g.stroke();
      }
    }
    if (!calm) { drawBursts(now); drawSweat(now, dt); }
    g.globalAlpha = 1;
  }

  // ------------------------------------------------------------------ every scene: the tear, the grain, the rain
  function idle() {
    try { return !(typeof state === "object" && state && (state.playing || state.bonus)); } catch (e) { return true; }   // eslint-disable-line no-undef
  }
  function startTear(now, big) {
    st.tear = { t0: now, dur: big ? rand(260, 420) : rand(140, 260), big, next: 0, bands: [] };
  }
  function drawTear(now) {
    if (!st || calm) return;
    if (!st.tear && now > st.nextTear) {
      if (idle() && now > surgeUntil + 1500) startTear(now, false);
      st.nextTear = now + rand(9000, 18000);
    }
    const tr = st.tear;
    if (!tr || !small) return;
    const t = now - tr.t0;
    if (t > tr.dur) { st.tear = null; return; }
    if (now > tr.next) {                                               // new slices every 50 ms
      tr.next = now + 50;
      tr.bands = Array.from({ length: (tr.big ? 5 : 3) + Math.floor(rand(0, 4)) }, () => [rand(0, PH - 60), rand(24, tr.big ? 190 : 120), rand(-1, 1) * (tr.big ? 120 : 70)]);
    }
    const sx = small.naturalWidth / PW, sy = small.naturalHeight / PH;
    g.globalAlpha = 1;
    for (const [y, h, dx] of tr.bands) {
      g.drawImage(small, 0, y * sy, small.naturalWidth, h * sy, dx, y, PW, h);
      g.globalCompositeOperation = "lighter"; g.globalAlpha = .18;
      g.drawImage(small, 0, y * sy, small.naturalWidth, h * sy, dx * 1.6 + 14, y, PW, h);
      g.globalCompositeOperation = "source-over"; g.globalAlpha = .85;
      g.fillStyle = S.spot; g.fillRect(0, y, PW, 7);
      g.fillStyle = INK; g.fillRect(0, y + h - 4, PW, 5);
      g.globalAlpha = 1;
    }
  }
  function drawStorm(now) {
    const o = spr, T = now / 1000;
    if (!o.rainA) return;
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
    o.rainB.setTransform(new DOMMatrix([1, 0, 0, 1, (T * 140) % 220, (T * 620) % 220]));
    g.globalAlpha = .8; g.fillStyle = o.rainB; g.fillRect(0, 0, cv.width, cv.height);
    o.rainA.setTransform(new DOMMatrix([1.3, 0, 0, 1.3, (T * 260) % 286, (T * 1250) % 286]));
    g.globalAlpha = .9; g.fillStyle = o.rainA; g.fillRect(0, 0, cv.width, cv.height);
    g.restore();
  }
  function drawGrain(now) {
    const pat = spr.pat.grain;
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
    const f = Math.floor(now / 66);                                    // a new photocopy every other frame
    pat.setTransform(new DOMMatrix([1, 0, 0, 1, (f * 73) % 180, (f * 131) % 180]));
    g.globalAlpha = .5; g.fillStyle = pat; g.fillRect(0, 0, cv.width, cv.height);
    g.restore();
  }

  function draw(now, dt) {
    const t0 = performance.now();
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
    g.clearRect(0, 0, cv.width, cv.height);
    if (!cfg) return;
    g.setTransform(K, 0, 0, K, 0, 0);
    const sc = cfg.scenes[mode] || cfg.scenes.normal, ready = spr && st && S && cfg2 && cfg2.scenes[mode] === S;
    if (ready && S.geo === "city") drawSky(now, dt);
    else if (sc.moon) {                                                // (the sky not loaded yet: the halo alone)
      const [mx, my, mr] = sc.moon, b = .5 + .5 * Math.sin(now / 2700);
      const rg = g.createRadialGradient(mx, my, mr * .85, mx, my, mr * (1.9 + .5 * b));
      rg.addColorStop(0, sc.spot + "55"); rg.addColorStop(.35, sc.spot + "22"); rg.addColorStop(1, sc.spot + "00");
      g.globalAlpha = .55 + .45 * b; g.fillStyle = rg;
      g.fillRect(mx - mr * 2.6, my - mr * 2.6, mr * 5.2, mr * 5.2);
      g.globalAlpha = 1;
    }
    if (sc.lightning && bolt) {                                        // the whole scene takes the lightning's light
      g.globalAlpha = .17 * boltEnv(now); g.fillStyle = sc.spot; g.fillRect(0, 0, PW, PH * .8); g.globalAlpha = 1;
    }
    if (tints) drawScreens(now);
    if (ready) {
      if (S.geo === "city") drawCity(now, dt);
      else if (S.geo === "wall") drawWall(now, dt);
      else drawLair(now, dt);
      if (S.storm && !calm) drawStorm(now);
    }
    if (!calm) for (const d of dust) {                                 // xerox dust, adrift
      d.x += d.vx * dt; d.y += d.vy * dt;
      if (d.x < -20) d.x = PW + 10; else if (d.x > PW + 20) d.x = -10;
      if (d.y < -20) d.y = PH + 10; else if (d.y > PH + 20) d.y = -10;
      g.globalAlpha = d.a * (.55 + .45 * Math.sin(now / 900 + d.ph));
      g.fillStyle = d.dark ? "#0b0b0d" : "#f4f1e8";
      g.fillRect(d.x, d.y, d.s, d.s * (.6 + .4 * Math.sin(d.ph)));
    }
    if (ready) { drawTear(now); if (!calm) drawGrain(now); }
    g.globalAlpha = 1;
    perf.push(performance.now() - t0);
    if (perf.length > 240) perf.shift();
  }

  function step(t) {
    raf = 0;
    if (!live || RM) return;
    if (t - last >= 30 || !last) { draw(t, Math.min(.1, (t - (last || t)) / 1000)); last = t; }   // ~30 fps is plenty for scenery
    raf = requestAnimationFrame(step);
  }
  const kick = () => { if (!raf && live && root && !RM) raf = requestAnimationFrame(step); };
  // reduced motion: one still frame, redrawn only when something it shows arrives or moves
  let stillPending = 0;
  function paintStill() {
    if (!RM || !root || stillPending) return;
    stillPending = requestAnimationFrame(() => { stillPending = 0; draw(20000, 0); });
  }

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
    fetch(BASE + "life.json").then(r => r.json()).then(c => { cfg = c; if (!cfg.scenes[mode]) mode = "normal"; seedScreens(); paintStill(); }).catch(() => {});
    fetch(BASE + "life2.json").then(r => r.json()).then(c => { cfg2 = c; setupMotion(); if (cfg) seedScreens(); paintStill(); }).catch(() => {});
    kick();
  }
  function scene(name) {
    mode = name;
    if (!root) return;
    if (cfg && !cfg.scenes[mode]) mode = "normal";
    if (cfg2) setupMotion();
    if (cfg) seedScreens();
    if (root.parentElement === host) host.appendChild(root);   // stay over a bonus plate laid in after us
    paintStill();
  }
  function surge(ms = 420) {
    const now = performance.now();
    surgeUntil = now + ms;
    if (st && !calm) startTear(now, true);                    // the page asks for the scene to tear with it
  }
  // draw-time numbers for QA: the last 240 frames' draw() in ms (stats(true) also starts a new count)
  function stats(reset) {
    const a = perf.slice().sort((x, y) => x - y), n = a.length;
    if (reset) perf.length = 0;
    return n ? { n, median: a[n >> 1], p95: a[Math.floor(n * .95)], max: a[n - 1], buildMs } : { n: 0, buildMs };
  }

  window.SceneLife = { start, layout, scene, surge, stats, get on() { return !!root; } };
})();

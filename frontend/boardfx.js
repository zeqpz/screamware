/* SCREAMWARE: the board's comic + glitch effects - everything the page draws around and over the board on the
   round's beats (the symbols' own clips are Blender's, the scene's life is scenelife.js, the glitch layer is
   glitchfx.js). The zine's language: a comic sound effect for every paid cluster, halftone shock rings, spot-colour
   ink splats and 1-bit pixels, a CRT switching on, TV static, a DOS prompt, a page of the comic torn away.

   window.BoardFX = {
     cluster(rcs, sym, size, winX)   a cluster pays: its sound effect (AAAH! ZZAP! SHNK! ...) on a jagged starburst
                                     pops in by the win figure, wobbles and tears in two; a halftone shock ring and
                                     ink splats and pixels thrown from it; the board window shakes by the win's size,
                                     a big one splits its colours (GlitchFX); the icons break apart under it (index.html)
     dust(r, y, light)               a tile lands: a puff of paper dust at its foot (desktop)
     settle()                        a tumble has settled: the board gives a tiny bounce
     multUp(r, y, v)                 a cell multiplier goes up: its badge glitches (slices offset), pixel sparks fly
     scatter(r, y, kind)             a Scream / Death Screen lands: a CRT switching on in its cell, scanlines rolling
     staticOn(reel) / staticOff(reel) two scatters down: the reels still to land show TV static until they fill
     bomb(cells, me)                 the Glitch Bomb: KA-BLAM!, a double shockwave, debris
     command(rc, cmds, n, gold, verb) a DEL / ALL key: the command typed into a little DOS window by the key
     beam(box, ms, full)             the Upload Tower's beam: sparks off its falling front, a spray where it lands
     trigger(rcs, sym)               the scatters that start a bonus shout (SCREEE! / FLATLINE!)
     tier(wrap, head, lvl)           a big-win tier crossed: a turning halftone sunburst behind the title, a burst of
                                     sticker-coloured pixel confetti, a screen-wide tear (GlitchFX.tear)
     pageTear(colour, caption, at)   a page of the comic torn shut over the screen and ripped open again at `at` ms
                                     (the bonus intro in and out, the bonus end); resolves once it is shut
   }

   Rules it keeps (the same as glitchfx.js):
   - it never hides a result and never takes input: everything is pointer-events: none; on the board it sits under
     the win figures (.winpop z 5), and nothing here waits - the round never waits on an effect (pageTear at a
     bonus's end is the one thing awaited: its close, a quarter of a second);
   - every time is the round's clock (tempo(): Rapid and Skip compress it), and nothing an effect does feeds back
     into what the round shows (its randomness is cosmetic);
   - prefers-reduced-motion: nothing at all;
   - a desktop draws its particles on ONE canvas over the board (.bfxlayer), pooled, run only while something is in
     the air, and wiped in its own device pixels when the last thing has gone (index.html shardWipe's lesson);
   - a phone (window.MOBILE / html.mob) gets no canvas at all: the sound effect is one <img> moved by transform and
     opacity (two at most), the badge glitch (at most four at once), the CRT flash, the command window and a few
     confetti pieces. No filters, no blend modes, nothing left running, and nothing the size of the board or a reel
     animates: no shake / settle, no scanline sweep, no reel static (Engine's iPhone 12, 2026-12-05 - each was a
     composited layer at layout size x 9 under the scaled page). */
(function () {
  "use strict";
  const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const LITE = !!window.MOBILE;
  const INK = "#0B0B0D", PAPER = "#F4F1E8";
  const PAL = ["#B8FF1F", "#FF2E93", "#1FC8FF", "#FFE312", "#8A3CFF", "#FF3B2F"];
  // each symbol shouts in its sticker's spot colour (the ghost is paper-white: it shouts in cyan)
  const SPOT = { H1: "#B8FF1F", H2: "#FF2E93", H3: "#8A3CFF", H4: "#1FC8FF", L1: "#2F6BFF", L2: "#1FC8FF", L3: "#FFE312",
                 L4: "#FF3B2F", L5: "#FF8A1F", ZP: "#FFE312", ST: "#FF3B2F", GT: "#FFE312", GP: "#1FC8FF", BS: "#B8FF1F", DS: "#FF2E93" };
  const WORDS = { H1: "AAAH!", H2: "ZZAP!", H3: "SHNK!", H4: "CLAK!", L1: "KA-CHUNK!", L2: "WOOO!", L3: "HA HA!", L4: "BEEP!",
                  L5: "TIK TOK", ZP: "KA-BLAM!", GP: "ZWOOM!", BS: "SCREEE!", DS: "FLATLINE!" };
  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const el = id => document.getElementById(id);
  const rgbOf = c => { const n = parseInt(c.slice(1), 16); return `${n >> 16}, ${n >> 8 & 255}, ${n & 255}`; };
  // the round's clock: Rapid and Skip compress every effect (never below .3 of it: still a readable flick)
  const K = () => { try { return Math.max(.3, typeof tempo === "function" ? tempo() : 1); } catch (e) { return 1; } };
  const boxOf = (r, y) => (typeof cellBox === "function" ? cellBox(r, y) : null);
  const FONT = px => `700 ${px}px Fredoka, "Arial Black", sans-serif`;
  // QA's slow motion (qaSlow): the canvas's clock and every timer here run SLOW times slower (the page's own
  // animations are slowed with them through DevTools' Animation.setPlaybackRate - tools/screamware/qa_shots.py fx_*)
  let SLOW = 1;
  const clock = () => performance.now() / SLOW;
  const later = (fn, ms) => setTimeout(fn, ms * SLOW);
  const fired = {};   // QA: how many times each effect has gone off (census)
  const count = name => { fired[name] = (fired[name] || 0) + 1; };

  /* ------------------------------------------------------------------ sprites, drawn once each (no DOM) */
  const canvas = (w, h) => { const c = document.createElement("canvas"); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; };
  // a seeded random, so a word looks the same every time it is shouted
  function seeded(s) { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return () => ((h = Math.imul(h ^ (h >>> 15), 2246822507) ^ Math.imul(h ^ (h >>> 13), 3266489909)) >>> 0) / 4294967296; }

  // A comic sound effect: heavy slanted lettering, each letter tipped and bounced a little, in the spot colour with a
  // fat ink outline, the colour printed a hair off-register (a sliver of it peeks past the line) and a hard ink shadow,
  // on a jagged paper starburst shaded with Ben-Day dots of the same colour.
  const words = new Map();
  function wordSprite(text, col) {
    const key = text + "|" + col;
    if (words.has(key)) return words.get(key);
    const F = 112, SK = -.2, R = seeded(text);
    const m = canvas(4, 4).getContext("2d");
    m.font = FONT(F);
    const ch = [...text], adv = ch.map(c => c === " " ? F * .3 : m.measureText(c).width), track = -F * .035;
    const total = adv.reduce((s, a) => s + a, 0) + track * (ch.length - 1);
    const rx = total / 2 + F * .62, ry = F * 1.0;
    const cw = rx * 2 + F * .5, chh = ry * 2 + F * .45, cx = cw / 2 - F * .05, cy = chh / 2 - F * .06;
    const c = canvas(cw, chh), g = c.getContext("2d");
    // the burst: 20 spikes, every one its own length
    const N = 20, pts = [];
    for (let i = 0; i < N * 2; i++) {
      const a = (i + (R() - .5) * .5) / (N * 2) * Math.PI * 2, f = i % 2 ? .74 + R() * .08 : .98 + R() * .14;
      pts.push([cx + Math.cos(a) * rx * f, cy + Math.sin(a) * ry * f]);
    }
    const burst = (dx = 0, dy = 0) => { g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x + dx, y + dy) : g.moveTo(x + dx, y + dy)); g.closePath(); };
    burst(F * .08, F * .09); g.fillStyle = INK; g.fill();                      // the hard shadow
    burst(); g.fillStyle = PAPER; g.fill();
    g.save(); burst(); g.clip(); g.fillStyle = col;                            // Ben-Day dots, swelling to the edge
    const st = F * .12;
    for (let y = -ry * 1.2, row = 0; y < ry * 1.2; y += st * .87, row++) {
      for (let x = -rx * 1.2 + (row % 2 ? st / 2 : 0); x < rx * 1.2; x += st) {
        const d = Math.hypot(x / rx, y / ry), k = clamp((d - .42) / .6, 0, 1);
        if (k <= 0) continue;
        g.beginPath(); g.arc(cx + x, cy + y, st * .52 * Math.pow(k, .75), 0, Math.PI * 2); g.fill();
      }
    }
    g.restore();
    burst(); g.lineJoin = "miter"; g.lineWidth = F * .075; g.strokeStyle = INK; g.stroke();
    // the letters
    g.save();
    g.translate(cx, cy + F * .34);
    g.transform(1, 0, SK, 1, 0, 0);
    g.font = FONT(F); g.textAlign = "center"; g.textBaseline = "alphabetic"; g.lineJoin = "round";
    let x = -total / 2;
    ch.forEach((c, i) => {
      const w = adv[i];
      if (c !== " ") {
        const big = i === 0 ? 1.1 : 1;
        g.save();
        g.translate(x + w / 2, (R() - .5) * F * .14);
        g.rotate((R() - .5) * .22);
        g.scale(big * (.94 + R() * .14), big * (.94 + R() * .14));
        const lay = (dx, dy, fill, stroke, lw) => {
          g.save(); g.translate(dx, dy);
          if (stroke) { g.lineWidth = lw; g.strokeStyle = stroke; g.strokeText(c, 0, 0); }
          if (fill) { g.fillStyle = fill; g.fillText(c, 0, 0); }
          g.restore();
        };
        lay(F * .085, F * .095, INK, INK, F * .2);        // the hard shadow
        lay(F * .05, F * .04, col, col, F * .22);         // the colour, printed off-register
        lay(0, 0, null, INK, F * .19);                    // the ink line
        lay(0, 0, col, null, 0);                          // the colour
        lay(-F * .02, -F * .025, null, "rgba(255, 255, 255, .55)", F * .025);   // a glint along the top
        lay(0, 0, col, null, 0);
        g.restore();
      }
      x += w + track;
    });
    g.restore();
    const spr = { c, w: cw, h: chh, url: null };
    if (!document.fonts || document.fonts.check(FONT(40))) words.set(key, spr);   // kept once it is in its own face
    return spr;
  }
  // a phone shows the sound effect as a picture: the sprite, handed over once as a blob
  function spriteUrl(spr) {
    if (spr.url || spr.making) return;
    spr.making = true;
    // (a phone draws it only as that picture: its canvas - an IOSurface on iOS, ~0.7 MB a word - is let go once the
    // picture is made; a word whose face had not loaded yet is not kept and is made again the next time)
    spr.c.toBlob(b => {
      if (b) spr.url = URL.createObjectURL(b);
      spr.making = false;
      if (LITE && spr.url && spr.c) { spr.c.width = 0; spr.c.height = 0; spr.c = null; }
    }, "image/png");
  }

  // a halftone shock ring: Ben-Day dots on a band, biggest on its middle line
  const rings = {};
  function ringSprite(col) {
    if (rings[col]) return rings[col];
    const S = 256, c = canvas(S, S), g = c.getContext("2d"), st = 9;
    g.fillStyle = col;
    for (let y = 0, row = 0; y < S; y += st * .87, row++) {
      for (let x = row % 2 ? st / 2 : 0; x < S; x += st) {
        const d = Math.hypot(x - S / 2, y - S / 2) / (S / 2), k = 1 - Math.abs(d - .8) / .16;
        if (k <= 0) continue;
        g.beginPath(); g.arc(x, y, st * .56 * Math.pow(k, .8), 0, Math.PI * 2); g.fill();
      }
    }
    return (rings[col] = c);
  }
  // ink splats in a colour: a lumpy blob with an ink keyline and a few droplets, three ways
  const splats = {};
  function splatSprites(col) {
    if (splats[col]) return splats[col];
    const out = [];
    for (let v = 0; v < 3; v++) {
      const S = 80, c = canvas(S, S), g = c.getContext("2d"), n = 9 + v * 2, pts = [];
      for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, r = S * (.15 + Math.random() * .12); pts.push([S / 2 + Math.cos(a) * r, S / 2 + Math.sin(a) * r]); }
      g.beginPath();
      for (let i = 0; i <= n; i++) {
        const p = pts[i % n], q = pts[(i + 1) % n], mx = (p[0] + q[0]) / 2, my = (p[1] + q[1]) / 2;
        if (!i) g.moveTo(mx, my); else g.quadraticCurveTo(p[0], p[1], mx, my);
      }
      g.closePath();
      g.fillStyle = col; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke();
      for (let i = 0; i < 2 + v; i++) {
        const a = Math.random() * Math.PI * 2, d = S * rand(.32, .42), r = S * rand(.035, .065);
        g.beginPath(); g.arc(S / 2 + Math.cos(a) * d, S / 2 + Math.sin(a) * d, r, 0, Math.PI * 2);
        g.fill(); g.lineWidth = 2; g.stroke();
      }
      out.push(c);
    }
    return (splats[col] = out);
  }
  let dustSpr = null;
  function dustSprite() {
    if (dustSpr) return dustSpr;
    const S = 64, c = canvas(S, S), g = c.getContext("2d"), gr = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    gr.addColorStop(0, "rgba(244, 241, 232, .62)"); gr.addColorStop(.55, "rgba(244, 241, 232, .22)"); gr.addColorStop(1, "rgba(244, 241, 232, 0)");
    g.fillStyle = gr; g.fillRect(0, 0, S, S);
    return (dustSpr = c);
  }
  const glows = {};
  function glowSpr(col) {
    if (glows[col]) return glows[col];
    const S = 128, c = canvas(S, S), g = c.getContext("2d"), gr = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    gr.addColorStop(0, "rgba(255, 255, 255, 1)"); gr.addColorStop(.18, "rgba(255, 255, 255, .85)");
    gr.addColorStop(.4, `rgba(${rgbOf(col)}, .5)`); gr.addColorStop(1, `rgba(${rgbOf(col)}, 0)`);
    g.fillStyle = gr; g.fillRect(0, 0, S, S);
    return (glows[col] = c);
  }

  /* ------------------------------------------------------------------ the canvas over the board (desktop only) */
  const PAD = 140;                  // css px it reaches past the board on every side (debris may fly over the frame)
  let cv = null, g = null, res = 1, W = 0, H = 0, raf = 0, last = 0;
  const items = [];                 // sound effects, rings, flashes, emitters
  const POOL = 700, parts = [];     // the particle pool: pixels, splats, streaks, dust
  for (let i = 0; i < POOL; i++) parts.push({ on: false });
  let liveParts = 0, cursor = 0;
  const appFit = () => parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--fit")) || 1;
  function layer() {
    if (LITE || RM) return null;
    const bd = el("board");
    if (!bd || !bd.offsetWidth) return null;
    if (!cv) {
      cv = document.createElement("canvas");
      cv.className = "bfxlayer"; cv.setAttribute("aria-hidden", "true");
      bd.appendChild(cv);
      g = cv.getContext("2d");
    }
    const w = bd.offsetWidth + PAD * 2, h = bd.offsetHeight + PAD * 2;
    const r = clamp((window.devicePixelRatio || 1) * appFit(), .5, 2);   // the canvas at on-screen density
    if (w !== W || h !== H || (Math.abs(r - res) > .02 && !raf)) {
      W = w; H = h; res = r;
      cv.width = Math.round(w * r); cv.height = Math.round(h * r);
      cv.style.width = w + "px"; cv.style.height = h + "px";
      cv.style.left = -PAD + "px"; cv.style.top = -PAD + "px";
    }
    return g;
  }
  // wiped in the canvas's own pixels, whatever transform it is drawing under
  function wipe() { if (g) { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); } }
  function kick() { if (g && !raf) { last = 0; raf = requestAnimationFrame(step); } }

  function spawn(o) {
    for (let n = 0; n < POOL; n++) {
      const p = parts[cursor];
      cursor = (cursor + 1) % POOL;
      if (p.on) continue;
      p.on = true; p.age = 0; p.rot = 0; p.vrot = 0; p.g = 0; p.drag = .96; p.s1 = p.s0 = 1; p.spr = null; p.flut = 0;
      Object.assign(p, o);
      liveParts++;
      return p;
    }
    return null;   // the pool is full: this one is not thrown
  }
  // pixels (1-bit squares) thrown out from a point
  function pixels(x, y, n, cols, sp, size, life, up = 0) {
    for (let i = 0; i < n; i++) {
      const a = rand(0, Math.PI * 2), v = sp * rand(.35, 1);
      spawn({ t: 0, x: x + rand(-4, 4), y: y + rand(-4, 4), vx: Math.cos(a) * v, vy: Math.sin(a) * v - up * rand(.5, 1), g: sp * .045, drag: .95,
        size: Math.round(size * rand(.6, 1.25)), col: pick(cols), life: life * rand(.7, 1.15) });
    }
  }
  function streaks(x, y, n, cols, sp, life, w = 2.4, spread = Math.PI * 2, dir = 0) {
    for (let i = 0; i < n; i++) {
      const a = dir + rand(-spread / 2, spread / 2), v = sp * rand(.5, 1);
      spawn({ t: 2, x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: sp * .03, drag: .92, size: w * rand(.7, 1.2), col: pick(cols), life: life * rand(.7, 1.1) });
    }
  }
  function splatsOut(x, y, n, col, sp, size, life) {
    const sprs = splatSprites(col);
    for (let i = 0; i < n; i++) {
      const a = rand(0, Math.PI * 2), v = sp * rand(.4, 1);
      spawn({ t: 1, spr: pick(sprs), x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - sp * .3, g: sp * .05, drag: .94, size: size * rand(.6, 1.2),
        rot: rand(0, 6.3), vrot: rand(-.12, .12), s0: .4, s1: 1, life: life * rand(.75, 1.15) });
    }
  }

  function step(now) {
    raf = 0;
    if (!g) return;
    wipe();
    const real = performance.now();
    const dt = (last ? Math.min(3, (real - last) / (1000 / 60)) : 1) / SLOW;
    last = real;
    now = clock();
    const base = () => g.setTransform(res, 0, 0, res, PAD * res, PAD * res);   // board px
    base();
    g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
    // under it all: the rings and the light
    for (const it of items) if (it.kind === "ring" || it.kind === "flash") draw(it, now);
    // the particles: dust, then splats, then pixels, then streaks on top
    if (liveParts) {
      for (let pass = 0; pass < 4; pass++) {
        const t = pass === 0 ? 3 : pass - 1;
        for (const p of parts) {
          if (!p.on || p.t !== t) continue;
          p.age += dt * (1000 / 60);
          if (p.age >= p.life) { p.on = false; liveParts--; continue; }
          const drag = Math.pow(p.drag, dt);
          p.vx *= drag; p.vy = p.vy * drag + p.g * dt;
          p.x += p.vx * dt; p.y += p.vy * dt; p.rot += p.vrot * dt;
          const q = p.age / p.life;
          if (t === 0) {          // a pixel: square to the grid, blinking out at the end
            g.globalAlpha = q < .75 ? 1 : (Math.floor(p.age / 40) % 2 ? .2 : 1 - q);
            g.fillStyle = p.col;
            const s = p.size;
            g.fillRect(Math.round(p.x - s / 2), Math.round(p.y - s / 2), s, s);
          } else if (t === 1) {   // a splat: it swells in, turns and drops
            const s = p.size * (p.s0 + (p.s1 - p.s0) * Math.min(1, q * 5));
            g.globalAlpha = q < .7 ? 1 : 1 - (q - .7) / .3;
            const co = Math.cos(p.rot) * res, si = Math.sin(p.rot) * res;
            g.setTransform(co, si, -si, co, (p.x + PAD) * res, (p.y + PAD) * res);
            g.drawImage(p.spr, -s / 2, -s / 2, s, s);
            base();
          } else if (t === 2) {   // a spark: a streak drawn out by its speed
            g.globalAlpha = 1 - q;
            g.strokeStyle = p.col; g.lineWidth = p.size; g.lineCap = "square";
            g.beginPath(); g.moveTo(p.x - p.vx * 2.6, p.y - p.vy * 2.6); g.lineTo(p.x, p.y); g.stroke();
          } else {                // paper dust: a soft puff that spreads and thins
            const s = p.size * (1 + q * 1.4);
            g.globalAlpha = (q < .15 ? q / .15 : 1 - (q - .15) / .85) * .9;
            g.drawImage(dustSprite(), p.x - s / 2, p.y - s / 2, s, s);
          }
        }
      }
      g.globalAlpha = 1;
    }
    // the emitters and the sound effects, over the particles
    for (const it of items) if (it.kind !== "ring" && it.kind !== "flash") draw(it, now);
    for (let i = items.length - 1; i >= 0; i--) if (items[i].done) items.splice(i, 1);
    g.globalAlpha = 1; g.globalCompositeOperation = "source-over";
    if (items.length || liveParts) raf = requestAnimationFrame(step);
    else { wipe(); last = 0; }   // the last thing has gone: nothing is left on the canvas
  }

  const outBack = p => { const c1 = 2.2, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
  function draw(it, now) {
    const age = now - it.t0;
    if (age < 0) return;
    const p = age / it.dur;
    if (p >= 1) { it.done = true; return; }
    base2();
    if (it.kind === "ring") {
      const e = 1 - Math.pow(1 - p, 3), r = it.r0 + (it.r1 - it.r0) * e;
      g.globalAlpha = (p < .1 ? p / .1 : 1 - Math.pow((p - .1) / .9, 1.4)) * (it.a || 1);
      g.drawImage(it.spr, it.x - r, it.y - r, r * 2, r * 2);
    } else if (it.kind === "flash") {
      const r = it.r * (.7 + .5 * (1 - Math.pow(1 - p, 3)));
      g.globalCompositeOperation = "lighter";
      g.globalAlpha = .45 * Math.pow(1 - p, 2);
      g.drawImage(glowSpr(it.col), it.x - r, it.y - r, r * 2, r * 2);
      g.globalCompositeOperation = "source-over";
    } else if (it.kind === "word") {
      drawWord(it, age, p);
    } else if (it.kind === "beam") {
      // sparks off the beam's front as it falls (its front: t squared down the box, the foot at 62% of its time)
      const fall = it.ms * .62;
      if (age < fall) {
        const f = Math.pow(age / fall, 2), fy = it.y + it.h * f, n = 2 + Math.round(f * 3);
        for (let i = 0; i < n; i++) {
          const x = it.x + it.w * rand(.12, .88), side = x < it.x + it.w / 2 ? -1 : 1;
          spawn({ t: 2, x, y: fy, vx: side * rand(1.5, 5.5), vy: rand(-4.5, 1), g: .22, drag: .93, size: rand(1.6, 3), col: pick(it.cols), life: rand(260, 460) });
          if (Math.random() < .35) spawn({ t: 0, x, y: fy, vx: side * rand(.6, 3), vy: rand(-3, .5), g: .18, drag: .95, size: Math.round(rand(3, 6)), col: pick(it.cols), life: rand(300, 520) });
        }
      } else if (!it.landed) {
        it.landed = true;
        const fy = it.y + it.h;
        streaks(it.x + it.w / 2, fy, it.full ? 26 : 16, it.cols, 7.5, 520, 2.6, Math.PI * 1.1, -Math.PI / 2);
        pixels(it.x + it.w / 2, fy - 6, it.full ? 22 : 12, it.cols, 4.2, 6, 620, 3);
      }
    }
    g.globalAlpha = 1;
  }
  function base2() { g.setTransform(res, 0, 0, res, PAD * res, PAD * res); }
  // a sound effect's life: it pops in past its size and back (overshoot), wobbles, then tears in two and the halves
  // fall away from each other
  const IN = .15, TEAR = .7;
  function drawWord(it, age, p) {
    const { spr } = it, s0 = it.h / spr.h;
    if (p < TEAR) {
      let sc, rot;
      if (p < IN) { const e = outBack(p / IN); sc = .25 + .75 * e; rot = it.rot + (1 - e) * -16; }
      else { const u = age / 1000; sc = 1 + .035 * Math.sin(u * 23) * (1 - (p - IN) / (TEAR - IN) * .6); rot = it.rot + 2.6 * Math.sin(u * 17 + 1); }
      g.globalAlpha = p < IN * .5 ? p / (IN * .5) : 1;
      const s = s0 * sc, a = rot * Math.PI / 180, co = Math.cos(a) * s * res, si = Math.sin(a) * s * res;
      g.setTransform(co, si, -si, co, (it.x + PAD) * res, (it.y + PAD) * res);
      g.drawImage(spr.c, -spr.w / 2, -spr.h / 2);
      return;
    }
    const q = (p - TEAR) / (1 - TEAR), e = q * q;
    g.globalAlpha = 1 - Math.pow(q, 1.6);
    for (const side of [-1, 1]) {
      const a = (it.rot + side * 34 * e) * Math.PI / 180, s = s0;
      const dx = side * it.h * (.25 * q + .5 * e) * (spr.w / spr.h) * .5, dy = it.h * (.15 * q + .9 * e) * (side > 0 ? 1.15 : 1);
      const co = Math.cos(a) * s * res, si = Math.sin(a) * s * res;
      g.setTransform(co, si, -si, co, (it.x + dx + PAD) * res, (it.y + dy + PAD) * res);
      g.save();
      g.beginPath();
      const edge = side < 0 ? -spr.w / 2 - 4 : spr.w / 2 + 4;
      g.moveTo(edge, -spr.h / 2 - 4);
      for (const [tx, ty] of it.tear) g.lineTo(tx, ty);
      g.lineTo(edge, spr.h / 2 + 4);
      g.closePath();
      g.clip();
      g.drawImage(spr.c, -spr.w / 2, -spr.h / 2);
      g.restore();
    }
  }
  function tearLine(spr) {
    const pts = [], n = 9, x0 = spr.w * rand(-.08, .08);
    for (let i = 0; i <= n; i++) pts.push([x0 + spr.w * (i % 2 ? .05 : -.04) * rand(.4, 1.3) + (i / n - .5) * spr.w * .1, -spr.h / 2 - 4 + (spr.h + 8) * i / n]);
    return pts;
  }

  /* ------------------------------------------------------------------ the sound effect, both tiers */
  let phoneWords = 0;
  function shout(text, col, x, y, h, rot = rand(-7, 7)) {
    const spr = wordSprite(text, col), k = K();
    if (!LITE) {
      if (!layer()) return;
      items.push({ kind: "word", spr, x, y, h, rot, t0: clock(), dur: 760 * k, tear: tearLine(spr) });
      kick();
      return;
    }
    // a phone: the sprite as one picture over the board, popped in and squashed out by transform and opacity
    if (!spr.url) { spriteUrl(spr); return; }   // the first time a word is wanted it is still being made: next time
    if (phoneWords >= 2) return;
    const fx = el("fxLayer");
    if (!fx) return;
    const img = new Image();
    img.className = "bfx-word"; img.alt = ""; img.decoding = "sync"; img.draggable = false;
    img.src = spr.url;
    const w = h * spr.w / spr.h;
    Object.assign(img.style, { left: (x - w / 2).toFixed(1) + "px", top: (y - h / 2).toFixed(1) + "px", width: w.toFixed(1) + "px", height: h.toFixed(1) + "px" });
    fx.appendChild(img);
    phoneWords++;
    const ms = 760 * k, R = r => `rotate(${(rot + r).toFixed(1)}deg)`;
    img.animate([
      { transform: `scale(.25) ${R(-16)}`, opacity: 0 },
      { transform: `scale(1.14) ${R(3)}`, opacity: 1, offset: .12 },
      { transform: `scale(.95) ${R(-2)}`, opacity: 1, offset: .24 },
      { transform: `scale(1.03) ${R(1.5)}`, opacity: 1, offset: .44 },
      { transform: `scale(1) ${R(0)}`, opacity: 1, offset: .7 },
      { transform: `translateY(18%) scale(1.1, .12) ${R(5)}`, opacity: 0 },
    ], { duration: ms, easing: "linear", fill: "both" });
    later(() => { img.remove(); phoneWords--; }, ms + 60);
  }
  // every sound effect made ahead, one per idle moment, once the face is in (a phone makes its pictures too)
  function warm() {
    if (RM) return;
    const jobs = Object.keys(WORDS).map(k => [WORDS[k], SPOT[k]]);
    const idle = window.requestIdleCallback ? f => requestIdleCallback(f, { timeout: 2000 }) : f => setTimeout(f, 200);
    const next = () => {
      const j = jobs.shift();
      if (!j) return;
      const spr = wordSprite(j[0], j[1]);
      if (LITE) spriteUrl(spr);
      idle(next);
    };
    const go = () => setTimeout(() => idle(next), 2500);
    if (document.fonts && document.fonts.load) document.fonts.load(FONT(100)).then(go, go); else go();
    if (!LITE) { const i = new Image(); i.src = "assets/fx/sun.webp"; held.push(i); }   // the big win's sunburst (desktop)
  }
  const held = [];

  /* ------------------------------------------------------------------ the board window moves (both tiers) */
  const bfit = bd => { const f = bd.offsetWidth ? bd.getBoundingClientRect().width / bd.offsetWidth : 1; return f > .05 ? f : 1; };
  // a shake of the board window by how big the moment is (k 0-1): a few px for a small win, more for a big one, much
  // less on a phone. On `translate`, so it rides on the board's own pops (transform) and lean-in (scale).
  // (phones: none - an animated #board is a layer the size of the board's LAYOUT x DPR^2 under the scaled page, ~48 MB on
  // an iPhone 12, with a layer for everything over it: Engine's iPhone 12 crashed at a play, 2026-12-05)
  function shake(k) {
    const bd = el("board");
    if (RM || LITE || !bd || !bd.animate) return;
    const amp = (LITE ? .8 + 1.6 * k : 1.6 + 6.5 * k) / bfit(bd), n = 7, kf = [];
    for (let i = 0; i <= n; i++) {
      const f = i / n, d = i === 0 || i === n ? 0 : amp * Math.pow(1 - f, 1.3);
      kf.push({ offset: f, translate: `${(d * (i % 2 ? 1 : -1) * rand(.6, 1)).toFixed(2)}px ${(d * rand(-.7, .7)).toFixed(2)}px` });
    }
    if (bd._bfxMove) bd._bfxMove.cancel();
    bd._bfxMove = bd.animate(kf, { duration: (200 + 220 * k) * K(), easing: "linear" });
  }
  function settle() {
    const bd = el("board");
    if (RM || LITE || !bd || !bd.animate) return;   // (phones: the board never moves whole, as shake)
    count("settle");
    const a = (LITE ? 1.4 : 2.6) / bfit(bd);
    if (bd._bfxMove) bd._bfxMove.cancel();
    bd._bfxMove = bd.animate([{ translate: "0 0" }, { translate: `0 ${a.toFixed(2)}px`, offset: .32 }, { translate: `0 ${(-a * .4).toFixed(2)}px`, offset: .66 }, { translate: "0 0" }],
      { duration: 280 * K(), easing: "cubic-bezier(.3, .6, .4, 1)" });
  }
  // a band of scanlines running down the board's window, its leading edge lit in the colour
  function sweep(col, ms = 420) {
    const bd = el("board");
    if (RM || LITE || !bd) return;   // (phones: none - the band is a third of the board, ~11 MB as a layer on an iPhone 12)
    let box = bd.querySelector(".bfx-sweep");
    if (!box) { box = document.createElement("div"); box.className = "bfx-sweep"; box.setAttribute("aria-hidden", "true"); box.appendChild(document.createElement("i")); bd.appendChild(box); }
    const band = box.firstChild;
    band.style.setProperty("--c", rgbOf(col));
    if (band._a) band._a.cancel();
    band._a = band.animate([{ transform: "translateY(-105%)", opacity: 1 }, { transform: "translateY(240%)", opacity: 1, offset: .8 }, { transform: "translateY(335%)", opacity: 0 }],
      { duration: ms * K(), easing: "cubic-bezier(.4, 0, .7, 1)", fill: "forwards" });
  }

  /* ------------------------------------------------------------------ the round's moments */
  function centreOf(boxes) {
    const x0 = Math.min(...boxes.map(b => b.x)), y0 = Math.min(...boxes.map(b => b.y));
    const x1 = Math.max(...boxes.map(b => b.x + b.w)), y1 = Math.max(...boxes.map(b => b.y + b.h));
    return { x: (x0 + x1) / 2, y: (y0 + y1) / 2, w: x1 - x0, h: y1 - y0, mx: boxes.reduce((s, b) => s + b.x + b.w / 2, 0) / boxes.length,
             my: boxes.reduce((s, b) => s + b.y + b.h / 2, 0) / boxes.length };
  }
  function cluster(rcs, sym, size, winX = 0) {
    if (RM || !rcs || !rcs.length || typeof cellBox !== "function") return;
    count("cluster");
    const boxes = rcs.map(([r, y]) => boxOf(r, y)), C = centreOf(boxes), cw = boxes[0].w, chh = boxes[0].h;
    const col = SPOT[sym] || "#B8FF1F", k = K();
    const sz = clamp(((size || rcs.length) - 5) / 12, 0, 1), big = clamp(Math.log10(1 + Math.max(0, winX)) / 2, 0, 1), pw = Math.max(sz, big);
    // the win figure sits on the cluster's tile nearest its middle (placeWinChip): the sound effect goes a row above
    // it (below, from the top row), never on it - and it is drawn under the figure anyway
    const mr = rcs.reduce((s, p) => s + p[0], 0) / rcs.length, my = rcs.reduce((s, p) => s + p[1], 0) / rcs.length;
    let best = 0, bd = Infinity;
    rcs.forEach(([r, y], i) => { const d = (r - mr) ** 2 + (y - my) ** 2; if (d < bd) { bd = d; best = i; } });
    const cb = boxes[best], up = rcs[best][1] > 0 ? -1 : 1;
    const spr = wordSprite(WORDS[sym] || "WHAM!", col);
    // (owner, 2026-12-02: "the kaboom FX are covering our exit animations - make them smaller") about 0.6 of its old size
    const h = Math.min(chh * (.85 + .45 * sz + .25 * big), cw * 2.6 * spr.h / spr.w);   // by the cluster's size and worth
    const bdEl = el("board"), bw = bdEl ? bdEl.offsetWidth : 1000, w = h * spr.w / spr.h;
    const x = clamp(cb.x + cb.w / 2, w / 2 - PAD * .6, bw - w / 2 + PAD * .6), y = cb.y + cb.h / 2 + up * chh * .98;
    shout(WORDS[sym] || "WHAM!", col, x, y, h);
    shake(.15 + .85 * pw);
    // (2026-12-02) no scanline sweep in the colour over the whole board, and no flash: they washed the board in green
    if (pw > .45 && window.GlitchFX) GlitchFX.burst(el("board"), 200, 1.15);   // a big one: the board splits its colours
    if (LITE || !layer()) return;
    const t0 = clock();
    items.push({ kind: "ring", spr: ringSprite(col), x: C.mx, y: C.my, r0: cw * .2, r1: Math.max(C.w, C.h) * .32 + cw * (.25 + .25 * pw), t0, dur: 560 * k, a: .5 });
    if (pw > .3) items.push({ kind: "ring", spr: ringSprite(PAPER), x: C.mx, y: C.my, r0: cw * .15, r1: Math.max(C.w, C.h) * .28 + cw * .2, t0: t0 + 70 * k, dur: 480 * k, a: .4 });
    // ink splats from the cluster, and pixels off every one of its tiles
    const nSplat = Math.round(2 + 3 * pw);
    for (let i = 0; i < nSplat; i++) { const b = pick(boxes); splatsOut(b.x + b.w / 2, b.y + b.h / 2, 1, col, (5 + 5 * pw) / k, cw * rand(.1, .18), 700 * k); }
    const per = Math.max(1, Math.min(2, Math.round(24 / boxes.length)));
    for (const b of boxes) pixels(b.x + b.w / 2, b.y + b.h / 2, per, [col, col, PAPER, INK], (3.5 + 3 * pw) / k, Math.max(3, cw * .045), 640 * k, 2);
    kick();
  }

  function dust(r, y, light) {
    if (RM || LITE || !layer()) return;
    const b = boxOf(r, y);
    if (!b) return;
    count("dust");
    const fx = b.x + b.w / 2, fy = b.y + b.h * .93, n = light ? 2 : 4;
    for (let i = 0; i < n; i++) {
      const side = i % 2 ? 1 : -1;
      spawn({ t: 3, x: fx + side * b.w * rand(.05, .25), y: fy, vx: side * rand(.6, 1.6), vy: rand(-.6, -.15), g: 0, drag: .93, size: b.w * rand(.22, .36), life: rand(320, 460) * K() });
    }
    for (let i = 0; i < (light ? 1 : 3); i++) spawn({ t: 0, x: fx + rand(-.3, .3) * b.w, y: fy, vx: rand(-1.6, 1.6), vy: rand(-2.4, -.8), g: .16, drag: .96, size: 3, col: pick([PAPER, PAPER, INK]), life: rand(260, 420) * K() });
    kick();
  }

  // a multiplier goes up: its badge glitches (two slices of it knocked sideways, off-register), pixels fly off it
  let gl = 0;
  function multUp(r, y, v) {
    if (RM || typeof badgeEls === "undefined") return;
    const b = badgeEls[r] && badgeEls[r][y], span = b && b.firstChild;
    count("multUp");
    if (!span || b.hidden) return;
    if (!LITE || gl < 4) {
      span.dataset.v = span.textContent;
      b.classList.remove("bfxgl");
      void b.offsetWidth;
      b.classList.add("bfxgl");
      gl++;
      clearTimeout(b._bfxT);
      b._bfxT = later(() => { b.classList.remove("bfxgl"); gl--; }, 380 * K());
    }
    if (LITE || !layer()) return;
    const cb = boxOf(r, y), x = cb.x + cb.w - cb.w * .2, yy = cb.y + cb.h - cb.h * .16;
    const heat = typeof heatColour === "function" ? heatColour(v) : "#FFE312";
    pixels(x, yy, 7, [heat, heat, "#ffffff", PAPER], 3.4 / K(), Math.max(3, cb.w * .05), 420 * K(), 2.2);
    streaks(x, yy, 4, [heat, "#ffffff"], 5 / K(), 300 * K(), 2, Math.PI, -Math.PI / 2);
    kick();
  }

  // a Scream / Death Screen lands: a CRT switching on in its cell - a dot, a bright line across, the picture opening
  // out of it - with scanlines rolling over it, and a scanline sweep down the board
  function scatter(r, y, kind) {
    if (RM) return;
    const fx = el("fxLayer"), b = boxOf(r, y);
    if (!fx || !b) return;
    count("scatter");
    const col = kind === "DS" ? "#FF2E93" : "#B8FF1F", k = K();
    const e = document.createElement("i");
    e.className = "bfx-crt";
    e.style.setProperty("--c", rgbOf(col));
    Object.assign(e.style, { left: b.x + "px", top: b.y + "px", width: b.w + "px", height: b.h + "px" });
    fx.appendChild(e);
    const ms = 600 * k;
    e.animate([
      { transform: "scale(.06, .04)", opacity: 1 },
      { transform: "scale(1.35, .06)", opacity: 1, offset: .3 },
      { transform: "scale(1.25, .07)", opacity: 1, offset: .4 },
      { transform: "scale(1.06, 1)", opacity: .95, offset: .62 },
      { transform: "scale(1.02, 1)", opacity: 0 },
    ], { duration: ms, easing: "cubic-bezier(.2, .7, .3, 1)", fill: "both" });
    later(() => e.remove(), ms + 40);
    sweep(col, 380);
    if (!LITE && layer()) { streaks(b.x + b.w / 2, b.y + b.h / 2, 8, [col, "#ffffff"], 6 / k, 300 * k, 2, Math.PI * .5, 0); streaks(b.x + b.w / 2, b.y + b.h / 2, 8, [col, "#ffffff"], 6 / k, 300 * k, 2, Math.PI * .5, Math.PI); kick(); }
  }

  // TV static on a reel still to land (two scatters down): pre-made noise jumped about in steps - one small picture
  // (phones: none - the noise is a picture 3 x 3 the reel's size moved for as long as the reel spins, a composited layer of
  // ~36 MB per reel on an iPhone 12, and up to five run at once on a near miss)
  function staticOn(reel) {
    if (RM || LITE || !reel || reel._bfxStatic) return;
    const fx = el("fxLayer");
    if (!fx) return;
    count("staticOn");
    const s = document.createElement("div");
    s.className = "bfx-static"; s.setAttribute("aria-hidden", "true");
    s.appendChild(document.createElement("i"));
    Object.assign(s.style, { left: reel.offsetLeft + "px", top: reel.offsetTop + "px", width: reel.offsetWidth + "px", height: reel.offsetHeight + "px" });
    fx.appendChild(s);
    reel._bfxStatic = s;
    requestAnimationFrame(() => s.classList.add("on"));
    later(() => staticOff(reel), 9000);   // never left behind
  }
  function staticOff(reel) {
    const s = reel && reel._bfxStatic;
    if (!s) return;
    reel._bfxStatic = null;
    s.classList.add("off");
    later(() => s.remove(), 300);
  }

  // the Glitch Bomb goes off: KA-BLAM! on the bomb, a shockwave in two rings, a white flash, debris everywhere
  function bomb(cells, me) {
    if (RM || !me) return;
    const b = boxOf(me[0], me[1]);
    if (!b) return;
    count("bomb");
    const area = (cells && cells.length ? cells : [me]).map(([r, y]) => boxOf(r, y)), C = centreOf(area), k = K();
    shout("KA-BLAM!", "#FFE312", b.x + b.w / 2, b.y + b.h / 2, Math.min(b.h * 1.3, b.w * 2.8 * 245 / 640), rand(-9, 9));   // (2026-12-02: smaller)
    shake(1);
    if (LITE || !layer()) return;
    const t0 = clock();
    items.push({ kind: "flash", col: "#FFE312", x: b.x + b.w / 2, y: b.y + b.h / 2, r: b.w * 1.1, t0, dur: 320 * k });
    items.push({ kind: "ring", spr: ringSprite("#FFE312"), x: b.x + b.w / 2, y: b.y + b.h / 2, r0: b.w * .3, r1: Math.max(C.w, C.h) * .55 + b.w * .5, t0, dur: 600 * k, a: .6 });
    items.push({ kind: "ring", spr: ringSprite("#FF2E93"), x: b.x + b.w / 2, y: b.y + b.h / 2, r0: b.w * .15, r1: Math.max(C.w, C.h) * .42 + b.w * .3, t0: t0 + 90 * k, dur: 560 * k, a: .5 });
    const cols = ["#FFE312", "#FFE312", "#FF2E93", PAPER, INK, "#B8FF1F"];
    pixels(b.x + b.w / 2, b.y + b.h / 2, 24, cols, 8 / k, Math.max(3, b.w * .055), 760 * k, 3);
    streaks(b.x + b.w / 2, b.y + b.h / 2, 10, ["#ffffff", "#FFE312", "#FF2E93"], 10 / k, 420 * k, 2.4);
    splatsOut(b.x + b.w / 2, b.y + b.h / 2, 4, "#FFE312", 7 / k, b.w * .18, 820 * k);
    splatsOut(b.x + b.w / 2, b.y + b.h / 2, 2, "#FF2E93", 6 / k, b.w * .14, 760 * k);
    kick();
  }

  // a DEL / ALL key: the command typed into a little DOS window by the key, then the files it deleted counted
  function command(rc, cmds, n, gold, verb = "DELETED") {
    if (RM || !rc) return;
    const fx = el("fxLayer"), b = boxOf(rc[0], rc[1]), bd = el("board");
    if (!fx || !b || !bd) return;
    count("command");
    const k = K(), w = Math.max(150, b.w * (LITE ? 2.9 : 2)), fs = Math.max(10, b.w * (LITE ? .19 : .13));   // a phone draws the board small: a bigger window
    const win = document.createElement("div");
    win.className = "bfx-cmd" + (gold ? " gold" : "");
    win.setAttribute("aria-hidden", "true");
    win.innerHTML = `<div class="bc-bar"><b>C:\\${gold ? "ALL" : "DEL"}.EXE</b><i>×</i></div><pre></pre>`;
    const pre = win.querySelector("pre");
    const lines = [...cmds.map(c => "C:\\>" + c), `${n} FILE(S) ${verb}`];
    // over the key's scratch card (170 x 120 round the key's middle), or under it where the board's top is too close
    const hh = fs * 1.36 * (lines.length + 1.6) + fs * 1.6;
    const above = b.y + b.h / 2 - 60 - 14 - hh > -bd.offsetHeight * .02;
    Object.assign(win.style, { width: w.toFixed(0) + "px", fontSize: fs.toFixed(1) + "px", left: clamp(b.x + b.w / 2, w / 2, bd.offsetWidth - w / 2).toFixed(0) + "px",
      top: (above ? b.y + b.h / 2 - 60 - 14 - hh : b.y + b.h / 2 + 60 + 14).toFixed(0) + "px" });
    fx.appendChild(win);
    win.animate([{ transform: "scale(.4, .06)", opacity: 0 }, { transform: "scale(1.05, 1)", opacity: 1, offset: .7 }, { transform: "none", opacity: 1 }],
      { duration: 150 * k, easing: "steps(4, end)", fill: "both" });
    // typed a character at a time; the count comes up once the wipe has gone through
    const text = lines.join("\n"), cmdLen = text.length - lines[lines.length - 1].length;
    let i = 0;
    const per = 26 * k;
    const type = () => {
      if (!win.isConnected) return;
      i = Math.min(text.length, i + 1);
      pre.textContent = text.slice(0, i);
      if (i < cmdLen) later(type, per * (text[i] === "\n" ? 6 : 1));
      else if (i < text.length) later(type, i === cmdLen ? 520 * k : per * .5);
    };
    later(type, 140 * k);
    const life = 140 * k + cmdLen * per + 520 * k + 800 * k;
    later(() => {
      if (!win.isConnected) return;
      win.animate([{ transform: "none", opacity: 1 }, { transform: "scale(1.04, .06)", opacity: 1, offset: .7 }, { transform: "scale(0, .02)", opacity: 0 }],
        { duration: 160 * k, easing: "ease-in", fill: "both" });
      later(() => win.remove(), 170 * k);
    }, life);
  }

  // the Upload Tower's beam: sparks thrown off its front as it falls, a spray where it lands (desktop)
  function beam(box, ms, full) {
    if (RM || LITE || !box || !ms || !layer()) return;
    count("beam");
    items.push({ kind: "beam", x: box.x, y: box.y, w: box.w, h: box.h, ms, full, t0: clock(), dur: ms * .62 + 60,
      cols: full ? ["#FFE312", "#ffffff", "#B8FF1F"] : ["#B8FF1F", "#ffffff", "#1FC8FF", "#FF2E93"] });
    kick();
  }

  // the scatters that start a bonus shout
  function trigger(rcs, sym) {
    if (RM || !rcs || !rcs.length) return;
    const boxes = rcs.map(([r, y]) => boxOf(r, y)).filter(Boolean);
    if (!boxes.length) return;
    count("trigger");
    const C = centreOf(boxes), col = SPOT[sym] || "#B8FF1F", h = boxes[0].h * 1.25;   // (2026-12-02: was 2 rows)
    // over the scatters' middle, unless that is a scatter itself: then a row above it
    const onOne = boxes.some(b => C.mx > b.x && C.mx < b.x + b.w && C.my > b.y && C.my < b.y + b.h);
    shout(WORDS[sym] || "SCREEE!", col, C.mx, C.my - (onOne ? boxes[0].h * .9 : 0), h, rand(-6, 6));
    if (LITE || !layer()) return;
    const t0 = clock(), k = K();
    for (const b of boxes) items.push({ kind: "ring", spr: ringSprite(col), x: b.x + b.w / 2, y: b.y + b.h / 2, r0: b.w * .25, r1: b.w * .9, t0, dur: 600 * k, a: .6 });
    for (const b of boxes) pixels(b.x + b.w / 2, b.y + b.h / 2, 5, [col, PAPER, INK], 5 / k, Math.max(3, b.w * .05), 700 * k, 2);
    kick();
  }

  /* ------------------------------------------------------------------ the big win */
  const TIER_COL = ["#B8FF1F", "#FF2E93", "#1FC8FF", "#FFE312"];
  function tier(wrap, head, lvl) {
    if (RM || !wrap || !head) return;
    count("tier");
    const col = TIER_COL[lvl] || TIER_COL[0];
    // a halftone sunburst turning slowly behind the title - and behind the figure too: it sits in .twin under the
    // figure's plate (z -1), centred on the title, so no ray ever crosses the amount (desktop: one masked layer, turned
    // by the compositor)
    const twin = wrap.querySelector(".twin");
    if (!LITE && twin) {
      let sun = twin.querySelector(":scope > .bfx-sun");
      if (!sun) {
        sun = document.createElement("i");
        sun.className = "bfx-sun"; sun.setAttribute("aria-hidden", "true");
        sun.style.setProperty("--sun", 'url("assets/fx/sun.webp")');
        twin.prepend(sun);
      }
      const w = head.offsetWidth * 1.9;
      // (the title is centred across .twin by its own translate, which offsets do not see: across, it is .twin's middle)
      Object.assign(sun.style, { left: (twin.clientWidth / 2).toFixed(0) + "px", top: (head.offsetTop + head.offsetHeight / 2).toFixed(0) + "px", width: w.toFixed(0) + "px" });
      sun.style.setProperty("--c", col);
      sun.classList.add("on");
      if (sun.animate) sun.animate([{ scale: .55, opacity: 0 }, { scale: 1.12, opacity: 1, offset: .45 }, { scale: 1, opacity: 1 }], { duration: 520, easing: "cubic-bezier(.2, .9, .3, 1.2)" });
    }
    confetti(wrap, head, lvl, col);
    if (window.GlitchFX) {
      if (GlitchFX.tear) GlitchFX.tear(.9 + lvl * .35);
      const logo = head.querySelector(".twlogo.on");
      if (logo) later(() => GlitchFX.burst(logo, 200 + lvl * 40, 1.3 + lvl * .2), 260);
    }
  }
  // a burst of sticker-coloured pixel confetti from behind the title: thrown up and out, fluttering down, gone - under
  // the figure, never over it (a burst at each tier crossed, not a rain: owner, 2026-11-10 "remove all the things
  // falling behind it")
  function confetti(wrap, head, lvl, col) {
    const twin = wrap.querySelector(".twin"), r = head.getBoundingClientRect();
    if (!twin || !r.width) return;
    const box = document.createElement("div");
    box.className = "bfx-conf"; box.setAttribute("aria-hidden", "true");
    box.style.left = (r.left + r.width / 2).toFixed(0) + "px";
    box.style.top = (r.top + r.height * .55).toFixed(0) + "px";
    wrap.insertBefore(box, twin);
    const n = LITE ? 12 + lvl * 2 : 34 + lvl * 10, u = Math.min(innerWidth, innerHeight), cols = [col, col, ...PAL, PAPER];
    let longest = 0;
    for (let i = 0; i < n; i++) {
      const p = document.createElement("i"), sz = u * rand(.011, .025) * (LITE ? 1.2 : 1);
      p.style.setProperty("--w", sz.toFixed(1) + "px");
      p.style.setProperty("--h", (sz * (Math.random() < .5 ? 1 : rand(.45, .7))).toFixed(1) + "px");
      p.style.setProperty("--k", pick(cols));
      box.appendChild(p);
      const a = rand(-Math.PI * .95, -Math.PI * .05), sp = u * rand(.18, .48), dx = Math.cos(a) * sp, dy = Math.sin(a) * sp * .8;
      const fall = u * rand(.25, .5), rot = rand(-540, 540), ms = rand(1300, 2100), fl = rand(2, 4);
      const kf = [];
      for (let j = 0; j <= 6; j++) {
        const f = j / 6, out = 1 - Math.pow(1 - Math.min(1, f / .35), 3), drop = Math.pow(Math.max(0, f - .25) / .75, 1.6);
        kf.push({ offset: f, opacity: f > .8 ? 1 - (f - .8) / .2 : 1,
          transform: `translate(${(dx * out + dx * .25 * f).toFixed(1)}px, ${(dy * out + fall * drop).toFixed(1)}px) rotate(${(rot * f).toFixed(0)}deg) scale(1, ${Math.cos(f * Math.PI * fl).toFixed(2)})` });
      }
      p.animate(kf, { duration: ms, easing: "linear", fill: "both", delay: rand(0, 90) });
      longest = Math.max(longest, ms + 90);
    }
    later(() => box.remove(), longest + 60);
  }

  /* ------------------------------------------------------------------ a page of the comic torn shut and open */
  // Two sheets of the zine slam together over the screen and meet on a ragged tear (ink-edged, Ben-Day dotted in the
  // spot colour, a caption box on the first: MEANWHILE... / LATER...), hold, then rip apart again - at `openAt` ms
  // after the call. Resolves once they are shut, so what changes under them changes unseen. A desktop's: a phone
  // keeps the plain fades it had (two full-screen layers are too dear there).
  function pageTear(colour, caption = "", openAt = 600) {
    if (RM || LITE || !document.body.animate) return Promise.resolve();
    count("pageTear");
    const col = colour || getComputedStyle(document.documentElement).getPropertyValue("--spot").trim() || "#B8FF1F";
    const host = document.createElement("div");
    host.className = "bfx-tear"; host.setAttribute("aria-hidden", "true");
    host.style.setProperty("--c", rgbOf(col.length === 7 ? col : "#B8FF1F"));
    // the tear: from a little right of the middle at the top to a little left of it at the foot, ragged all the way
    const pts = [], n = 16;
    for (let i = 0; i <= n; i++) pts.push([52 + (i / n - .5) * -14 + rand(-1.6, 1.6), i / n * 100]);
    const poly = (side, shift) => {
      const edge = side < 0 ? "-2%" : "102%", tear = pts.map(([x, y]) => `calc(${x.toFixed(2)}% + ${shift}px) ${y.toFixed(2)}%`);
      return `polygon(${edge} -2%, ${tear.join(", ")}, ${edge} 102%)`;
    };
    const sheet = (side, cls) => {
      const s = document.createElement("b");
      s.className = "bfx-sheet " + cls;
      s.innerHTML = `<i class="ink"></i><i class="paper"></i>`;
      s.querySelector(".ink").style.clipPath = poly(side, side < 0 ? 14 : -14);
      s.querySelector(".paper").style.clipPath = poly(side, 0);
      host.appendChild(s);
      return s;
    };
    const a = sheet(-1, "a"), b = sheet(1, "b");
    if (caption) { const cap = document.createElement("em"); cap.className = "bfx-cap"; cap.textContent = caption; a.appendChild(cap); }
    document.body.appendChild(host);
    const CLOSE = 230, OPEN = 420;
    a.animate([{ transform: "translateX(-104%) rotate(-4deg)" }, { transform: "translateX(1.5%) rotate(.4deg)", offset: .75 }, { transform: "none" }],
      { duration: CLOSE, easing: "cubic-bezier(.25, .8, .35, 1)", fill: "both" });
    b.animate([{ transform: "translateX(104%) rotate(4deg)" }, { transform: "translateX(-1.5%) rotate(-.4deg)", offset: .75 }, { transform: "none" }],
      { duration: CLOSE, easing: "cubic-bezier(.25, .8, .35, 1)", fill: "both" });
    if (window.GlitchFX) later(() => GlitchFX.blocks(null, 6, 140), CLOSE - 40);
    const at = Math.max(CLOSE + 60, openAt);
    later(() => {
      a.animate([{ transform: "none" }, { transform: "translate(-4%, 1%) rotate(-1.5deg)", offset: .18 }, { transform: "translate(-118%, 9%) rotate(-9deg)" }],
        { duration: OPEN, easing: "cubic-bezier(.55, 0, .85, .45)", fill: "forwards" });
      b.animate([{ transform: "none" }, { transform: "translate(4%, -1%) rotate(1.5deg)", offset: .18 }, { transform: "translate(118%, -9%) rotate(8deg)" }],
        { duration: OPEN, easing: "cubic-bezier(.55, 0, .85, .45)", fill: "forwards" });
      later(() => host.remove(), OPEN + 40);
    }, at);
    later(() => host.remove(), at + OPEN + 1500);   // whatever happens, it never stays
    return new Promise(r => later(r, CLOSE));
  }

  /* ------------------------------------------------------------------ QA: what is still up */
  function census() {
    let left = 0;
    if (cv && g) {   // read back through a copy made for reading (no readback warning in the console)
      const c = canvas(cv.width, cv.height), r = c.getContext("2d", { willReadFrequently: true });
      r.drawImage(cv, 0, 0);
      const d = r.getImageData(0, 0, c.width, c.height).data;
      for (let i = 3; i < d.length; i += 4) if (d[i] > 8) left++;
    }
    return { items: items.length, particles: liveParts, running: !!raf, canvas: cv ? [cv.width, cv.height] : null, left, fired: { ...fired },
      dom: document.querySelectorAll(".bfx-word, .bfx-crt, .bfx-static, .bfx-cmd, .bfx-conf, .bfx-tear").length };
  }

  if (!RM) {
    if (document.readyState === "complete") warm(); else addEventListener("load", warm, { once: true });
  }
  function qaSlow(f) { SLOW = Math.max(1, +f || 1); }
  window.BoardFX = { qaSlow, cluster, dust, settle, multUp, scatter, staticOn, staticOff, bomb, command, beam, trigger, tier, pageTear, shake, sweep, census,
                     lite: LITE, off: RM, WORDS, SPOT };
})();

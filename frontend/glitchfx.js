/* SCREAMWARE: the glitch layer - the game's signature (docs/IDEATION.md section 7). Code only, no art.

   window.GlitchFX = {
     burst(el | null, ms, strength)   a few frames of bad signal on an element (null: the board, and the scene behind
                                      it from strength 1): its rows torn sideways in bands, red split one way and
                                      cyan the other, tear lines across it
     blocks(el | null, n, ms)         datamosh: n pixel blocks flash over it for a couple of frames (a tumble)
     popups(n, opts)                  the scareware gag: n little error windows spawn in a cascade round the edge of
                                      the screen and close themselves. opts: { life, stagger, msgs, colours }
     wipe(kind, colour) -> Promise    a scene change: "tear" (torn paper strips shut across the screen and pull away)
                                      or "dots" (a halftone screen swells shut and opens); resolves when it is shut
     scanlines(on)                    scanlines and a slow rolling bar over the scene (not over the board)
     haunt(el, opts)                  now and then a burst on an element at rest (the logo)
     tear(strength)                   a screen-wide tear: full-width bands knocked sideways for a few frames (a big
                                      win's tier crossed - boardfx.js)
   }

   Rules it keeps:
   - it never hides a result and never takes input: every piece is pointer-events: none, a burst lasts a fraction of
     a second, pop-ups keep off the middle of the screen (where the board's result and the win figure are);
   - prefers-reduced-motion: nothing at all;
   - a phone (window.MOBILE / html.mob) gets only the cheap versions - a few small elements moved by transform and
     opacity: tear lines, blocks, at most three pop-ups, the strip wipe. No filter is ever set there, no blend mode,
     no full-screen layer is kept, and nothing runs at idle (haunt and scanlines do nothing).
   Desktop uses one shared SVG filter (bands of displacement + channel split), set only for the frames of a burst. */
(function () {
  "use strict";
  const RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const LITE = !!window.MOBILE;
  const NS = "http://www.w3.org/2000/svg";
  const INK = "#0B0B0D", PAPER = "#F4F1E8";
  const SPOTS = ["#B8FF1F", "#FF2E93", "#1FC8FF", "#FFE312"];
  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const $ = id => document.getElementById(id);

  // short, silly, and all our own - nothing here names a real product
  const MSGS = [
    ["ERROR", "SCREAM.EXE has stopped screaming", ["OK?"]],
    ["WARNING", "Too many skulls", ["OK", "MORE"]],
    ["???", "OK?", ["OK", "OK!!"]],
    ["ALERT", "Your luck is infected", ["NICE"]],
    ["FATAL", "Fun overflow at 0xBADC0DE", ["OH NO"]],
    ["MISSING", "BRAIN.JAR not found", ["LOOK AGAIN"]],
    ["NOTICE", "They are watching. Wave?", ["WAVE"]],
    ["DISK", "Disk full of screams", ["DELETE NONE"]],
    ["404", "Chill not found", ["PANIC"]],
    ["HELLO", "REAPER.DLL wants to say hi", ["HI", "NO"]],
    ["SYSTEM", "TEETH.SYS is chattering", ["SHHH"]],
    ["CONFIRM", "Delete all skulls?", ["YES", "ALSO YES"]],
    ["VIRUS", "Virus found. It likes you.", ["AWW"]],
    ["POWER", "Low memory. High voltage.", ["ZAP"]],
    ["CHOOSE", "Abort, Retry, Scream?", ["SCREAM"]],
    ["UPLOAD", "Uploading scream... 99%", ["WAIT"]],
    ["INFO", "This window is fine.", ["SURE"]],
    ["OOPS", "Something broke. It was us.", ["LOL"]],
  ];

  // Sound: the glitch layer has no files of its own (the sound pass added none) - it borrows the game's, quietly:
  // sfx_pop for a pop-up opening (each of a cascade a touch higher), the menu's swish for a tear and for a wipe.
  let sndAt = 0;
  function snd(name, rate, vol, gap = 0) {
    const now = performance.now();
    if (gap && now - sndAt < gap) return;
    if (gap) sndAt = now;
    try { if (typeof window.sfx === "function" && !document.hidden) window.sfx(name, rate, { vol }); } catch (e) { /* no sound is no harm */ }
  }

  let styled = false, layer = null;
  function css() {
    if (styled) return;
    styled = true;
    const s = document.createElement("style");
    s.id = "glitchfx-css";
    s.textContent = `
      #glitchfx, #glitchwipe { position: fixed; inset: 0; pointer-events: none; overflow: hidden; }
      #glitchfx { z-index: 59; }
      #glitchwipe { z-index: 57; }
      #glitchfx * , #glitchwipe * { pointer-events: none; }
      /* (phones: a fixed element is a composited layer of its own - the whole screen at DPR^2, ~9 MB on an iPhone 12 -
         held for good once made. There it is absolute (the page never scrolls: the same place) and not drawn while
         nothing is in it. Engine's iPhone 12, 2026-12-05) */
      html.mob #glitchfx, html.mob #glitchwipe { position: absolute; }
      html.mob #glitchfx:empty, html.mob #glitchwipe:empty { display: none; }
      .gfx-bar, .gfx-blk { position: absolute; }
      .gfx-pop { position: absolute; width: var(--w); color: ${INK}; background: ${PAPER}; border: 3px solid ${INK}; box-shadow: 5px 5px 0 ${INK};
        font: 700 calc(var(--w) * .064)/1.22 "Courier New", Courier, ui-monospace, monospace; text-align: left; transform-origin: 50% 50%; }
      .gfx-pop .gp-bar { display: flex; align-items: center; justify-content: space-between; gap: .5em; padding: .22em .3em .22em .5em; border-bottom: 3px solid ${INK};
        letter-spacing: .1em; text-transform: uppercase;
        background: linear-gradient(90deg, var(--k) 40%, transparent 95%), radial-gradient(${INK} 27%, transparent 29%) 0 0 / 6px 6px, var(--k); }
      .gfx-pop .gp-bar i { flex: none; width: 1.25em; height: 1.25em; display: grid; place-items: center; font-style: normal; line-height: 1;
        background: ${PAPER}; border: 2px solid ${INK}; box-shadow: 2px 2px 0 ${INK}; }
      .gfx-pop .gp-body { display: flex; align-items: center; gap: .7em; padding: .75em .8em .5em; }
      .gfx-pop .gp-ico { flex: none; position: relative; width: 2.1em; height: 1.9em; background: ${INK}; clip-path: polygon(50% 0, 100% 100%, 0 100%); }
      .gfx-pop .gp-ico::before { content: ""; position: absolute; inset: 14% 12% 7%; background: #FFE312; clip-path: polygon(50% 0, 100% 100%, 0 100%); }
      .gfx-pop .gp-ico::after { content: "!"; position: absolute; left: 0; right: 0; bottom: 4%; text-align: center; font-size: 1.15em; line-height: 1; }
      .gfx-pop p { margin: 0; }
      .gfx-pop .gp-btns { display: flex; justify-content: center; gap: .6em; padding: 0 .7em .7em; }
      .gfx-pop .gp-btns u { text-decoration: none; padding: .12em .8em; background: #fff; border: 2px solid ${INK}; box-shadow: 2px 2px 0 ${INK}; white-space: nowrap; }
      .gfx-strip { position: absolute; left: -12%; width: 124%; }
      #gfx-scan { position: fixed; inset: 0; z-index: 0; pointer-events: none; opacity: 0; transition: opacity .6s ease; overflow: hidden;
        background: repeating-linear-gradient(0deg, rgba(0, 0, 0, .2) 0 1px, transparent 1px 3px); }
      #gfx-scan.on { opacity: 1; }
      #gfx-scan i { position: absolute; left: 0; right: 0; top: 0; height: 16vh; background: linear-gradient(180deg, transparent, rgba(255, 255, 255, .055) 50%, transparent);
        animation: gfxRoll 6.5s linear infinite; }
      #gfx-scan:not(.on) i { animation: none; }
      @keyframes gfxRoll { from { transform: translateY(-20vh); } to { transform: translateY(104vh); } }
    `;
    document.head.appendChild(s);
  }
  function host(id) {
    css();
    let el = $(id);
    if (!el) { el = document.createElement("div"); el.id = id; el.setAttribute("aria-hidden", "true"); document.body.appendChild(el); }
    return el;
  }
  const stage = () => layer || (layer = host("glitchfx"));
  const rectOf = el => { const r = (el || $("board") || document.body).getBoundingClientRect(); return r.width ? r : { left: 0, top: 0, width: innerWidth, height: innerHeight }; };

  /* ---------- the shared filter (desktop): noise that varies only DOWN the picture pushes its rows sideways in
     bands, the red channel and the cyan pair are offset apart, and the whole thing jumps a pixel or two ---------- */
  let filt = null;
  const live = new Map();      // element -> { until, k, was }
  let ftimer = 0;
  function filter() {
    if (filt) return filt;
    const svg = document.createElementNS(NS, "svg");
    svg.setAttribute("aria-hidden", "true");
    svg.style.cssText = "position:absolute;width:0;height:0;overflow:hidden;pointer-events:none";
    const f = document.createElementNS(NS, "filter");
    f.setAttribute("id", "gfx-tear");
    for (const [k, v] of [["x", "-6%"], ["y", "-4%"], ["width", "112%"], ["height", "108%"], ["color-interpolation-filters", "sRGB"]]) f.setAttribute(k, v);
    f.innerHTML =
      `<feTurbulence type="fractalNoise" baseFrequency="0.00001 0.1" numOctaves="1" seed="1" result="n"/>` +
      `<feColorMatrix in="n" type="matrix" values="1 0 0 0 0  0 0 0 0 .5  0 0 0 0 0  0 0 0 0 1" result="m"/>` +
      `<feDisplacementMap in="SourceGraphic" in2="m" scale="0" xChannelSelector="R" yChannelSelector="G" result="d"/>` +
      `<feColorMatrix in="d" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r"/>` +
      `<feOffset in="r" dx="0" dy="0" result="ro"/>` +
      `<feColorMatrix in="d" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" result="c"/>` +
      `<feOffset in="c" dx="0" dy="0" result="co"/>` +
      `<feBlend in="ro" in2="co" mode="screen" result="b"/>` +
      `<feOffset in="b" dx="0" dy="0"/>`;
    svg.appendChild(f); document.body.appendChild(svg);
    const c = f.children;
    filt = { turb: c[0], disp: c[2], red: c[4], cyan: c[6], jump: c[8] };
    return filt;
  }
  function ftick() {
    ftimer = 0;
    const now = performance.now();
    let k = 0;
    for (const [el, s] of live) {
      if (now >= s.until || !el.isConnected) { el.style.filter = s.was; live.delete(el); }
      else k = Math.max(k, s.k);
    }
    if (!live.size) return;
    const F = filter(), split = rand(2, 5) * k;
    F.turb.setAttribute("seed", String(Math.floor(rand(1, 999))));
    F.turb.setAttribute("baseFrequency", `0.00001 ${rand(.03, .2).toFixed(3)}`);
    F.disp.setAttribute("scale", (Math.random() < .2 ? 0 : rand(8, 26) * k).toFixed(1));     // now and then a frame of colour split alone
    F.red.setAttribute("dx", split.toFixed(1)); F.cyan.setAttribute("dx", (-split).toFixed(1));
    F.jump.setAttribute("dx", (rand(-3, 3) * k).toFixed(1)); F.jump.setAttribute("dy", rand(-1.2, 1.2).toFixed(1));
    for (const [el, s] of live) el.style.filter = "url(#gfx-tear)" + (s.was ? " " + s.was : "");
    ftimer = setTimeout(ftick, rand(38, 70));
  }
  function tearOn(el, ms, k) {
    const s = live.get(el);
    if (s) { s.until = Math.max(s.until, performance.now() + ms); s.k = Math.max(s.k, k); }
    else live.set(el, { until: performance.now() + ms, k, was: el.style.filter || "" });
    if (!ftimer) ftick();
  }

  /* ---------- tear lines and pixel blocks: a few small elements, flashed for a couple of frames (every device) ---------- */
  function flashes(cls, r, n, ms, make) {
    const st = stage();
    for (let i = 0; i < n; i++) {
      const e = document.createElement("i");
      e.className = cls;
      make(e, r);
      st.appendChild(e);
      const t0 = rand(0, ms * .4);
      if (e.animate) {
        e.animate([{ opacity: 0, transform: "translateX(0)" }, { opacity: 1, transform: `translateX(${rand(-14, 14).toFixed(0)}px)`, offset: .1 },
          { opacity: 1, transform: `translateX(${rand(-14, 14).toFixed(0)}px)`, offset: .6 }, { opacity: 0, transform: "translateX(0)" }],
          { duration: ms, delay: t0, easing: "steps(3, end)", fill: "both" });
      }
      setTimeout(() => e.remove(), ms + t0 + 40);
    }
  }
  function bars(el, ms, k) {
    const r = rectOf(el), n = Math.min(LITE ? 3 : 7, 2 + Math.round(k * 2));
    flashes("gfx-bar", r, n, Math.max(90, ms), (e, r) => {
      const w = r.width * rand(.25, 1), h = Math.max(2, rand(2, 3 + 5 * k));
      Object.assign(e.style, { left: (r.left + rand(-.04, 1.04 - w / r.width) * r.width).toFixed(0) + "px", top: (r.top + rand(.02, .96) * r.height).toFixed(0) + "px",
        width: w.toFixed(0) + "px", height: h.toFixed(0) + "px", background: pick(["#1FC8FF", "#FF2E93", "#ffffff", "#B8FF1F"]) });
    });
  }
  function blocks(el, n = 5, ms = 130) {
    if (RM) return;
    const r = rectOf(el);
    flashes("gfx-blk", r, Math.min(n, LITE ? 4 : 16), ms, (e, r) => {
      const w = r.width * rand(.03, .11), h = r.height * rand(.015, .06);
      Object.assign(e.style, { left: (r.left + rand(0, 1) * (r.width - w)).toFixed(0) + "px", top: (r.top + rand(0, 1) * (r.height - h)).toFixed(0) + "px",
        width: w.toFixed(0) + "px", height: h.toFixed(0) + "px", background: pick([...SPOTS, "#ffffff", INK]) });
    });
  }

  // strength: under .75 it is tear lines and a few blocks only (spin start: nothing is filtered); from .75 the
  // element itself tears through the filter; from 1 (and no element named) the scene behind the board tears too
  function burst(el, ms = 200, strength = 1) {
    if (RM) return;
    const board = $("board");
    const targets = el ? [el] : [board, strength >= 1 ? $("bgwall") : null].filter(Boolean);
    if (!targets.length) return;
    bars(targets[0], ms, strength);
    blocks(targets[0], Math.round(2 + strength * 3), Math.max(110, ms * .7));
    if (strength >= 1.2) snd("swishIn", 1.5 - Math.min(.5, strength * .15), Math.min(.9, .3 + strength * .2), 260);   // a big one is heard
    if (LITE || strength < .75) return;             // a phone: the lines and blocks are the whole of it
    for (const t of targets) tearOn(t, ms, strength);
  }

  // A screen-wide tear (a big-win tier crossed, boardfx.js): full-width bands across the whole window - ink, white and
  // the spot colours - knocked sideways for a few frames. Thin and gone in a fifth of a second, so the figure under
  // them is never lost. Every device (a phone: four bands).
  function tear(strength = 1) {
    if (RM) return;
    const r = { left: 0, top: 0, width: innerWidth, height: innerHeight };
    const n = Math.min(LITE ? 4 : 11, 3 + Math.round(strength * 3)), ms = 170 + 50 * Math.min(2, strength);
    flashes("gfx-bar", r, n, ms, (e, r) => {
      const h = Math.max(2, rand(2, 4 + 7 * strength));
      Object.assign(e.style, { left: "-6%", width: "112%", top: (rand(.04, .96) * r.height).toFixed(0) + "px", height: h.toFixed(0) + "px",
        background: pick(["#ffffff", INK, ...SPOTS]), opacity: 0 });
    });
    snd("swishIn", 1.35, .35, 260);
  }

  /* ---------- pop-ups ---------- */
  let cascade = null;
  // The part of the screen a pop-up may not sit on: the board's icons (its frame's edges may be overlapped) - that
  // is where the result, the win title and the win figure are. A pop-up goes beside it, over it or under it.
  function keepClear() {
    const b = $("board"), r = b && b.getBoundingClientRect();
    if (!r || !r.width) return { x0: innerWidth * .27, x1: innerWidth * .73, y0: innerHeight * .12, y1: innerHeight * .8 };
    return { x0: r.left + r.width * .07, x1: r.right - r.width * .07, y0: r.top - r.height * .02, y1: r.bottom - r.height * .1 };
  }
  const overlap = (x, y, w, h, k) => Math.max(0, Math.min(x + w, k.x1) - Math.max(x, k.x0)) * Math.max(0, Math.min(y + h, k.y1) - Math.max(y, k.y0)) / (w * h);
  function place(w, h) {
    const W = innerWidth, H = innerHeight, k = keepClear();
    if (cascade && cascade.left > 0) {            // the next of a cascade: stepped down and across, like stacked windows
      cascade.left--;
      const x = cascade.x + w * .12, y = cascade.y + w * .11;
      if (x + w < W - 4 && y + h < H - 4 && overlap(x, y, w, h, k) < .1) { cascade.x = x; cascade.y = y; return [x, y]; }
    }
    let best = null;
    for (let i = 0; i < 24; i++) {
      const x = rand(4, Math.max(5, W - w - 10)), y = rand(H * .02, Math.max(H * .03, H * .97 - h));
      const o = overlap(x, y, w, h, k);
      if (!best || o < best.o) best = { x, y, o };
      if (o < .06) break;
    }
    cascade = { x: best.x, y: best.y, left: Math.floor(rand(0, 3)) };
    return best.o < .45 ? [best.x, best.y] : null;      // nowhere clear enough (a tiny window): none is shown
  }
  function spawn(o) {
    const st = stage(), u = Math.min(innerWidth, innerHeight);
    const [title, text, btns] = pick(o.msgs || MSGS);
    const w = Math.round(Math.max(132, Math.min(300, u * (LITE ? .44 : .3))));
    const el = document.createElement("div");
    el.className = "gfx-pop";
    el.style.setProperty("--w", w + "px");
    el.style.setProperty("--k", pick(o.colours || SPOTS));
    el.innerHTML = `<div class="gp-bar"><b></b><i>×</i></div><div class="gp-body"><span class="gp-ico"></span><p></p></div><div class="gp-btns"></div>`;
    el.querySelector("b").textContent = title;
    el.querySelector("p").textContent = text;
    for (const b of btns) { const k = document.createElement("u"); k.textContent = b; el.querySelector(".gp-btns").appendChild(k); }
    const at = place(w, w * .56);
    if (!at) return;
    Object.assign(el.style, { left: at[0].toFixed(0) + "px", top: at[1].toFixed(0) + "px" });
    st.appendChild(el);
    const life = o.life || rand(900, 1700), tilt = rand(-2.5, 2.5).toFixed(1);
    if (el.animate) {
      el.animate([{ transform: `scale(.5) rotate(${tilt}deg)`, opacity: 0 }, { transform: `scale(1.06) rotate(${tilt}deg)`, opacity: 1, offset: .7 }, { transform: `scale(1) rotate(${tilt}deg)`, opacity: 1 }],
        { duration: 130, easing: "steps(4, end)", fill: "both" });
      setTimeout(() => { if (el.isConnected) el.animate([{ transform: `scale(1) rotate(${tilt}deg)`, opacity: 1 }, { transform: `scale(1.04, .06) rotate(${tilt}deg)`, opacity: 1, offset: .7 }, { transform: "scale(0, .02)", opacity: 0 }],
        { duration: 150, easing: "ease-in", fill: "both" }); }, life);
    }
    setTimeout(() => el.remove(), life + 170);
  }
  function popups(n = 4, o = {}) {
    if (RM) return;
    n = Math.max(0, Math.min(n, LITE ? 3 : 14));
    cascade = null;
    for (let i = 0; i < n; i++) setTimeout(() => { spawn(o); snd("pop", .82 + i * .045, .34); }, i * (o.stagger || 105) + rand(0, 50));
  }

  /* ---------- wipes ---------- */
  // a ragged vertical edge for a torn strip: points down its left and right sides
  function ragged() {
    const L = [], R = [];
    for (let i = 0; i <= 8; i++) { const y = i / 8 * 100; L.push(`${rand(0, 3).toFixed(1)}% ${y}%`); R.push(`${rand(97, 100).toFixed(1)}% ${y}%`); }
    return `polygon(${L.join(",")},${R.reverse().join(",")})`;
  }
  function wipe(kind = "tear", colour = "#B8FF1F") {
    if (RM) return Promise.resolve();
    const st = host("glitchwipe"), IN = 210, HOLD = 250, OUT = 260;
    snd("swishIn", .8, .6);
    setTimeout(() => snd("swishOut", .85, .5), IN + HOLD);
    if (kind === "dots" && !LITE && window.CSS && CSS.registerProperty) {
      try { CSS.registerProperty({ name: "--gfx-r", syntax: "<number>", inherits: false, initialValue: "0" }); } catch (e) { /* registered already */ }
      const d = document.createElement("div");
      const m = "radial-gradient(circle, #000 calc(var(--gfx-r) * 23px), transparent calc(var(--gfx-r) * 23px + 1px)) 0 0 / 30px 30px";
      d.style.cssText = `position:absolute;inset:0;background:${INK};-webkit-mask:${m};mask:${m}`;
      st.appendChild(d);
      d.animate([{ "--gfx-r": 0 }, { "--gfx-r": 1, offset: IN / (IN + HOLD + OUT) }, { "--gfx-r": 1, offset: (IN + HOLD) / (IN + HOLD + OUT) }, { "--gfx-r": 0 }],
        { duration: IN + HOLD + OUT, easing: "linear", fill: "both" });
      setTimeout(() => d.remove(), IN + HOLD + OUT + 60);
      return new Promise(r => setTimeout(r, IN));
    }
    const n = LITE ? 4 : 7, cols = [INK, PAPER, colour, INK, colour, PAPER, INK];
    for (let i = 0; i < n; i++) {
      const s = document.createElement("i");
      s.className = "gfx-strip";
      const from = i % 2 ? 112 : -112;
      Object.assign(s.style, { top: (i / n * 100 - .6) + "%", height: (100 / n + 1.2) + "%", background: cols[i % cols.length], clipPath: ragged() });
      st.appendChild(s);
      const T = IN + HOLD + OUT, d = i * 16;
      s.animate([{ transform: `translateX(${from}%)` }, { transform: "translateX(0)", offset: IN / T }, { transform: "translateX(0)", offset: (IN + HOLD) / T }, { transform: `translateX(${-from}%)` }],
        { duration: T, delay: d, easing: "cubic-bezier(.3, .7, .3, 1)", fill: "both" });
      setTimeout(() => s.remove(), T + d + 60);
    }
    return new Promise(r => setTimeout(r, IN + n * 16));
  }

  /* ---------- scanlines over the scene (desktop) ---------- */
  function scanlines(on) {
    if (RM || LITE) return;
    css();
    let el = $("gfx-scan");
    if (!el) {
      if (!on) return;
      el = document.createElement("div");
      el.id = "gfx-scan"; el.setAttribute("aria-hidden", "true");
      el.appendChild(document.createElement("i"));
      const app = $("app");                         // before the game in the page: over the scene, under the board and the HUD
      (app && app.parentNode ? app.parentNode : document.body).insertBefore(el, app || null);
      void el.offsetWidth;
    }
    el.classList.toggle("on", !!on);
  }

  /* ---------- an element at rest that tears now and then (the logo) ---------- */
  function haunt(el, { every = [9000, 21000], ms = [160, 300], strength = 1.3 } = {}) {
    if (RM || LITE || !el) return;
    const go = () => {
      if (!el.isConnected) return;
      if (!document.hidden) burst(el, rand(ms[0], ms[1]), strength);
      setTimeout(go, rand(every[0], every[1]));
    };
    setTimeout(go, rand(every[0], every[1]));
  }

  window.GlitchFX = { burst, blocks, popups, wipe, scanlines, haunt, tear, lite: LITE, off: RM, MSGS };
})();

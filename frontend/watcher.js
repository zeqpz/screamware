/* SCREAMWARE: THE WATCHER - a wood-panel TV whose screen is a face (docs/IDEATION.md section 6). It stands where
   High Peaks' yeti stood (right of the board on a landscape window) and reacts to the round. Six drawn faces
   (assets/watcher/face_0..5.webp, art/screamware/cut/r2_watcher_*): no rig, no canvas.

   window.Watcher = {
     mount(hostEl) -> Promise<boolean>   the box it stands in (its feet on the box's bottom edge, centred)
     react(kind)   -> boolean            "anticipation" (held until the next react / idle), "win", "big_win", "bonus",
                                         "lose"; a smaller reaction never cuts a bigger one short
                                         (bonus > big_win > lose > win); anticipation and idle always cut in
     idle()                              back to the idle face
     destroy()
   }
   idle -> face 0, and now and then a glance (face 5); anticipation -> 1; win -> 2; big_win -> 3; bonus -> 4; lose -> 5.
   Every swap goes through a few frames of glitch - the picture cut into strips knocked sideways, the old face and
   the new one alternating, cyan and magenta split off its edges - and the set lands with a small squash-bounce.

   A phone (window.MOBILE) and reduced motion get a still face swap only: no strips, no bounce, no glances - nothing
   moves at idle, no filter is ever set. charReact in index.html calls Watcher.react(kind). */
(function () {
  "use strict";
  const BASE = "assets/watcher/face_";
  const FACE = { idle: 0, anticipation: 1, win: 2, big_win: 3, bonus: 4, lose: 5, glance: 5 };
  const HOLD = { win: 1500, big_win: 2800, bonus: 3200, lose: 1900 };      // ms a reaction's face is held
  const RANK = { win: 1, lose: 2, big_win: 3, bonus: 4 };
  const ASPECT = 489 / 528;
  const CUTS = [0, .16, .37, .55, .78, 1];                                 // the strips a glitch frame is cut into
  const LITE = !!window.MOBILE || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const url = n => BASE + n + ".webp";
  const rand = (a, b) => a + Math.random() * (b - a);

  let root = null, set = null, img = null, strips = [], cur = 0, want = 0, swapping = false;
  let rank = 0, until = 0, backT = 0, glanceT = 0, frameT = 0, held = false;
  const W = (window.Watcher = {});

  function css() {
    if (document.getElementById("watcher-css")) return;
    const s = document.createElement("style");
    s.id = "watcher-css";
    s.textContent = `
      .watcher { position: absolute; inset: 0; pointer-events: none; }
      .watcher .wset { position: absolute; left: 50%; bottom: 0; height: 100%; aspect-ratio: ${ASPECT.toFixed(4)}; max-width: 100%;
        translate: -50% 0; transform-origin: 50% 100%; }
      .watcher .wface { position: absolute; inset: 0; width: 100%; height: 100%; display: block; object-fit: contain; object-position: 50% 100%; }
      .watcher .wstrip { position: absolute; left: 0; right: 0; display: none; background-repeat: no-repeat; }
      .watcher.wglitch .wface { visibility: hidden; }
      .watcher.wglitch .wstrip { display: block; }
      /* (desktop only - a phone never gets the glitch class or a filter) the set's hard comic shadow, and the colour
         split thrown off the strips for the few frames of a swap */
      html:not(.mob) .watcher .wset { filter: drop-shadow(5px 7px 0 rgba(0, 0, 0, .5)); }
      html:not(.mob) .watcher.wglitch .wset { filter: drop-shadow(6px 0 0 rgba(31, 200, 255, .9)) drop-shadow(-6px 0 0 rgba(255, 46, 147, .9)); }
    `;
    document.head.appendChild(s);
  }

  function show(n) { img.src = url(n); cur = n; }
  // old face / new face / old / new, cut into strips thrown a little less far each frame, then the new one, landed
  function swap(n) {
    want = n;
    if (!root || swapping) return;
    if (n === cur) return;
    if (LITE) { show(n); return; }
    swapping = true;
    const old = cur, frames = [[old, 1], [n, 1], [old, .55], [n, .35]];
    let i = 0;
    const step = () => {
      if (!root) return;
      if (i >= frames.length) {
        root.classList.remove("wglitch");
        show(want);
        swapping = false;
        if (set.animate) set.animate([{ transform: "scale(1.07, .93)" }, { transform: "scale(.97, 1.04)", offset: .45 }, { transform: "scale(1.015, .99)", offset: .75 }, { transform: "none" }],
          { duration: 340, easing: "cubic-bezier(.2, .8, .3, 1)" });
        return;
      }
      const [f, k] = frames[i++];
      for (const s of strips) { s.style.backgroundImage = `url("${url(f === old ? old : want)}")`; s.style.transform = `translateX(${(rand(-8, 8) * k).toFixed(1)}%)`; }
      root.classList.add("wglitch");
      frameT = setTimeout(step, 46);
    };
    step();
  }

  function glanceLater() {
    clearTimeout(glanceT);
    if (LITE || !root) return;
    glanceT = setTimeout(() => {
      if (!root) return;
      if (!held && !rank && want === FACE.idle && !document.hidden) {
        swap(FACE.glance);
        backT = setTimeout(() => { if (!held && !rank) swap(FACE.idle); }, rand(900, 1500));
      }
      glanceLater();
    }, rand(5200, 11000));
  }

  W.mount = hostEl => {
    if (root) W.destroy();
    if (!hostEl) return Promise.resolve(false);
    css();
    root = document.createElement("div");
    root.className = "watcher";
    set = document.createElement("div");
    set.className = "wset";
    img = new Image();
    img.className = "wface"; img.alt = ""; img.draggable = false; img.decoding = "async";
    set.appendChild(img);
    if (!LITE) {
      for (let i = 0; i < CUTS.length - 1; i++) {
        const a = CUTS[i], b = CUTS[i + 1], s = document.createElement("i");
        s.className = "wstrip";
        Object.assign(s.style, { top: (a * 100) + "%", height: ((b - a) * 100) + "%",
          backgroundSize: `100% ${(100 / (b - a)).toFixed(2)}%`, backgroundPosition: `0 ${(a / (1 - (b - a)) * 100).toFixed(2)}%` });
        set.appendChild(s); strips.push(s);
      }
      for (let n = 1; n <= 5; n++) { const p = new Image(); p.decoding = "async"; p.src = url(n); }   // the other faces, in before they are needed
    }
    root.appendChild(set);
    hostEl.appendChild(root);
    cur = want = 0; rank = 0; held = false; swapping = false;
    show(0);
    glanceLater();
    return new Promise(r => { if (img.complete) r(true); else { img.addEventListener("load", () => r(true), { once: true }); img.addEventListener("error", () => r(false), { once: true }); } });
  };

  W.react = kind => {
    if (!root || !(kind in FACE)) return false;
    const now = performance.now();
    if (kind === "idle") { W.idle(); return true; }
    if (kind === "anticipation") {
      clearTimeout(backT); held = true; rank = 0;
      swap(FACE.anticipation);
      return true;
    }
    const r = RANK[kind] || 0;
    if (!held && rank > r && now < until) return false;      // a bigger reaction is still playing
    clearTimeout(backT);
    held = false; rank = r; until = now + HOLD[kind];
    swap(FACE[kind]);
    backT = setTimeout(() => { rank = 0; swap(FACE.idle); }, HOLD[kind]);
    return true;
  };
  W.idle = () => { if (!root) return; clearTimeout(backT); held = false; rank = 0; swap(FACE.idle); };
  W.destroy = () => {
    clearTimeout(backT); clearTimeout(glanceT); clearTimeout(frameT);
    if (root) root.remove();
    root = set = img = null; strips = []; swapping = false;
  };
  W.state = () => ({ face: cur, want, rank, held, lite: LITE, mounted: !!root });
})();

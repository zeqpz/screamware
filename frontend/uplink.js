// SCREAMWARE: the UPLOAD BEAM - the show the Upload Tower (symbol GP, the column multiplier) plays when it fires.
// It takes the place of High Peaks' ice bong (icebong.js) and keeps its contract with index.html's pumpShow: the same
// box (the whole column), the same class changes at the same moments, the same public functions.
//
//   Uplink.tall(vh)      the beam's markup for a column (vh: its height over its width x 200, as IceBong.tall took it)
//   Uplink.svg()         the same thing, still (uplink_test.html)
//   Uplink.label(el, t)  writes a figure on it - unused in the game (BONG_TEXT in index.html is false: no grade names
//                        and no figure on the beam; the cells and the line under the board say the multiplier)
//   Uplink.css           its stylesheet, added to the page once by the first tall() call
//
// What pumpShow does to the element (class "uplink"), and what the beam does in answer:
//   (made)      a stream of data comes DOWN the column - its front falls with the accelerating curve pumpShow breaks
//               the column's symbols on (the front reaches the foot at 62% of .52 s x tempo): scrolling hex and
//               binary, pixel blocks, scanlines, a cyan edge and a magenta one (the colour split)
//   .rip        the upload surges: the glyphs run faster, the blocks flicker, the edges jitter, the whole beam shudders
//   .landed     the roll is in: one white flash, then the beam burns steady in the grade's colour (--c)
//   .fulltank   MAX: gold, and it never settles
//   .out        it collapses to a line and is gone; only then does the column take its multipliers (pumpShow)
//
// A phone (html.mob) gets the same beam without the costly parts: its fall is a scaleY, not a clip-path, and there
// is no glow layer, no filter and no blend mode. Reduced motion: a still beam.
(function () {
  "use strict";
  let styled = false;
  const HEX = "0123456789ABCDEF";
  const rnd = n => Math.floor(Math.random() * n);

  const css = `
    .uplink { position: absolute; z-index: 7; pointer-events: none; container-type: inline-size; --c: #B8FF1F; }
    .uplink .ul-beam { position: absolute; inset: 0; overflow: hidden; border-radius: 3px;
      animation: ulDown calc(.52s * var(--tempo, 1)) both; }
    /* the front falls as t squared (pumpShow: row y breaks at .62 T sqrt((y + .55) / rows)) */
    @keyframes ulDown { 0% { clip-path: inset(0 0 100% 0); animation-timing-function: cubic-bezier(.55, .085, .68, .53); } 62%, 100% { clip-path: inset(0 0 0 0); } }
    .uplink .ul-glow { position: absolute; inset: 0 -14%; opacity: .55;
      background: linear-gradient(90deg, transparent, color-mix(in srgb, var(--c) 34%, transparent) 30%, color-mix(in srgb, var(--c) 34%, transparent) 70%, transparent); }
    .uplink .ul-core { position: absolute; inset: 0 7%; overflow: hidden;
      background: linear-gradient(90deg, rgba(5, 8, 6, .35), rgba(5, 8, 6, .86) 16%, rgba(5, 8, 6, .86) 84%, rgba(5, 8, 6, .35)); }
    .uplink pre { position: absolute; left: 0; right: 0; top: 0; margin: 0; text-align: center; white-space: pre; user-select: none;
      font: 700 12.6cqw/1.1 "Courier New", Courier, ui-monospace, monospace; letter-spacing: .06em; color: var(--c); }
    .uplink pre.a { animation: ulScroll 1.5s linear infinite; }
    .uplink pre.b { font-size: 6cqw; color: #fff; opacity: .22; animation: ulScroll .9s linear infinite; }
    @keyframes ulScroll { from { transform: translateY(-50%); } to { transform: translateY(0); } }
    .uplink .ul-blk { position: absolute; left: var(--x); top: var(--y); width: var(--w); height: var(--h); background: var(--k, var(--c)); opacity: 0;
      animation: ulBlk .46s steps(1) infinite; animation-delay: var(--d, 0s); }
    @keyframes ulBlk { 0%, 100% { opacity: 0; } 20% { opacity: .95; } 55% { opacity: 0; } 70% { opacity: .7; } }
    .uplink .ul-scan { position: absolute; inset: 0; background: repeating-linear-gradient(0deg, rgba(0, 0, 0, .42) 0 1px, transparent 1px 3px); }
    .uplink .ul-edge { position: absolute; top: 0; bottom: 0; width: max(2px, 2.4cqw); animation: ulJit .24s steps(1) infinite; }
    .uplink .ul-edge.l { left: 5%; background: #1FC8FF; }
    .uplink .ul-edge.r { right: 5%; background: #FF2E93; animation-delay: -.11s; }
    @keyframes ulJit { 0%, 100% { transform: translateX(0); } 25% { transform: translateX(-70%); } 50% { transform: translateX(60%); } 75% { transform: translateX(-30%); } }
    /* the front: a hot line with a short tail, riding the same curve as the reveal */
    .uplink .ul-front { position: absolute; inset: 0; border-bottom: max(3px, 3cqw) solid #fff;
      background: linear-gradient(180deg, transparent 82%, color-mix(in srgb, var(--c) 70%, transparent)); transform: translateY(-100%);
      animation: ulFront calc(.52s * var(--tempo, 1)) both; }
    @keyframes ulFront { 0% { transform: translateY(-100%); opacity: 1; animation-timing-function: cubic-bezier(.55, .085, .68, .53); } 62% { transform: translateY(0); opacity: 1; } 100% { transform: translateY(0); opacity: 0; } }
    .uplink .ul-flash { position: absolute; inset: 0 4%; background: #fff; opacity: 0; }
    .uplink .grade { position: absolute; left: 50%; top: 50%; translate: -50% -50%; white-space: nowrap; z-index: 2; display: none;
      font: 700 26cqw/1 "Courier New", Courier, monospace; color: #0B0B0D; background: var(--c); padding: .1em .3em; border: 3px solid #0B0B0D; box-shadow: 4px 4px 0 #0B0B0D; }
    .uplink .grade:not(:empty) { display: block; }
    /* the upload surges */
    .uplink.rip .ul-beam { animation: ulShudder .12s steps(1) infinite; }
    @keyframes ulShudder { 0%, 100% { transform: translateX(0); } 33% { transform: translateX(-1.6%); } 66% { transform: translateX(1.4%); } }
    .uplink.rip pre.a { animation-duration: .5s; }
    .uplink.rip pre.b { animation-duration: .32s; opacity: .6; }
    .uplink.rip .ul-blk { animation-duration: .2s; }
    .uplink.rip .ul-edge { animation-duration: .09s; }
    .uplink.rip .ul-glow { animation: ulPulse .16s ease-in-out infinite alternate; }
    @keyframes ulPulse { from { opacity: .45; } to { opacity: 1; } }
    /* the roll is in */
    .uplink.landed .ul-beam { animation: none; }
    .uplink.landed .ul-flash { animation: ulFlash calc(.34s * var(--tempo, 1)) ease-out both; }
    @keyframes ulFlash { 0% { opacity: .95; } 100% { opacity: 0; } }
    .uplink.landed pre.a { animation-duration: 2.2s; }
    .uplink.landed .ul-blk { animation: none; opacity: 0; }
    .uplink.landed .ul-glow { animation: none; opacity: .9; }
    .uplink.landed .ul-edge { animation-duration: .5s; }
    .uplink.fulltank { --c: #FFE312; }
    .uplink.fulltank pre.a { animation-duration: .4s; color: #fff; }
    .uplink.fulltank .ul-glow { animation: ulPulse .1s ease-in-out infinite alternate; }
    .uplink.out { animation: ulOut calc(.3s * var(--tempo, 1)) cubic-bezier(.6, 0, .9, .4) both; }
    @keyframes ulOut { 0% { transform: none; opacity: 1; } 55% { transform: scaleX(.06); opacity: 1; } 100% { transform: scaleX(.02) scaleY(.02); opacity: 0; } }
    /* a phone: no clip-path animation, no glow, nothing blended */
    html.mob .uplink .ul-beam { transform-origin: 50% 0; animation-name: ulDownM; }
    @keyframes ulDownM { 0% { transform: scaleY(0); animation-timing-function: cubic-bezier(.55, .085, .68, .53); } 62%, 100% { transform: scaleY(1); } }
    html.mob .uplink.rip .ul-beam, html.mob .uplink.landed .ul-beam { animation: none; transform: none; }
    html.mob .uplink .ul-glow, html.mob .uplink pre.b { display: none; }
    @media (prefers-reduced-motion: reduce) {
      .uplink, .uplink * { animation: none !important; transition: none !important; }
      .uplink .ul-front, .uplink .ul-flash { display: none; }
    }
    .uplink.still, .uplink.still * { animation: none !important; }
    .uplink.still .ul-front { display: none; }
  `;

  function shared() {
    if (styled) return;
    styled = true;
    const s = document.createElement("style");
    s.id = "uplink-css";
    s.textContent = css;
    document.head.appendChild(s);
  }
  // the stream's text: the same lines twice over, so the scroll (-50% -> 0) never shows its seam
  function lines(n, make) {
    const half = Array.from({ length: n }, make).join("\n");
    return half + "\n" + half;
  }
  function tall(vh = 880) {
    shared();
    const rows = Math.max(16, Math.ceil(vh / 200 / .138) + 4);               // lines to fill the beam once (12.6cqw x 1.1 a line)
    const hex = lines(rows, () => [0, 1].map(() => HEX[rnd(16)] + HEX[rnd(16)]).join(" "));
    const bin = lines(Math.ceil(rows * 2.1), () => Array.from({ length: 12 }, () => rnd(2)).join(""));
    const KOL = ["var(--c)", "#ffffff", "#FF2E93", "#1FC8FF", "var(--c)", "#0B0B0D"];
    let blk = "";
    for (let i = 0; i < 11; i++) {
      blk += `<i class="ul-blk" style="--x:${rnd(78)}%;--y:${rnd(94)}%;--w:${8 + rnd(30)}%;--h:${(.6 + Math.random() * 2.6).toFixed(1)}%;--d:-${(Math.random() * .46).toFixed(2)}s;--k:${KOL[i % KOL.length]}"></i>`;
    }
    return `<div class="ul-beam"><i class="ul-glow"></i><div class="ul-core"><pre class="b" aria-hidden="true">${bin}</pre><pre class="a" aria-hidden="true">${hex}</pre>${blk}<i class="ul-scan"></i></div>` +
      `<i class="ul-edge l"></i><i class="ul-edge r"></i><i class="ul-flash"></i></div><i class="ul-front"></i><div class="grade"></div>`;
  }
  const svg = () => tall(880);
  function label(el, text) {
    const g = el && el.querySelector(".grade");
    if (g) g.textContent = text;
  }

  window.Uplink = { svg, tall, label, css };
})();

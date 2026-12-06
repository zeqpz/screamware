// SCREAMWARE: the phone frame's pieces (front_phone.py, phone_frame.py) against the whole frame, on the same page at
// the same moment: the board shot with the pieces, then with the full picture put back in their place. 2026-12-06.
//   node tools/screamware/qa/phone_frame_ab.js [base] [outdir] [land] [wk]   (wk: Playwright's WebKit, not Chromium)
// Writes <outdir>/ab_<shape>_pieces.png / _full.png; tools/screamware/qa/phone_frame_ab.py compares them.
const path = require("path");
const { chromium, webkit, devices } = require(path.join(__dirname, "..", "..", "..", "..", ".tools", "pw", "node_modules", "playwright"));
const [base = "http://localhost:8855", outdir = ".", land = "", eng = ""] = process.argv.slice(2);
(async () => {
  const b = await (eng === "wk" ? webkit : chromium).launch();
  const dev = devices[land ? "iPhone 12 landscape" : "iPhone 12"];
  const c = await b.newContext({ ...dev });
  const p = await c.newPage();
  const errs = [];
  p.on("pageerror", e => errs.push("pageerror " + e.message.slice(0, 200)));
  p.on("console", m => { if (m.type() === "error") errs.push("console " + m.text().slice(0, 160)); });
  await p.goto(`${base}/index.html?sessionID=ab${Date.now()}&rgs_url=${base}&lang=en&device=mobile`);
  await p.waitForTimeout(11000);
  const vp = p.viewportSize();
  await p.touchscreen.tap(vp.width / 2, vp.height * .6); await p.waitForTimeout(3500);
  await p.touchscreen.tap(vp.width / 2, vp.height * .6); await p.waitForTimeout(4000);
  const info = await p.evaluate(() => {
    const pf = document.getElementById("paintframe");
    // the layers over the board's canvas, WebKit's way: each at its own LAYOUT box x DPR^2 x 4 (MB)
    const mb = el => +(el.offsetWidth * el.offsetHeight * devicePixelRatio * devicePixelRatio * 4 / 1e6).toFixed(2);
    const pcs = [...document.querySelectorAll("#board > .fpiece")], logo = document.getElementById("framelogo");
    return { mob: document.documentElement.classList.contains("mob"), wkfit: document.documentElement.classList.contains("wkfit"), tag: pf && pf.tagName,
      pieces: pcs.map(i => [i.className.split(" ")[1], i.complete && i.naturalWidth > 0, mb(i)]),
      piecesMB: +pcs.reduce((s, i) => s + mb(i), 0).toFixed(1), logoMB: mb(logo), wholeFrameWouldBeMB: pf ? mb(pf) : 0,
      full: [...document.querySelectorAll("#board picture, #board img#paintframe")].length };
  });
  console.log(JSON.stringify(info));
  const shape = (land ? "land" : "port") + (eng === "wk" ? "_wk" : "");
  const clip = await p.evaluate(() => { const r = document.getElementById("board").getBoundingClientRect(); return { x: Math.max(0, r.x - 4), y: Math.max(0, r.y - 4), width: r.width + 8, height: r.height + 8 }; });
  await p.addStyleTag({ content: "*, *::before, *::after { animation-play-state: paused !important; transition: none !important; }" });
  await p.waitForTimeout(600);
  await p.screenshot({ path: path.join(outdir, `ab_${shape}_pieces.png`), clip });
  await p.evaluate(() => new Promise(res => {
    const wide = matchMedia("(orientation: landscape) and (min-aspect-ratio: 4/3)").matches;
    for (const e of document.querySelectorAll("#board > .fpiece")) e.style.visibility = "hidden";
    const i = document.createElement("img");
    i.style.cssText = "position:absolute;left:0;top:0;width:100%;height:100%;z-index:3;pointer-events:none";
    i.onload = () => setTimeout(res, 400); i.onerror = () => res();
    i.src = "assets/" + (wide ? "frame_wide" : "frame_sq") + ".webp";
    document.getElementById("paintframe").before(i);
  }));
  await p.screenshot({ path: path.join(outdir, `ab_${shape}_full.png`), clip });
  console.log("errors", JSON.stringify(errs));
  await b.close();
})().catch(e => { console.log("FAIL", e.message); process.exit(1); });

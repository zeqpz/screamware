// SCREAMWARE: the desktop board after the phone frame (2026-12-06) - the whole frame picture as before, no pieces, no
// iPhone rules, no errors; a shot of the board.   node tools/screamware/qa/desk_frame_check.js [base] [outpng] [w] [h]
const path = require("path");
const { chromium } = require(path.join(__dirname, "..", "..", "..", "..", ".tools", "pw", "node_modules", "playwright"));
const [base = "http://localhost:8855", out = "desk_board.png", w = "1920", h = "1080"] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: +w, height: +h } })).newPage();
  const errs = [];
  p.on("pageerror", e => errs.push("pageerror " + e.message.slice(0, 200)));
  p.on("console", m => { if (m.type() === "error") errs.push("console " + m.text().slice(0, 160)); });
  await p.goto(`${base}/index.html?sessionID=dk${Date.now()}&rgs_url=${base}&lang=en`);
  await p.waitForTimeout(10000);
  await p.mouse.click(+w / 2, +h * .6); await p.waitForTimeout(3500);
  await p.mouse.click(+w / 2, +h * .6); await p.waitForTimeout(4000);
  const r = await p.evaluate(() => {
    const pf = document.getElementById("paintframe"), lg = document.getElementById("framelogo"), cs = getComputedStyle(lg);
    return { mob: document.documentElement.className, wkfit: document.documentElement.classList.contains("wkfit"), frame: pf && pf.tagName, src: pf && pf.currentSrc.split("/").pop(),
      inPicture: !!(pf && pf.closest("picture")), pieces: document.querySelectorAll(".fpiece").length, frameBox: pf && [pf.offsetWidth, pf.offsetHeight],
      logo: [lg.offsetWidth, lg.offsetHeight, cs.transform, cs.filter.slice(0, 40)] };
  });
  console.log(JSON.stringify(r));
  const clip = await p.evaluate(() => { const r = document.getElementById("board").getBoundingClientRect(); return { x: Math.max(0, r.x - 4), y: Math.max(0, r.y - 4), width: r.width + 8, height: r.height + 8 }; });
  await p.screenshot({ path: out, clip });
  console.log("errors", JSON.stringify(errs));
  await b.close();
})().catch(e => { console.log("FAIL", e.message); process.exit(1); });

"""The edits reskin_front.py makes to High Peaks' index.html and rules.js (exact strings; (old, new[, count])).
New text is never recoloured (reskin_front.py protects it), so the colours written here are the palette's own."""

# ============================================================================ index.html: single replacements
INDEX = [
    # ---------------------------------------------------------------- head, markup
    ('<title>High Peaks</title>\n<link rel="icon" href="data:,">\n',
     '<title>SCREAMWARE</title>\n<link rel="icon" href="data:,">\n'
     '<script>\n'
     '// The phone tier (the sister games\' test, zeqpz/poweroutage): every phone and tablet - WebKit on iOS, touch Android,\n'
     '// small touch screens - and the lobby\'s own word for it (device=mobile). High Peaks had no such switch; SCREAMWARE\'s\n'
     '// new visuals all read it: no scene canvas (scenelife.js), only the cheap glitches\n'
     '// (glitchfx.js), the upload beam without its glow (uplink.js). ?mobile=1 / ?mobile=0 force it either way (QA).\n'
     'window.MOBILE = (() => {\n'
     '  const p = new URLSearchParams(location.search), q = p.get("mobile");\n'
     '  if (q === "1" || q === "0") return q === "1";\n'
     '  if (p.get("device") === "mobile") return true;\n'
     '  const ua = navigator.userAgent || "", touch = (navigator.maxTouchPoints || 0) > 1;\n'
     '  const ios = /iP(hone|od|ad)|CriOS|FxiOS|EdgiOS/.test(ua) || (/Macintosh/.test(ua) && touch) || (navigator.platform === "MacIntel" && touch);\n'
     '  const small = Math.min(screen.width || 9999, screen.height || 9999) <= 820;\n'
     '  return ios || (touch && (/Android|Mobi|Tablet|Silk|Kindle/i.test(ua) || small));\n'
     '})();\n'
     'document.documentElement.classList.toggle("mob", window.MOBILE);\n'
     '</script>\n'),
    ('<div id="bgwall" role="img" aria-label="High Peaks ski lodge in the snowy mountains"></div>',
     '<div id="bgwall" role="img" aria-label="A hacked city at night, every window and billboard showing screaming faces and pixel skulls"></div>'),
    ('      <div class="jp grand" data-lvl="grand"><img src="assets/jackpot/grand.webp" alt="Grand" draggable="false"><b class="jpv"></b></div>\n'
     '      <div class="jp major" data-lvl="major"><img src="assets/jackpot/major.webp" alt="Major" draggable="false"><b class="jpv"></b></div>\n'
     '      <div class="jp minor" data-lvl="minor"><img src="assets/jackpot/minor.webp" alt="Minor" draggable="false"><b class="jpv"></b></div>\n'
     '      <div class="jp mini" data-lvl="mini"><img src="assets/jackpot/mini.webp" alt="Mini" draggable="false"><b class="jpv"></b></div>\n',
     '      <div class="jp grand" data-lvl="grand" role="img" aria-label="Grand"><b class="jpv"></b></div>\n'
     '      <div class="jp major" data-lvl="major" role="img" aria-label="Major"><b class="jpv"></b></div>\n'
     '      <div class="jp minor" data-lvl="minor" role="img" aria-label="Minor"><b class="jpv"></b></div>\n'
     '      <div class="jp mini" data-lvl="mini" role="img" aria-label="Mini"><b class="jpv"></b></div>\n'),
    ('<img id="framelogo" src="assets/logo.webp" alt="High Peaks" draggable="false">',
     '<img id="framelogo" src="assets/logo.webp" alt="SCREAMWARE" draggable="false">'),
    # (2026-11-30: no character stands by the board - the Watcher TV that took the yeti's place was taken out)
    ('  <div class="yetibox" id="yetiBox" aria-hidden="true" hidden></div>\n', ''),
    ('<span class="fslbl">Stash total</span><div class="fswin fuelnum" id="fuelNum" aria-label="Stash total"></div>',
     '<span class="fslbl">Data total</span><div class="fswin fuelnum" id="fuelNum" aria-label="Data total"></div>'),
    ('<script src="scenefx.js"></script>\n<script src="skyfx.js"></script>\n<script src="layers.js"></script>\n<script src="icebong.js"></script>\n'
     '<script src="boardgl.js"></script>\n<script src="hudfit.js"></script>\n<script src="charrig.js"></script>\n<script src="yeti.js"></script>\n',
     '<script src="scenelife.js"></script>\n<script src="uplink.js"></script>\n<script src="glitchfx.js"></script>\n'
     '<script src="boardgl.js"></script>\n<script src="hudfit.js"></script>\n'),

    # ---------------------------------------------------------------- names
    ('''  H1:  { label: "SKIS",    sub: "",   cls: "high", img: "assets/flat/H1.webp" },
  H2:  { label: "STASH",   sub: "JAR",      cls: "high", img: "assets/flat/H2.webp" },
  H3:  { label: "SNOW",    sub: "BOARD",   cls: "high", img: "assets/flat/H3.webp" },
  H4:  { label: "GOGGLES", sub: "",      cls: "high", img: "assets/flat/H4.webp" },
  L1:  { label: "HOT",     sub: "COCOA",    cls: "low",  img: "assets/flat/L1.webp" },
  L2:  { label: "JOINT",   sub: "",         cls: "low",  img: "assets/flat/L2.webp" },
  L3:  { label: "BROWNIE", sub: "",      cls: "low",  img: "assets/flat/L3.webp" },
  L4:  { label: "BEANIE",  sub: "",         cls: "low",  img: "assets/flat/L4.webp" },
  L5:  { label: "PIZZA",   sub: "",         cls: "low",  img: "assets/flat/L5.webp" },
  ZP:  { label: "LIGHTER",   sub: "",         cls: "feat", img: "assets/flat/ZP.webp" },
  ST:  { label: "LIFT",    sub: "PASS",   cls: "feat", img: "assets/flat/ST.webp" },
  GT:  { label: "GOLD",    sub: "PASS",   cls: "feat", img: "assets/flat/GT.webp" },
  GP:  { label: "ICE",     sub: "BONG",       cls: "feat", img: "assets/flat/GP.webp" },
  FDG: { label: "GREEN",   sub: "BUD",     cls: "drop", img: "assets/flat/FDG.webp" },
  FDA: { label: "GOLD",    sub: "BUD",     cls: "drop", img: "assets/flat/FDA.webp" },
  FDR: { label: "RED",     sub: "BUD",     cls: "drop", img: "assets/flat/FDR.webp" },
  BS:  { label: "PEAK",    sub: "TOKEN",    cls: "scat",  img: "assets/flat/BS.webp" },
  DS:  { label: "DIAMOND", sub: "TOKEN",   cls: "escat", img: "assets/flat/DS.webp" },
''',
     '''  H1:  { label: "SCREAMER", sub: "",        cls: "high", img: "assets/flat/H1.webp" },
  H2:  { label: "BRAIN",    sub: "JAR",     cls: "high", img: "assets/flat/H2.webp" },
  H3:  { label: "REAPER",   sub: "",        cls: "high", img: "assets/flat/H3.webp" },
  H4:  { label: "CHATTER",  sub: "TEETH",   cls: "high", img: "assets/flat/H4.webp" },
  L1:  { label: "FLOPPY",   sub: "DISK",    cls: "low",  img: "assets/flat/L1.webp" },
  L2:  { label: "PIXEL",    sub: "GHOST",   cls: "low",  img: "assets/flat/L2.webp" },
  L3:  { label: "PIXEL",    sub: "SKULL",   cls: "low",  img: "assets/flat/L3.webp" },
  L4:  { label: "CCTV",     sub: "CAMERA",  cls: "low",  img: "assets/flat/L4.webp" },
  L5:  { label: "HOURGLASS", sub: "",       cls: "low",  img: "assets/flat/L5.webp" },
  ZP:  { label: "GLITCH",   sub: "BOMB",    cls: "feat", img: "assets/flat/ZP.webp" },
  ST:  { label: "DEL",      sub: "KEY",     cls: "feat", img: "assets/flat/ST.webp" },
  GT:  { label: "ALL",      sub: "KEY",     cls: "feat", img: "assets/flat/GT.webp" },
  GP:  { label: "UPLOAD",   sub: "TOWER",   cls: "feat", img: "assets/flat/GP.webp" },
  FDG: { label: "GREEN",    sub: "CHIP",    cls: "drop", img: "assets/flat/FDG.webp" },
  FDA: { label: "AMBER",    sub: "CHIP",    cls: "drop", img: "assets/flat/FDA.webp" },
  FDR: { label: "RED",      sub: "CHIP",    cls: "drop", img: "assets/flat/FDR.webp" },
  BS:  { label: "SCREAM",   sub: "SCREEN",  cls: "scat",  img: "assets/flat/BS.webp" },
  DS:  { label: "DEATH",    sub: "SCREEN",  cls: "escat", img: "assets/flat/DS.webp" },
'''),
    ('  base: "Base game", chance: "HIGHER CHANCE spin", fillup: "Buy STASH", premium: "Buy FRESH POWDER", nitro: "AVALANCHE SPIN", midnight: "Buy BLACK DIAMOND",',
     '  base: "Base game", chance: "OVERCLOCK spin", fillup: "Buy DATA DUMP", premium: "Buy OUTBREAK", nitro: "MELTDOWN spin", midnight: "Buy ZERO DAY",'),

    # ---------------------------------------------------------------- the tiles: ink, not night-blue glass
    ('const TILE_TINT = { H1: "236,176,48", H2: "236,176,48", H3: "232,44,58", H4: "70,110,255",\n'
     '                    FDG: "80,220,90", FDA: "255,170,40", FDR: "255,50,60", ST: "255,170,40", GT: "245,197,24", GP: "255,170,40", ZP: "255,110,30" };',
     '// (SCREAMWARE: each high symbol\'s tile takes its sticker\'s spot colour - acid green, hot magenta, violet, cyan)\n'
     'const TILE_TINT = { H1: "184,255,31", H2: "255,46,147", H3: "138,60,255", H4: "31,200,255",\n'
     '                    FDG: "184,255,31", FDA: "255,179,31", FDR: "255,59,47", ST: "255,59,47", GT: "255,227,18", GP: "31,200,255", ZP: "255,227,18" };'),
    ('  const rad = Math.min(w, h) * .14, rr = (x, y, ww, hh, r) => { g.beginPath(); g.roundRect(x, y, ww, hh, r); };',
     '  const rad = Math.min(w, h) * .07, rr = (x, y, ww, hh, r) => { g.beginPath(); g.roundRect(x, y, ww, hh, r); };   // (SCREAMWARE: a cut square of paper, barely rounded)'),
    ('    if (fuel) { lg.addColorStop(0, "rgba(46,30,20,.94)"); lg.addColorStop(1, "rgba(14,9,7,.96)"); }\n'
     '    else { lg.addColorStop(0, "rgba(44,50,80,.92)"); lg.addColorStop(1, "rgba(15,17,33,.94)"); }',
     '    if (fuel) { lg.addColorStop(0, "rgba(30,30,34,.94)"); lg.addColorStop(1, "rgba(11,11,13,.96)"); }\n'
     '    else { lg.addColorStop(0, "rgba(38,38,43,.92)"); lg.addColorStop(1, "rgba(14,14,17,.95)"); }'),
    ('    g.lineWidth = 1.5; g.strokeStyle = fuel ? "rgba(255,214,150,.16)" : "rgba(255,255,255,.15)"; g.stroke();',
     '    g.lineWidth = 1.5; g.strokeStyle = "rgba(244,241,232,.17)"; g.stroke();'),

    # ---------------------------------------------------------------- multiplier heat: yellow -> red -> hot magenta at the top
    ('const HEAT_PURPLE = 222;   // the hue of everything over 500x (kept under its old name)',
     'const HEAT_PURPLE = 300;   // the hue of everything over 500x (kept under its old name): past red, into magenta'),
    ('  const c = kind === "multi" ? heatColour(v) : kind === "fs" ? "#FFB547" : "#FF7A1A";',
     '  const c = kind === "multi" ? heatColour(v) : kind === "fs" ? "#FFE312" : "#B8FF1F";'),

    # ---------------------------------------------------------------- each sticker breaks in its own spot colour, and lands with its own material
    ('''  H1: "#FFA640", H2: "#FFE58A", H3: "#FF7A1A", H4: "#D9530A", L1: "#7EC8F2", L2: "#4F8CFF", L3: "#FFB547",
  L4: "#FFD23C", L5: "#FF9AA4", ZP: "#FFB547", ST: "#E9DFC9", GT: "#F5C518", GP: "#FF2A3D",
  FDG: "#6CFC54", FDA: "#FFB547", FDR: "#FF2A3D", BS: "#FF2A3D", DS: "#5B8CFF",''',
     '''  H1: "#B8FF1F", H2: "#FF2E93", H3: "#8A3CFF", H4: "#1FC8FF", L1: "#2F6BFF", L2: "#F4F1E8", L3: "#FFE312",
  L4: "#FF3B2F", L5: "#FF8A1F", ZP: "#FFE312", ST: "#FF3B2F", GT: "#FFE312", GP: "#1FC8FF",
  FDG: "#B8FF1F", FDA: "#FFB31F", FDR: "#FF3B2F", BS: "#B8FF1F", DS: "#FF2E93",'''),
    ('''// (2026-11-26: High Peaks's own - skis and a board knock like wood, the jar, the goggles, the mug and the bong
// clink, the beanie, the joint and the slice pat, the brownie thumps into snow; LAND_PITCH sets each one apart)
const LAND_FOLEY = {
  H1: "landWood", H2: "landGlass", H3: "landWood", H4: "landGlass", L1: "landGlass", L2: "landCloth", L3: "landSnow",
  L4: "landCloth", L5: "landCloth", ZP: "landMetal", ST: "landCard", GT: "landCard", GP: "landGlass",
};
const LAND_PITCH = { H1: .95, H3: .78, H2: .82, H4: 1, L1: .7, GP: .9, L2: 1, L4: .82, L5: .92 };''',
     '''// (SCREAMWARE, the sound pass's materials under the old names: cloth = a sticker's pat, glass = the jar's clink,
// wood = a keycap's thock, card = the DEL / ALL keycap, snow = a paper thud, metal = a hollow clunk, coin = a Data
// Chip's blip; LAND_PITCH sets the symbols that share a material apart)
const LAND_FOLEY = {
  H1: "landCloth", H2: "landGlass", H3: "landCloth", H4: "landWood", L1: "landCard", L2: "landSnow", L3: "landWood",
  L4: "landMetal", L5: "landGlass", ZP: "landMetal", ST: "landCard", GT: "landCard", GP: "landMetal",
  FD: "landCoin", FDG: "landCoin", FDA: "landCoin", FDR: "landCoin", BS: "landWood", DS: "landWood",
};
const LAND_PITCH = { H1: 1, H3: .84, H2: .86, L5: 1.08, H4: 1, L3: .9, BS: .8, DS: .7, L1: 1.1, ST: 1, GT: .88,
                     L4: 1.05, ZP: .9, GP: .8, L2: 1, FDG: 1, FDA: .92, FDR: .84 };'''),
    ('''  .cell.burning .ico { filter: drop-shadow(0 0 10px rgba(170, 225, 255, .9)); }   /* ice, not ember: the exit is a freeze and shatter */''',
     '''  .cell.burning .ico { filter: none; }   /* (SCREAMWARE: no frost glow - the exit clip is its own glitch tear and pixel burst) */'''),

    # ---------------------------------------------------------------- surge: the scene's screens tear (was the canopy neon)
    ('  if (size > 1 && window.SceneFX) SceneFX.surge();', '  if (size > 1 && window.SceneLife) SceneLife.surge();'),
    ('    if (window.SceneFX) SceneFX.surge();\n    await banner("MAX WIN",',
     '    if (window.SceneLife) SceneLife.surge(700);\n    if (window.GlitchFX) { GlitchFX.burst(null, 420, 2.4); GlitchFX.popups(10); }\n    await banner("MAX WIN",'),
    ('    charReact("bonus");   // the yeti\'s wild one\n    if (window.SceneFX) SceneFX.surge();\n    sfx("bonusTrigger");\n    tick(`<b>${ev.symbol === "DS" ? "BLACK DIAMOND" : "FRESH POWDER"}</b> — ${ev.totalFs} free spins`);',
     '    charReact("bonus");\n    if (window.SceneLife) SceneLife.surge(600);\n    if (window.GlitchFX) { GlitchFX.burst(null, 380, 2); GlitchFX.popups(4); }\n    sfx("bonusTrigger");\n    tick(`<b>${ev.symbol === "DS" ? "ZERO DAY" : "OUTBREAK"}</b> — ${ev.totalFs} free spins`);'),
    ('      Cam.trigger(cells);\n      if (window.SceneFX) SceneFX.surge();\n      sfx("bonusTrigger");\n      boardFlash("fs");\n      await hold(1400);',
     '      Cam.trigger(cells);\n      charReact("bonus");\n      if (window.SceneLife) SceneLife.surge(600);\n      if (window.GlitchFX) { GlitchFX.burst(null, 380, 2); GlitchFX.popups(4); }\n      sfx("bonusTrigger");\n      boardFlash("fs");\n      await hold(1400);'),
    ('      if (kind === "fillup") fillBegin();\n      if (kind === "premium") Scene.to("zombie");',
     '      if (kind === "fillup") { fillBegin(); Scene.to("fillup"); }   // DATA DUMP has a scene of its own now: the wall in warning yellow\n      if (kind === "premium") Scene.to("zombie");'),
    ('    boardFlash("fs");\n    if (window.SceneFX) SceneFX.surge();\n    sfx("bonusTrigger");\n    tick(`<b>+${ev.added} FREE SPINS</b>',
     '    boardFlash("fs");\n    if (window.SceneLife) SceneLife.surge();\n    if (window.GlitchFX) GlitchFX.burst(null, 260, 1.4);\n    sfx("bonusTrigger");\n    tick(`<b>+${ev.added} FREE SPINS</b>'),
    ('  if (REDUCED_MOTION) return;\n  if (window.SceneFX) SceneFX.surge();\n  Cam.headline(lvl);',
     '  if (REDUCED_MOTION) return;\n  if (window.SceneLife) SceneLife.surge(380 + lvl * 120);\n'
     '  // the scareware gag: the screen tears and error windows pop up round the edge, more of them at every tier\n'
     '  if (window.GlitchFX) { GlitchFX.burst(null, 240 + lvl * 70, 1.3 + lvl * .45); GlitchFX.popups(3 + lvl * 3); }\n  Cam.headline(lvl);'),

    # ---------------------------------------------------------------- the Upload Tower and its beam (was the ice bong)
    ('''  regular: { name: "DUSTING", c: "#4F9BFF", lo: -90, sfx: "pumpRegular" },
  plus: { name: "POWDER", c: "#FFB547", lo: -45, sfx: "pumpPlus" },
  premium: { name: "BLIZZARD", c: "#FF7A1A", lo: 0, sfx: "pumpPremium" },
  fulltank: { name: "WHITEOUT", c: "#FFA640", lo: 45, sfx: "pumpFullTank" },''',
     '''  regular: { name: "LOW", c: "#1FC8FF", lo: -90, sfx: "pumpRegular" },
  plus: { name: "MID", c: "#B8FF1F", lo: -45, sfx: "pumpPlus" },
  premium: { name: "HIGH", c: "#FF2E93", lo: 0, sfx: "pumpPremium" },
  fulltank: { name: "MAX", c: "#FFE312", lo: 45, sfx: "pumpFullTank" },'''),
    ('const BONG_TEXT = false;   // text drawn on the ice bong when it fires (owner: none)',
     'const BONG_TEXT = false;   // text drawn on the upload beam when it fires (owner, of the ice bong it replaces: none - no grade names, no figure)'),
    ('  glow.style.setProperty("--c", "#FFB547");\n  const pb = cellBox(r, ev.row - 1);',
     '  glow.style.setProperty("--c", "#B8FF1F");\n  const pb = cellBox(r, ev.row - 1);\n'
     '  // SCREAMWARE: the Upload Tower\'s show is an UPLOAD BEAM (uplink.js) in the ice bong\'s place and on its clock: a\n'
     '  // stream of data comes down the whole column, the symbols break as its front passes their rows (the same curve),\n'
     '  // it surges (.rip), the roll lands (.landed: a flash, then the grade\'s colour), it collapses (.out), and only then\n'
     '  // does the column take its multipliers. The notes below are the bong\'s; every wait in here is unchanged.'),
    ('  const dial = fxEl("icebong tallbong pumpbong", { x: col.x + col.w / 2 - bw / 2, y: col.y - pb.h * .16, w: bw, h: bh },\n'
     '    window.IceBong ? IceBong.tall(200 * bh / bw) : "");',
     '  const dial = fxEl("uplink", { x: col.x + col.w / 2 - bw / 2, y: col.y - pb.h * .16, w: bw, h: bh },\n'
     '    window.Uplink ? Uplink.tall(200 * bh / bw) : "");\n'
     '  if (window.GlitchFX) GlitchFX.blocks(dial, 5, 150);'),
    ('      flashCells([[r, y]], "#CFF1FF");', '      flashCells([[r, y]], "#F4F1E8");'),
    ('  if (BONG_TEXT && window.IceBong) IceBong.label(dial, full ? "MAX" : "x" + ev.mult);',
     '  if (BONG_TEXT && window.Uplink) Uplink.label(dial, full ? "MAX" : "x" + ev.mult);\n'
     '  if (window.GlitchFX) { GlitchFX.blocks(dial, full ? 12 : 7, 170); if (full) GlitchFX.burst(null, 320, 1.8); }'),
    ('    Cam.quake(1);\n    if (window.SceneFX) SceneFX.surge();\n    sparkBurst($("fxLayer"), { x: (pb.x + pb.w / 2) / $("board").offsetWidth, y: .5, n: 34, reach: 1.6, colors: ["#FFF6CF", "#FFA640", "#FF7A1A", "#ffffff"] });',
     '    Cam.quake(1);\n    if (window.SceneLife) SceneLife.surge();\n    sparkBurst($("fxLayer"), { x: (pb.x + pb.w / 2) / $("board").offsetWidth, y: .5, n: 34, reach: 1.6, colors: ["#FFE312", "#B8FF1F", "#FF2E93", "#ffffff"] });'),
    ('  } else tick(`<b>ICE BONG x${ev.mult}</b> on reel ${r + 1}`);', '  } else tick(`<b>UPLOAD x${ev.mult}</b> on reel ${r + 1}`);'),
    ('      if (group.length > 1) tick(`<b>${group.length} ICE BONGS</b>`);', '      if (group.length > 1) tick(`<b>${group.length} UPLOAD TOWERS</b>`);'),
    ('    tick(`<b>ICE BONG x${ev.mult}</b> — reel ${r + 1}`);', '    tick(`<b>UPLOAD x${ev.mult}</b> — reel ${r + 1}`);'),

    # ---------------------------------------------------------------- DEL key / gold ALL key (were the lift passes), Glitch Bomb (the lighter)
    ('  g.fillText(gold ? "GOLD" : "LIFT", 170, 110); g.font = "bold 26px Fredoka, sans-serif"; g.fillText("PASS", 170, 150);',
     '  g.fillText(gold ? "ALL" : "DEL", 170, 110); g.font = "bold 26px Fredoka, sans-serif"; g.fillText("KEY", 170, 150);'),
    ('      tick(`<b>LIGHTER</b> — 3x3 lit`);', '      if (window.GlitchFX) GlitchFX.burst($("board"), 150, .9);\n      tick(`<b>GLITCH BOMB</b> — 3x3 blown`);'),
    ('      tick(`<b>${gold ? "GOLD LIFT PASS" : "LIFT PASS"}</b> — ${name}`);', '      tick(`<b>${gold ? "GOLD ALL KEY" : "DEL KEY"}</b> — ${name}`);'),
    ('      tick(`<b>${ev.kind === "gold" ? "GOLD LIFT PASS" : "LIFT PASS"}</b> — nothing to collect`);', '      tick(`<b>${ev.kind === "gold" ? "GOLD ALL KEY" : "DEL KEY"}</b> — nothing to collect`);'),
    ('    tick(`<b>${ev.kind === "gold" ? "GOLD LIFT PASS" : "LIFT PASS"}</b> collects`);', '    tick(`<b>${ev.kind === "gold" ? "GOLD ALL KEY" : "DEL KEY"}</b> collects`);'),
    ('      tick(`<b>GOLD LIFT PASS</b> — x${ev.mult} EVERYTHING`);', '      tick(`<b>GOLD ALL KEY</b> — x${ev.mult} EVERYTHING`);'),
    ('    tick(`<b>LIGHTER</b> — ${(ev.burned || []).length} drop${(ev.burned || []).length === 1 ? "" : "s"} burned`);',
     '    tick(`<b>GLITCH BOMB</b> — ${(ev.burned || []).length} chip${(ev.burned || []).length === 1 ? "" : "s"} wiped`);'),

    # ---------------------------------------------------------------- DATA DUMP (was STASH)
    ('  if (lbl) lbl.textContent = T("Stash total");', '  if (lbl) lbl.textContent = T("Data total");'),
    ('  const why = ev.reason === "full" ? T("Stash full") : ev.reason === "wincap" ? T("Max win") : T("Out of spins");',
     '  const why = ev.reason === "full" ? T("Board full") : ev.reason === "wincap" ? T("Max win") : T("Out of spins");'),
    ('alt="STASH" draggable="false">` +\n    `<div class="fswhy">${why}</div><div class="fsmult">x${fmtMult(ev.boardTotal)}</div><div class="fswin fsmoney" aria-label="${T("Stash total")}"></div>`);',
     'alt="DATA DUMP" draggable="false">` +\n    `<div class="fswhy">${why}</div><div class="fsmult">x${fmtMult(ev.boardTotal)}</div><div class="fswin fsmoney" aria-label="${T("Data total")}"></div>`);'),
    ('      tick(`<b>STASH</b> — ${ev.fuel} spin${ev.fuel === 1 ? "" : "s"} left`);', '      tick(`<b>DATA DUMP</b> — ${ev.fuel} spin${ev.fuel === 1 ? "" : "s"} left`);'),
    ('      tick(`<b>LAST CHANCE</b> — land anything to top up the stash`);', '      tick(`<b>LAST CHANCE</b> — land anything to get the signal back`);'),
    ('    tick(`<b>STASH</b> — ${ev.reason === "full" ? "board full" : ev.reason === "wincap" ? "max win" : "out of spins"}`);',
     '    tick(`<b>DATA DUMP</b> — ${ev.reason === "full" ? "board full" : ev.reason === "wincap" ? "max win" : "out of spins"}`);'),
    ('      tick(`<b>AVALANCHE</b> — every cell preloaded`);', '      tick(`<b>MELTDOWN</b> — every cell preloaded`);'),

    # ---------------------------------------------------------------- glitches on the round's beats
    ('async function renderReveal(ev) {\n  clearFx();\n  bounceFx();',
     'async function renderReveal(ev) {\n  clearFx();\n  if (window.GlitchFX && !state.skip) GlitchFX.burst($("board"), 120, .5);   // spin start: a tiny tear (lines and blocks only)\n  bounceFx();'),
    ('    const order = [];\n    for (let r = 0; r < REELS; r++) for (const y of [...goneByReel[r]].sort((a, b) => a - b)) order.push([r, y]);\n    if (!order.length) return;',
     '    const order = [];\n    for (let r = 0; r < REELS; r++) for (const y of [...goneByReel[r]].sort((a, b) => a - b)) order.push([r, y]);\n    if (!order.length) return;\n'
     '    if (window.GlitchFX && !state.skip) GlitchFX.blocks($("board"), 5, 130);   // every tumble: a few datamosh blocks'),
    ('    charReact("win");\n    tagPop();\n    boardFlash("win", ev.wins.length);',
     '    charReact("win");\n    tagPop();\n    if (window.GlitchFX && !state.skip) GlitchFX.burst($("board"), 150, .8);   // a cluster: a small tear\n    boardFlash("win", ev.wins.length);'),
    ('    sfx("jpDrop");\n    tick(`<b>?</b> — ${T("a jackpot chance")}!`);',
     '    sfx("jpDrop");\n    if (window.GlitchFX) GlitchFX.blocks(state.jpQ, 6, 180);\n    tick(`<b>?</b> — ${T("a jackpot chance")}!`);'),
    ('    won.classList.add("won");\n    sfx("jpLand");',
     '    won.classList.add("won");\n'
     '    if (window.GlitchFX) { const big = { mini: 0, minor: 1, major: 2, grand: 3 }[ev.level] || 0;\n'
     '      GlitchFX.burst(bar, 300, 1.4); GlitchFX.burst(null, 260 + big * 60, 1.2 + big * .4); GlitchFX.popups(2 + big * 3); }\n'
     '    if (window.SceneLife) SceneLife.surge(500);\n'
     '    sfx("jpLand");'),

    # ---------------------------------------------------------------- a jackpot window's prize says how long it is, so a long figure shrinks to the window
    ('    if (el) el.textContent = fmt(cents(JP_MULT[l] * 100));',
     '    if (el) { el.textContent = fmt(cents(JP_MULT[l] * 100)); el.style.setProperty("--n", el.textContent.length); }'),

    # ---------------------------------------------------------------- win figures over the board: paper white -> acid green (was frost -> glacier blue)
    ('    chip.style.color = `hsl(${(198 + 6 * k).toFixed(0)} 100% ${(93 - 21 * k).toFixed(0)}%)`;   // frost white -> glacier blue (ice, 2026-11-23)',
     '    chip.style.color = `hsl(${(72 + 7 * k).toFixed(0)} 100% ${(92 - 36 * k).toFixed(0)}%)`;   // xerox white -> acid green'),

    # ---------------------------------------------------------------- the buy menu
    ('''  { mode: "chance", wide: true, art: "chance", logo: "logo_chance", title: "HIGHER CHANCE", desc: "Every spin with about 1.7x the chance of triggering a bonus. Stays on until you turn it off", btn: "Activate", acc: "#FFB547" },
  { mode: "nitro", wide: true, art: "nitro", logo: "logo_nitro", title: "AVALANCHE SPIN", desc: "Every cell preloaded from x16 to x2048 on each spin. Stays on until you turn it off", btn: "Activate", acc: "#5B8CFF" },
  { mode: "fillup", art: "fillup", logo: "logo_fillup", title: "STASH", desc: "Collect sticky Buds - 3 spins, back to 3 whenever something lands", btn: "Play", acc: "#FF7A1A" },
  { mode: "premium", art: "premium", logo: "logo_premium_zombie", title: "FRESH POWDER", desc: "Deep snow: 10 free spins with sticky multipliers", btn: "Play", acc: "#4F9BFF" },
  { mode: "midnight", art: "midnight", logo: "logo_midnight", title: "BLACK DIAMOND", desc: "10 free spins with every cell starting at x4, sticky multipliers", btn: "Play", acc: "#8A6BFF" },''',
     '''  { mode: "chance", wide: true, art: "chance", logo: "logo_chance", title: "OVERCLOCK", desc: "Every spin with about 1.7x the chance of triggering a bonus. Stays on until you turn it off", btn: "Activate", acc: "#B8FF1F" },
  { mode: "nitro", wide: true, art: "nitro", logo: "logo_nitro", title: "MELTDOWN", desc: "Every cell preloaded from x16 to x2048 on each spin. Stays on until you turn it off", btn: "Activate", acc: "#8A3CFF" },
  { mode: "fillup", art: "fillup", logo: "logo_fillup", title: "DATA DUMP", desc: "Collect sticky Data Chips - 3 spins, back to 3 whenever something lands", btn: "Play", acc: "#FFE312" },
  { mode: "premium", art: "premium", logo: "logo_premium_zombie", title: "OUTBREAK", desc: "The virus spreads: 10 free spins with sticky multipliers", btn: "Play", acc: "#1FC8FF" },
  { mode: "midnight", art: "midnight", logo: "logo_midnight", title: "ZERO DAY", desc: "10 free spins with every cell starting at x4, sticky multipliers", btn: "Play", acc: "#FF2E93" },'''),
    ('    if (lbl) lbl.textContent = act === "nitro" ? T("Avalanche") : act === "chance" ? T("Chance") : T("Bet");',
     '    if (lbl) lbl.textContent = act === "nitro" ? T("Meltdown") : act === "chance" ? T("Overclock") : T("Bet");'),

    # ---------------------------------------------------------------- storage keys
    ('localStorage.getItem("falcos.vol")', 'localStorage.getItem("screamware.vol")'),
    ('localStorage.getItem("falcos.muted")', 'localStorage.getItem("screamware.muted")'),
    ('localStorage.setItem("falcos.vol", JSON.stringify(vol))', 'localStorage.setItem("screamware.vol", JSON.stringify(vol))', 2),
    ('localStorage.removeItem("falcos.muted")', 'localStorage.removeItem("screamware.muted")'),
    ('const betKey = () => "falcos.bet." + RGS.state.currency;', 'const betKey = () => "screamware.bet." + RGS.state.currency;'),

    # ---------------------------------------------------------------- the scene modules
    ('  if (window.SceneFX && SceneFX.layout) SceneFX.layout();\n  if (window.SkyFX) SkyFX.layout();\n  if (window.Layers) Layers.layout();\n  placeYeti();',
     '  if (window.SceneLife) SceneLife.layout();'),
    ('if (window.SceneFX) SceneFX.start($("bgwall"));\nif (window.SkyFX) SkyFX.start($("bgwall"));   // High Peaks: clouds, hut smoke and windows, spindrift and snow (no people)\n'
     'if (window.Layers) Layers.start($("bgwall"), $("camfar"));   // the scene in depth: far peaks, clouds, the summit, the lift, the flag; close drifts in the corners',
     '// SCREAMWARE: the scene\'s life is IN the picture (scenelife.js: hacked windows, the billboard, monitors, the moon\'s\n'
     '// halo, xerox dust, MELTDOWN\'s lightning) - one canvas on a desktop, the still plate on a phone. The logo on the\n'
     '// frame tears now and then.\n'
     'if (window.SceneLife) SceneLife.start($("bgwall"));\n'
     'if (window.GlitchFX) GlitchFX.haunt($("framelogo"));'),

    # ---------------------------------------------------------------- preload lists
    ('  for (const n of "YOUWNFRESPI") urls.add("assets/glacier/" + n + ".webp");   // YOU WON, FREE SPINS',
     '  for (const n of "YOUWNFRESPITLHBAD") urls.add("assets/letters/" + n + ".webp");   // YOU WON, FREE SPINS, 3 SPINS TO FILL THE BOARD'),
    ('  for (const n of ["plate_zombie", "plate_nitro", "plate_midnight"]) urls.add(plateUrl("assets/scene/" + n + ".webp"));   // the bonus scenes\n'
     '  for (const n of ["zombie", "nitro", "midnight"]) urls.add(plateUrl("assets/scene/signpatch_" + n + ".webp"));   // and their play-time sign patches\n',
     '  for (const n of ["plate_zombie", "plate_nitro", "plate_midnight", "plate_fillup"]) urls.add(plateUrl("assets/scene/" + n + ".webp"));   // the bonus scenes\n'),

    # ---------------------------------------------------------------- the ransom-note letters (were the glacier letters)
    ('function glacierWord(text) {', 'function ransomWord(text) {'),
    ('    else html += `<img src="assets/${/[0-9]/.test(ch) ? "num" : "glacier"}/${ch}.webp" alt="${ch}" draggable="false">`;',
     '    else html += `<img src="assets/${/[0-9]/.test(ch) ? "num" : "letters"}/${ch}.webp" alt="${ch}" draggable="false">`;'),

    # ---------------------------------------------------------------- headlines: the palette's sparks and glows
    ('''  { scale: 1,    sparks: 16, reach: .95, knock: .7,  flash: 0,   surge: .55, glow: "91, 140, 255", colors: ["#ffffff", "#BFD3FF", "#5B8CFF", "#FFA640"] },
  { scale: 1.07, sparks: 26, reach: 1.15, knock: 1,  flash: .28, surge: .75, glow: "255, 42, 61", colors: ["#FFC08A", "#FF7A1A", "#ffffff", "#5B8CFF"] },
  { scale: 1.14, sparks: 40, reach: 1.4, knock: 1.5, flash: .42, surge: 1,   glow: "91, 140, 255", colors: ["#BFD3FF", "#5B8CFF", "#FF7A1A", "#ffffff"] },
  { scale: 1.08, sparks: 34, reach: 1.3, knock: 1.1, flash: .3,  surge: .85, glow: "245, 197, 24", colors: ["#FFE58A", "#FFA640", "#ffffff", "#5B8CFF"] },''',
     '''  { scale: 1,    sparks: 16, reach: .95, knock: .7,  flash: 0,   surge: .55, glow: "184, 255, 31", colors: ["#ffffff", "#B8FF1F", "#F4F1E8", "#0B0B0D"] },
  { scale: 1.07, sparks: 26, reach: 1.15, knock: 1,  flash: .28, surge: .75, glow: "255, 46, 147", colors: ["#FF2E93", "#FFE312", "#ffffff", "#0B0B0D"] },
  { scale: 1.14, sparks: 40, reach: 1.4, knock: 1.5, flash: .42, surge: 1,   glow: "31, 200, 255", colors: ["#B8FF1F", "#FF2E93", "#1FC8FF", "#ffffff"] },
  { scale: 1.08, sparks: 34, reach: 1.3, knock: 1.1, flash: .3,  surge: .85, glow: "255, 227, 18", colors: ["#FFE312", "#F4F1E8", "#ffffff", "#0B0B0D"] },'''),

    # ---------------------------------------------------------------- the intro cards
    ('''    `<img class="ftitle" src="assets/logo.webp" alt="${T("High Peaks")}" draggable="false">` +''',
     '''    `<img class="ftitle" src="assets/logo.webp" alt="SCREAMWARE" draggable="false">` +'''),
    ('''        T(`<b>3</b> anywhere start <b>STASH</b>: sticky Buds worth <b>x0.2</b> to <b>x500</b> pile up while the spin gauge lasts. <b>4</b> or more start <b>FRESH POWDER</b>: <b>10</b> free spins where every cell multiplier stays for the whole bonus.`),
        T(`<b>3</b> start <b>STASH</b>, <b>4</b> or more <b>FRESH POWDER</b>: <b>10</b> free spins, sticky multipliers.`)) +''',
     '''        T(`<b>3</b> anywhere start <b>DATA DUMP</b>: sticky Data Chips worth <b>x0.2</b> to <b>x500</b> pile up while the signal lasts. <b>4</b> or more start <b>OUTBREAK</b>: <b>10</b> free spins where every cell multiplier stays for the whole bonus.`),
        T(`<b>3</b> start <b>DATA DUMP</b>, <b>4</b> or more <b>OUTBREAK</b>: <b>10</b> free spins, sticky multipliers.`)) +'''),
    ('''        T(`<b>3</b> anywhere - or <b>3</b> or more tokens of both kinds together - start <b>BLACK DIAMOND</b>: <b>10</b> free spins with sticky cell multipliers, every cell starting at <b>x4</b>, and Ice Bongs landing far more often.`),
        T(`<b>3</b> start <b>BLACK DIAMOND</b>: <b>10</b> free spins, every cell from <b>x4</b>.`)) +''',
     '''        T(`<b>3</b> anywhere - or <b>3</b> or more scatters of both kinds together - start <b>ZERO DAY</b>: <b>10</b> free spins with sticky cell multipliers, every cell starting at <b>x4</b>, and Upload Towers landing far more often.`),
        T(`<b>3</b> start <b>ZERO DAY</b>: <b>10</b> free spins, every cell from <b>x4</b>.`)) +'''),
    ('const FEATURE_JACKPOTS = [["MINI", 10, "#7CFF4F"], ["MINOR", 50, "#4FC3FF"], ["MAJOR", 250, "#C46BFF"], ["GRAND", 2500, "#FFD23F"]];',
     'const FEATURE_JACKPOTS = [["MINI", 10, "#B8FF1F"], ["MINOR", 50, "#1FC8FF"], ["MAJOR", 250, "#FF2E93"], ["GRAND", 2500, "#FFE312"]];'),

    # ---------------------------------------------------------------- the bonus intros
    ('''  fillup: { name: "STASH", logo: "assets/menu/logo_fillup.webp", x: false, noSpins: true,
    how: [`<b>Buds</b> stick where they land - green, gold and red, worth up to <b>x500</b> each - and change colour as they grow.`,
          `You start with <b>3</b> spins - the gauge shows how many are left. Every spin uses one; anything new landing sets it back to 3, and a <b>PEAK Token</b> adds <b>5</b> more. The bonus ends when no spins are left.`,
          `Lift Passes collect their neighbours, Gold Lift Passes collect the whole board and double it, Ice Bongs multiply them. At the end you win every drop left and every collector's total.`] },
  premium: { name: "BLIZZARD", logo: "assets/menu/logo_premium_zombie.webp", x: false, z: true,
    how: [`Fresh powder is dumping on the slopes. Every cell has its own multiplier, doubling each time a win or a feature hits it, up to <b>x2048</b>.`,
          `In here the cells keep their multipliers for the whole bonus: a cell that reached <b>x8</b> keeps it into the next spin and keeps growing. <b>3</b> or more PEAK Tokens at the end of a spin add <b>5</b> free spins.`] },
  midnight: { name: "BLACK DIAMOND", logo: "assets/menu/logo_midnight.webp", x: true,
    how: [`Sticky cell multipliers for the whole bonus, every cell starting at <b>x4</b> and doubling up to <b>x2048</b>.`,
          `Ice Bongs land far more often - and any cluster touching a <b>WHITEOUT</b> column pays the max win. <b>3</b> or more PEAK Tokens at the end of a spin add <b>5</b> free spins. The biggest bonus in the game.`] },''',
     '''  fillup: { name: "DATA DUMP", logo: "assets/menu/logo_fillup.webp", x: false, noSpins: true,
    how: [`<b>Data Chips</b> stick where they land - green, amber and red, worth up to <b>x500</b> each - and change colour as they grow.`,
          `You start with <b>3</b> spins - the signal meter shows how many are left. Every spin uses one; anything new landing sets it back to 3, and a <b>Scream Screen</b> adds <b>5</b> more. The bonus ends when no spins are left.`,
          `DEL Keys collect their neighbours, Gold ALL Keys collect the whole board and double it, Upload Towers multiply them. At the end you win every chip left and every collector's total.`] },
  premium: { name: "OUTBREAK", logo: "assets/menu/logo_premium_zombie.webp", x: false, z: true,
    how: [`The virus is loose and it spreads. Every cell has its own multiplier, doubling each time a win or a feature hits it, up to <b>x2048</b>.`,
          `In here the cells keep their multipliers for the whole bonus: a cell that reached <b>x8</b> keeps it into the next spin and keeps growing. <b>3</b> or more Scream Screens at the end of a spin add <b>5</b> free spins.`] },
  midnight: { name: "ZERO DAY", logo: "assets/menu/logo_midnight.webp", x: true,
    how: [`Sticky cell multipliers for the whole bonus, every cell starting at <b>x4</b> and doubling up to <b>x2048</b>.`,
          `Upload Towers land far more often - and any cluster touching a <b>MAX</b> column pays the max win. <b>3</b> or more Scream Screens at the end of a spin add <b>5</b> free spins. The biggest bonus in the game.`] },'''),
    ('''    wrap.className = "bonusintro" + (K.x ? " x" : "") + (K.z ? " z" : "");''',
     '''    wrap.className = "bonusintro k-" + kind + (K.x ? " x" : "") + (K.z ? " z" : "");'''),
    ('''        `<div class="byou">${glacierWord(T("You won")) || T("You won")}</div>` +
        (K.noSpins ? `<div class="bfs">${glacierWord(T("3 spins to fill the stash")) || T("3 spins to fill the stash")}</div>` :''',
     '''        `<div class="byou">${ransomWord(T("You won")) || T("You won")}</div>` +
        (K.noSpins ? `<div class="bfs">${ransomWord(T("3 spins to fill the board")) || T("3 spins to fill the board")}</div>` :'''),
    ('''        `<div class="bfs">${glacierWord(T("Free spins")) || T("Free spins")}</div>`) +''',
     '''        `<div class="bfs">${ransomWord(T("Free spins")) || T("Free spins")}</div>`) +'''),
    ('''      const sparkPaint = K.x ? ["#BFD3FF", "#5B8CFF", "#ffffff", "#FF7A1A"] : ["#FFC08A", "#FF7A1A", "#ffffff", "#FFB547"];''',
     '''      const sparkPaint = { fillup: ["#FFE312", "#F4F1E8", "#ffffff", "#0B0B0D"], premium: ["#1FC8FF", "#F4F1E8", "#ffffff", "#FF2E93"], midnight: ["#FF2E93", "#F4F1E8", "#ffffff", "#B8FF1F"] }[kind] || ["#B8FF1F", "#ffffff", "#FF2E93", "#F4F1E8"];
      if (window.GlitchFX) setTimeout(() => { if (wrap.isConnected) GlitchFX.burst(wrap.querySelector(".blogo"), 260, 1.4); }, 620);'''),

    # ---------------------------------------------------------------- the replay card: the word "cost" is never on screen (owner rule)
    (r'''  meta.textContent = T(`${modeName} \u00b7 event ${p.event} \u00b7 bet cost ${fmt(cost)} (x${MODE_COST[state.mode]} the bet of ${fmt(bet())})`);''',
     r'''  meta.textContent = T(`${modeName} \u00b7 event ${p.event} \u00b7 total bet ${fmt(cost)} (x${MODE_COST[state.mode]} the bet of ${fmt(bet())})`);'''),
    (r'''    result.innerHTML = T(`Bet cost ${fmt(cost)}<br>Payout ${fmt(payout)} \u00b7 ${round.payoutMultiplier.toFixed(2)}x the bet`);''',
     r'''    result.innerHTML = T(`Total bet ${fmt(cost)}<br>Payout ${fmt(payout)} \u00b7 ${round.payoutMultiplier.toFixed(2)}x the bet`);'''),

    # ---------------------------------------------------------------- a bonus ends: back to the city (or to MELTDOWN's, while that spin is on)
    ('  if (Scene.now !== "normal" && state.mode !== "nitro") Scene.to("normal");',
     '  if (Scene.now !== "normal" && Scene.now !== "nitro") Scene.to(state.mode === "nitro" && spinMode() === "nitro" ? "nitro" : "normal");'),

    # ---------------------------------------------------------------- stylesheet lines that named art which is gone
    ("""    --wall-patch: url("assets/scene/signpatch_lit.webp");   /* the building's lettering hidden during play (sign_patch.py) */""",
     '    --wall-patch: none;   /* (SCREAMWARE: the plates carry no lettering to hide) */'),
    ('            --wall-patch: url("assets/scene/signpatch_lit_m.webp"); }', '            --wall-patch: none; }'),
    ('    background: url("assets/scene/clouds_zombie.webp") 0 0 / 50% 100% repeat-x; animation: cloudDrift 38s linear infinite; }   /* (2026-11-26: was 90 s - "clouds always moving") */',
     '    display: none; }   /* (SCREAMWARE: no cloud strip - scenelife.js is the life of the scenes) */'),
    ('    background: url("assets/jackpot/board.webp") center / 100% 100% no-repeat; filter: drop-shadow(0 10px 16px rgba(0,0,0,.45)); }',
     '    display: none; }   /* (SCREAMWARE: no board round them - each jackpot is a pop-up window of its own) */'),
    ('    background: url("assets/scene/layers/spr_flag.webp") 99.25% 30.25% / 8.96% auto no-repeat; filter: saturate(.85); }',
     '    display: none; }   /* (SCREAMWARE: no flag) */'),
    # ---------------------------------------------------------------- the burst canvas is wiped in its OWN pixels
    # (owner, 2026-11-30, every game of the family: "explosion particles seem to just stay and not disappear at the
    # end of animations"). The canvas draws under a scale of device px per CSS px; clearRect(0, 0, width, height)
    # under that scale reaches only width x scale, so with devicePixelRatio below 1 (a zoomed-out browser) the right
    # and bottom strips were never wiped and every piece that crossed them stayed. tools/screamware/qa_burst_wipe.py
    ('ctx.clearRect(0, 0, shardCanvas.width, shardCanvas.height);', 'shardWipe();', 2),
    ('function burstStep() {\n',
     "// The wipe must be in the canvas's own pixels: the context is scaled by device px per CSS px (shardLayer), and a\n"
     "// clearRect under that scale stops short of the canvas's right and bottom edges whenever the scale is below 1 -\n"
     '// what was drawn there stayed on screen after the burst was over.\n'
     'function shardWipe() {\n'
     '  const c = shardCtx;\n'
     '  if (!c || !shardCanvas) return;\n'
     '  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, shardCanvas.width, shardCanvas.height); c.restore();\n'
     '}\n'
     'function burstStep() {\n'),
    # ---------------------------------------------------------------- the loading screen: the wordmark and the bar only
    # (Engine review of the sister game Shark Drift, 2026-12-03: "Please remove the (c) 2026 SMUKIEZ - ALL RIGHTS
    # RESERVED line from the loading screen. The Engine disclaimer text also does not need to be shown on the loading
    # screen, it is enough to have it in the Game Info." - as zeqpz/sharkdrift d69bc5b). The copyright line (.introtm,
    # its roll-up in runIntro) and the disclaimer (#introMsg) go, with their CSS; the disclaimer stays in rules.js.
    ("""  .introtm {
    position: absolute; left: 0; right: 0; top: calc(50% + var(--iw) * .21); z-index: 1; overflow: hidden;
    display: flex; justify-content: center; pointer-events: none;
  }
  .introtm span {
    display: block; padding: .2em 0 .3em; transform: translateY(120%);
    font: 600 clamp(9px, calc(var(--iw) * .016), 15px)/1.2 var(--plain); letter-spacing: .34em; text-transform: uppercase; color: #a9a9a9;
  }
""", ""),
    ("""  /* the foot: the loading bar, a hair of white that fills as the game's pieces arrive, and the
     disclosure under it in small type, where it can be read and ignored */
""", """  /* the foot: the loading bar, a hair of white that fills as the game's pieces arrive (the disclosure is in the
     game information only - Engine review 2026-12-03) */
"""),
    ("""  .intromsg {
    max-width: 620px; margin: 0;
    font-family: var(--plain); font-size: 9.5px; line-height: 1.7; color: #6c6c6c;
  }
""", ""),
    ("  .intro.static .introtm span { transform: none; }\n", ""),
    ("over them, and nothing scrolls. The disclosure under the loading bar shrinks to fit. */", "over them, and nothing scrolls. */"),
    ("    .intromsg { font-size: clamp(6.5px, 2.4vh, 9.5px); line-height: 1.45; margin-top: 1.4vh; max-width: 92vw; }\n", ""),
    (".intro, .intrologo, .intromsg, .introbar, .introfill { transition: none !important; }",
     ".intro, .intrologo, .introbar, .introfill { transition: none !important; }"),
    ("glow comes up and a small trademark line rolls up underneath; then it holds while the loading",
     "glow comes up and the TM pops on by the arrow; then it holds while the loading"),
    ("the trademark: a TM by the arrow and a line under the word that rolls up into view */", "the trademark: a TM by the arrow */"),
    ("""  <!-- the studio ident (runIntro): SMUKIEZ dropped in letter by letter (zeqpz/orleans' Fredoka letters), a trademark line, the loading bar -->\n""",
     """  <!-- the studio ident (runIntro): SMUKIEZ dropped in letter by letter (zeqpz/orleans' Fredoka letters), the loading bar.
       (Engine review 2026-12-03: no copyright line and no disclaimer here - the disclaimer is in the game information) -->\n"""),
    ("""    <div class="introtm" aria-hidden="true"><span>&copy; 2026 Smukiez &middot; All rights reserved</span></div>\n""", ""),
    ("""  <p class="intromsg" id="introMsg">Malfunction voids all wins and plays. A consistent internet
  connection is required. In the event of a disconnection, reload the game to finish any
  uncompleted rounds. The expected return is calculated over many plays. The game display is not
  representative of any physical device and is for illustrative purposes only. Winnings are
  settled according to the amount received from the Remote Game Server and not from events within
  the web browser. TM and &copy; 2026 Engine.</p>
""", ""),
    ("  // the glow comes up and the trademark rolls up underneath on the shimmer.", "  // the glow comes up and the TM pops on with the shimmer."),
    ("""    after(landed + 760, () => {   // the trademark rolls up underneath, and the TM pops on by the arrow
      const line = wrap.querySelector(".introtm span"), tm = pieceEl.tm;
      if (line) line.animate([{ transform: "translateY(120%)" }, { transform: "translateY(-12%)", offset: .7 }, { transform: "none" }],
                             { duration: 620, easing: "cubic-bezier(.2, .8, .3, 1)", fill: "both" });
""", """    after(landed + 760, () => {   // the TM pops on by the arrow
      const tm = pieceEl.tm;
"""),
]

# ============================================================================ index.html: whole blocks (start marker, end marker, new)
SCENE = r'''/* ---------- the scenes ---------- */
// a plate's 1600-wide twin on a phone-sized window (the same test as the stylesheet's --wall-img)
const SMALL_PLATES = matchMedia("(max-width: 900px) and (max-height: 1000px), (max-height: 500px)").matches;
const plateUrl = u => SMALL_PLATES ? u.replace(/\.webp$/, "_m.webp") : u;
// SCREAMWARE's scenes (the internal names are the base game's): "normal" the hacked city (bonus_wall.webp, #bgwall's
// own background), "zombie" OUTBREAK's poster wall in cyan, "midnight" ZERO DAY's lair in magenta, "nitro" MELTDOWN -
// the city in violet under lightning - and "fillup" DATA DUMP's wall in warning yellow. A bonus plate is laid over
// the city inside #bgwall (#bgalt). The change is a glitch: torn paper strips shut across the screen in the scene's
// spot colour (GlitchFX.wipe; a halftone screen on the way back to the city), the plate is swapped under them, the
// board tears for a moment. scenelife.js follows with that plate's own life; a bonus runs scanlines over its scene.
const Scene = (() => {
  const PLATES = { zombie: { url: plateUrl("assets/scene/plate_zombie.webp"), spot: "#1FC8FF" },
                   midnight: { url: plateUrl("assets/scene/plate_midnight.webp"), spot: "#FF2E93" },
                   nitro: { url: plateUrl("assets/scene/plate_nitro.webp"), spot: "#8A3CFF" },
                   fillup: { url: plateUrl("assets/scene/plate_fillup.webp"), spot: "#FFE312" } };
  let alt = null, now = "normal";
  const el = () => {
    if (alt) return alt;
    alt = document.createElement("div");
    alt.id = "bgalt"; alt.setAttribute("aria-hidden", "true");
    $("bgwall").appendChild(alt);
    return alt;
  };
  async function to(name) {
    if (name === now) return;
    const p = PLATES[name], spot = (p || PLATES[now] || { spot: "#B8FF1F" }).spot;
    const shut = window.GlitchFX && !REDUCED_MOTION ? GlitchFX.wipe(p ? "tear" : "dots", spot) : new Promise(r => setTimeout(r, REDUCED_MOTION ? 0 : 450));
    if (window.GlitchFX) GlitchFX.burst($("board"), 300, 1.3);
    await shut;
    const a = el();
    now = name;
    document.documentElement.dataset.scene = name;   // the stylesheet's accents follow the scene's spot colour
    if (window.SceneLife) SceneLife.scene(name);
    if (window.GlitchFX) GlitchFX.scanlines(!!p);
    if (p) { a.style.setProperty("--alt", `url("${p.url}")`); a.classList.add("on"); }
    else a.classList.remove("on");
  }
  return { to, get now() { return now; } };
})();

'''

WATCHER = r'''// No character stands by the board. The Watcher - a TV with a face, right of the board where High Peaks' yeti
// stood - was taken out on the owner's word, 2026-11-30 ("get rid of the tv"). The round still reports its moments
// (anticipation, win, big_win, bonus, lose) to charReact; nothing listens.
let charReact = () => {}, charEnter = () => {}, charExit = () => {};
'''

INDEX_BLOCKS = [
    ("/* ---------- the scenes ---------- */\n// a plate's 1600-wide twin", "// a short splash of a mode's logo (NITRO SPIN as it starts)", SCENE),
    ("// The yeti (owner, 2026-11-19: \"a yeti beast cartoon character", "const charsLoaded = Promise.resolve([]);", WATCHER),
]

# colours that mean something (a chip's own colour): left as they are
KEEP = [
    'const DROP_COLOUR = { BS: "#FF7A1A", FDG: "#6CFC54", FDA: "#FFB547", FDR: "#FF2A3D", ST: "#F5C518", GT: "#F5C518", GP: "#FFB547", ZP: "#FF6A1F" };',
    '({ FDG: "#6CFC54", FDA: "#FFB547", FDR: "#FF2A3D" })[fdArt(f.value)] : "#F5C518");',
]

INDEX_AFTER = [
    ('const DROP_COLOUR = { BS: "#FF7A1A", FDG: "#6CFC54", FDA: "#FFB547", FDR: "#FF2A3D", ST: "#F5C518", GT: "#F5C518", GP: "#FFB547", ZP: "#FF6A1F" };',
     'const DROP_COLOUR = { BS: "#B8FF1F", FDG: "#B8FF1F", FDA: "#FFB31F", FDR: "#FF3B2F", ST: "#F4F1E8", GT: "#FFE312", GP: "#1FC8FF", ZP: "#FFE312" };'),
    ('({ FDG: "#6CFC54", FDA: "#FFB547", FDR: "#FF2A3D" })[fdArt(f.value)] : "#F5C518");',
     '({ FDG: "#B8FF1F", FDA: "#FFB31F", FDR: "#FF3B2F" })[fdArt(f.value)] : "#FFE312");'),
]

# ---------------------------------------------------------------- owner, 2026-11-30 (on the finished text)
# "let all the buttons be used during spins and make the bonus buy hud and the info hud pause the game":
#   * the bet buttons choose the NEXT round's bet (selBet); a round in play keeps the bet it was staked at
#     (state.roundBet) - every win it shows is worked out from bet(), so that must not move under it;
#   * auto play, Bonus Buy and the bet answer while a round plays (not in a replay, not before the page is connected);
#   * the Bonus Buy panel and the game info page PAUSE the round: its outcome was fixed when it was staked, only its
#     telling waits (hold() / delay() wait at Pause.gate()); a buy confirmed meanwhile starts when that round is over.
INDEX_AFTER += [
    ('const bet = () => state.bets[state.betIdx] || 0;',
     '// (owner, 2026-11-30: every button works while a round plays) The bet buttons choose the NEXT round\'s bet; a round in\n'
     '// play keeps the bet it was staked at (state.roundBet, playRound) - every win it shows is worked out from it (cents()).\n'
     'const selBet = () => state.bets[state.betIdx] || 0;\n'
     'const bet = () => (state.playing && state.roundBet) || selBet();'),
    ('const modeOpen = (mode, b = bet()) =>', 'const modeOpen = (mode, b = selBet()) =>'),
    ('textContent = T(`${fmt(MODE_COST[m] * bet())} a spin`);', 'textContent = T(`${fmt(MODE_COST[m] * selBet())} a spin`);'),
    ('cost = MODE_COST[o.mode], price = cost * bet();', 'cost = MODE_COST[o.mode], price = cost * selBet();'),
    ('$("bonusBetVal").textContent = fmt(bet());', '$("bonusBetVal").textContent = fmt(selBet());'),
    ('$("autoBet").textContent = fmt(bet() * (MODE_COST[m] || 1))', '$("autoBet").textContent = fmt(selBet() * (MODE_COST[m] || 1))'),
    ('JSON.stringify({ s: RGS.sessionID, v: bet() })', 'JSON.stringify({ s: RGS.sessionID, v: selBet() })'),
    ('shown = bet() * (MODE_COST[act] || 1);', 'shown = selBet() * (MODE_COST[act] || 1);'),
    ('  state.playing = true; state.skip = false; state.mode = mode;\n  setButtons(false);',
     '  state.roundBet = selBet();   // the bet this round is staked at, whatever the bet buttons do meanwhile\n'
     '  state.playing = true; state.skip = false; state.mode = mode;\n  setButtons(false);'),
    ('  state.playing = false; state.skip = false;\n  setButtons(true);\n  return ok;',
     '  state.playing = false; state.skip = false; state.roundBet = 0;\n'
     '  document.body.classList.remove("paused");\n'
     '  setButtons(true);\n'
     '  refreshBet();   // the bar, the jackpots and the prices now speak for the bet that was chosen meanwhile\n'
     '  return ok;'),
    ('  $("autoBtn").disabled = !(on || state.auto > 0);\n'
     '  $("bonusBtn").disabled = !on;   // the panel itself gates what is affordable\n'
     '  $("betUp").disabled = !on || state.betIdx >= state.bets.length - 1;\n'
     '  $("betDown").disabled = !on || state.betIdx <= 0;\n',
     '  // (owner, 2026-11-30: "let all the buttons be used during spins") Only a page with no round to play - not connected\n'
     '  // yet, a replay - greys them: while a round plays, auto play, Bonus Buy and the bet all answer.\n'
     '  const live = on || (state.playing && !REPLAY);\n'
     '  $("autoBtn").disabled = !(live || state.auto > 0);\n'
     '  $("bonusBtn").disabled = !live;   // the panel itself gates what is affordable\n'
     '  $("betUp").disabled = !live || state.betIdx >= state.bets.length - 1;\n'
     '  $("betDown").disabled = !live || state.betIdx <= 0;\n'),
    ('function openBonus() {\n  if (REPLAY || !RGS.state.authenticated || state.playing) return;',
     'let bonusBack = null;   // the music that was playing when the panel came up (a bonus round\'s, mid-round)\n'
     'function openBonus() {\n  if (REPLAY || !RGS.state.authenticated) return;   // (2026-11-30) open mid-round too: it pauses the round'),
    ('  musicTo("menu", .8);\n  bshopArmed = null;',
     '  if (music.want !== "menu") bonusBack = music.want;\n  musicTo("menu", .8);\n  Pause.set("bonus", true);\n  bshopArmed = null;'),
    ('  if (music.want === "menu") musicTo("base", 1.2);   // the base game\'s loop picks up where it left off\n'
     '  showMenu($("bonusWrap"), false);',
     '  if (music.want === "menu") musicTo(bonusBack || "base", 1.2);   // the loop that was playing picks up where it left off\n'
     '  showMenu($("bonusWrap"), false);\n'
     '  Pause.set("bonus", false);'),
    ('  playRound(o.mode);\n}\nfunction paintBonus() {',
     '  buyRound(o.mode);\n}\n'
     '// A buy confirmed while a round is still playing (the panel paused it) starts when that round is over: one round at a\n'
     '// time, and the price was already shown and confirmed.\n'
     'async function buyRound(mode) {\n'
     '  while (state.playing) await new Promise(r => setTimeout(r, 120));\n'
     '  return playRound(mode);\n'
     '}\n'
     'function paintBonus() {'),
    ('    showMenu(wrap, on);\n    document.body.classList.toggle("menu-open", on);',
     '    showMenu(wrap, on);\n    Pause.set("info", on);   // (2026-11-30) the game info page pauses a round in play\n'
     '    document.body.classList.toggle("menu-open", on);'),
    ('function delay(ms) {\n  return new Promise(r => setTimeout(r, ms * tempo()));\n}',
     '// PAUSE (owner, 2026-11-30): while the Bonus Buy panel or the game info page is up, a round in play stops where it\n'
     '// is. Its outcome was fixed when it was staked, so only its telling waits: every step of a round goes through hold()\n'
     '// or delay(), and both wait here until the panel is gone. What is already moving (a tile mid-fall, a clip) finishes.\n'
     'const Pause = {\n'
     '  why: new Set(), waiting: [],\n'
     '  set(key, on) {\n'
     '    if (on) this.why.add(key); else this.why.delete(key);\n'
     '    document.body.classList.toggle("paused", this.why.size > 0 && !!state.playing);\n'
     '    if (!this.why.size) { const w = this.waiting; this.waiting = []; w.forEach(r => r()); }\n'
     '  },\n'
     '  gate() { return this.why.size ? new Promise(r => this.waiting.push(r)) : undefined; },\n'
     '};\n'
     'function delay(ms) {\n  return new Promise(r => setTimeout(r, ms * tempo())).then(() => Pause.gate());\n}'),
    ('const hold = ms => new Promise(r => setTimeout(r, ms * tempo()));',
     'const hold = ms => new Promise(r => setTimeout(r, ms * tempo())).then(() => Pause.gate());'),
]

# ============================================================================ rules.js
RULES = [
    ('''    H1: "Skis", H2: "Stash Jar", H3: "Snowboard", H4: "Ski Goggles",
    L1: "Hot Cocoa", L2: "Joint", L3: "Brownie", L4: "Beanie", L5: "Pizza Slice",
    ZP: "Lighter", ST: "Lift Pass", GT: "Gold Lift Pass", GP: "Ice Bong",
    FDG: "Bud (green)", FDA: "Bud (gold)", FDR: "Bud (red)",
    BS: "PEAK Token", DS: "Black Diamond Token",''',
     '''    H1: "The Screamer", H2: "Brain in a Jar", H3: "The Reaper", H4: "Chatter Teeth",
    L1: "Floppy Disk", L2: "Pixel Ghost", L3: "Pixel Skull", L4: "CCTV Camera", L5: "Hourglass Cursor",
    ZP: "Glitch Bomb", ST: "DEL Key", GT: "Gold ALL Key", GP: "Upload Tower",
    FDG: "Data Chip (green)", FDA: "Data Chip (amber)", FDR: "Data Chip (red)",
    BS: "Scream Screen", DS: "Death Screen",'''),
    ('  const PUMP = { DUSTING: [2, 4], POWDER: [8, 16], BLIZZARD: [32, 64] };', '  const PUMP = { LOW: [2, 4], MID: [8, 16], HIGH: [32, 64] };'),
    ('''    { keys: ["chance"], name: "HIGHER CHANCE", what: "Base spins with about 1.7 times the chance of triggering any bonus. Once activated it stays on for every spin until you turn it off." },
    { keys: ["fillup"], name: "Buy STASH", what: "Starts the STASH bonus." },
    { keys: ["premium"], name: "Buy FRESH POWDER", what: "Starts FRESH POWDER: 10 free spins with sticky cell multipliers." },
    { keys: ["nitro"], name: "AVALANCHE SPIN", what: "Spins with every cell preloaded with a multiplier from x16 to x2048. Once activated it stays on for every spin until you turn it off." },
    { keys: ["midnight"], name: "Buy BLACK DIAMOND", what: "Starts BLACK DIAMOND: 10 free spins with sticky cell multipliers, every cell starting at x4." },''',
     '''    { keys: ["chance"], name: "OVERCLOCK", what: "Base spins with about 1.7 times the chance of triggering any bonus. Once activated it stays on for every spin until you turn it off." },
    { keys: ["fillup"], name: "Buy DATA DUMP", what: "Starts the DATA DUMP bonus." },
    { keys: ["premium"], name: "Buy OUTBREAK", what: "Starts OUTBREAK: 10 free spins with sticky cell multipliers." },
    { keys: ["nitro"], name: "MELTDOWN", what: "Spins with every cell preloaded with a multiplier from x16 to x2048. Once activated it stays on for every spin until you turn it off." },
    { keys: ["midnight"], name: "Buy ZERO DAY", what: "Starts ZERO DAY: 10 free spins with sticky cell multipliers, every cell starting at x4." },'''),
    # the word "cost" may never be on screen (owner rule, carried over from Falcos): swept to "amount" in social copy
    # already; in the normal copy the column is headed "Amount" (as Falcos has it)
    ('''    ["pays", "wins"], ["paid", "won"], ["pay", "win"], ["costs", "is played for"], ["cost", "amount"],
  ];''',
     '''    ["pays", "wins"], ["paid", "won"], ["pay", "win"], ["costs", "is played for"], ["cost", "amount"],
  ];
  // Every word social mode may never show (Stake's restricted terms and their forms, and "cost": the owner's rule is
  // that it is never on screen in any mode): RULES.restricted(text) lists what a finished screen still holds.
  const RESTRICTED = /\\b(bets?|betting|bettor|rebet|buy(s|ing)?|bought|purchas(e|es|ed|ing)|cash|money|currency|credits?|credited|deposits?|withdraw(s|als?)?|funds?|wager(s|ed|ing)?|gambl(e|es|ed|ing)|stakes?|staked|pay(s|ing|er|ers|out|outs|table)?|paid|paylines?|costs?|costing|win feature)\\b/i;'''),
    ('''  return { render, T, PAYS, TIERS, NAMES, RTP, MAX_WIN };''',
     '''  /** The restricted words left in a piece of text (social-mode QA): [] when it is clean. */
  function restricted(text) {
    const out = [];
    const re = new RegExp(RESTRICTED.source, "gi");
    for (let m; (m = re.exec(String(text))); ) out.push(m[0]);
    return out;
  }

  return { render, T, restricted, PAYS, TIERS, NAMES, RTP, MAX_WIN };'''),
    ('''${t(`High Peaks is a 7-reel, 5-row video slot''', '''${t(`SCREAMWARE is a 7-reel, 5-row video slot'''),
    ('''<tr><th>${t("Mode")}</th><th>${t("Cost")}</th><th>${t("What you get")}</th></tr>''', '''<tr><th>${t("Mode")}</th><th>${t("Amount")}</th><th>${t("What you get")}</th></tr>'''),
    ('''${t("One spin. STASH, FRESH POWDER and BLACK DIAMOND trigger naturally from PEAK Tokens and Black Diamond Tokens.")}''',
     '''${t("One spin. DATA DUMP, OUTBREAK and ZERO DAY trigger naturally from Scream Screens and Death Screens.")}'''),
    ('''a buy asks you to confirm. HIGHER CHANCE and AVALANCHE SPIN, once activated,''', '''a buy asks you to confirm. OVERCLOCK and MELTDOWN, once activated,'''),
    ('''In the base game the cells reset every spin; in FRESH POWDER and BLACK DIAMOND they keep their multipliers for the whole bonus.`)}''',
     '''In the base game the cells reset every spin; in OUTBREAK and ZERO DAY they keep their multipliers for the whole bonus.`)}'''),
    ('''does the next feature fire: all Ice Bongs together, otherwise one Lift Pass or Gold Lift Pass, otherwise one Lighter (reel by reel, top to bottom).''',
     '''does the next feature fire: all Upload Towers together, otherwise one DEL Key or Gold ALL Key, otherwise one Glitch Bomb (reel by reel, top to bottom).'''),
    ('''${special("ZP", "Lighter", "Lights up its 3x3 area: its own cell and the 8 around it double their multipliers, and the paying symbols there burn - they clear, feeding their doubled multipliers into any cluster they were part of. Tokens keep their place but their cells still double. It does not appear in STASH.", social, t)}''',
     '''${special("ZP", "Glitch Bomb", "Blows up its 3x3 area: its own cell and the 8 around it double their multipliers, and the paying symbols there are wiped - they clear, feeding their doubled multipliers into any cluster they were part of. Scatters keep their place but their cells still double. It does not appear in DATA DUMP.", social, t)}'''),
    ('''${special("ST", "Lift Pass", "Scratches off one paying symbol that is on the board: every cell holding it doubles and burns, and so does the pass's own cell. In STASH it collects every Bud in its 8 neighbours, adding their values to its own, plus any collector there that activated on an earlier spin; with nothing to collect it is removed, otherwise it stays with its total.", social, t)}''',
     '''${special("ST", "DEL Key", "Deletes one paying symbol that is on the board: every cell holding it doubles and is wiped, and so is the key's own cell. In DATA DUMP it collects every Data Chip in its 8 neighbours, adding their values to its own, plus any collector there that activated on an earlier spin; with nothing to collect it is removed, otherwise it stays with its total.", social, t)}'''),
    ('''${special("GT", "Gold Lift Pass", "Every paying symbol on the board doubles and burns, and so does the pass's own cell. In STASH it collects every Bud on the whole board, then doubles everything it collected.", social, t)}''',
     '''${special("GT", "Gold ALL Key", "Select all, delete: every paying symbol on the board doubles and is wiped, and so is the key's own cell. In DATA DUMP it collects every Data Chip on the whole board, then doubles everything it collected.", social, t)}'''),
    ('''${special("GP", "Ice Bong", `The biggest single event - at most one per column. It rolls a multiplier: ${list(PUMP.DUSTING)}, ${list(PUMP.POWDER)}, ${list(PUMP.BLIZZARD)}, or MAX. With a multiplier, every cell in its column gets it and the paying symbols in the column burn. MAX: every cell in the column becomes a MAX cell, and any cluster touching a MAX cell pays the max win. Pumps in different columns fire together. In STASH it rolls ${x(2)} to ${x(64)} and multiplies every Bud in its column and any collector there that has already collected; then it leaves.`, social, t)}''',
     '''${special("GP", "Upload Tower", `The biggest single event - at most one per column. Its upload beam comes down the whole column and rolls a multiplier: ${list(PUMP.LOW)}, ${list(PUMP.MID)}, ${list(PUMP.HIGH)}, or MAX. With a multiplier, every cell in its column gets it and the paying symbols in the column are wiped. MAX: every cell in the column becomes a MAX cell, and any cluster touching a MAX cell pays the max win. Towers in different columns fire together. In DATA DUMP it rolls ${x(2)} to ${x(64)} and multiplies every Data Chip in its column and any collector there that has already collected; then it leaves.`, social, t)}'''),
    ('''${special("FDA", "Buds", `STASH only. Sticky: green ${list(DROPS.green)}, gold ${list(DROPS.amber)}, red ${list(DROPS.red)}. A drop that grows changes colour: green under x5, gold from x5, red from x50.`, social, t)}''',
     '''${special("FDA", "Data Chips", `DATA DUMP only. Sticky: green ${list(DROPS.green)}, amber ${list(DROPS.amber)}, red ${list(DROPS.red)}. A chip that grows changes colour: green under x5, amber from x5, red from x50.`, social, t)}'''),
    ('''${special("BS", "PEAK Token", "Appears anywhere. Exactly 3 in the base game (with no Black Diamond Token) start STASH; 4 or more start FRESH POWDER. Together with a Black Diamond Token, any 3 or more tokens start BLACK DIAMOND. During FRESH POWDER and BLACK DIAMOND, 3 or more on the board a free spin ends on add 5 free spins; in STASH, each one that lands adds 5 spins to the spin gauge. It does not form clusters and has no value of its own.", social, t)}''',
     '''${special("BS", "Scream Screen (FS)", "Appears anywhere. Exactly 3 in the base game (with no Death Screen) start DATA DUMP; 4 or more start OUTBREAK. Together with a Death Screen, any 3 or more scatters start ZERO DAY. During OUTBREAK and ZERO DAY, 3 or more on the board a free spin ends on add 5 free spins; in DATA DUMP, each one that lands adds 5 spins to the signal meter. It does not form clusters and has no value of its own.", social, t)}'''),
    ('''${special("DS", "Black Diamond Token", "Darker and rare. 3 in the base game (or in a HIGHER CHANCE spin) start BLACK DIAMOND, and so do 3 or more tokens of both kinds together (unless 4 or more of them are PEAK Tokens: that is FRESH POWDER). It does not form clusters and has no value of its own.", social, t)}''',
     '''${special("DS", "Death Screen (XFS)", "Darker and rare. 3 in the base game (or in an OVERCLOCK spin) start ZERO DAY, and so do 3 or more scatters of both kinds together (unless 4 or more of them are Scream Screens: that is OUTBREAK). It does not form clusters and has no value of its own.", social, t)}'''),
    ('''  <p><b>STASH</b> — ${t("Exactly 3 PEAK Tokens and no Black Diamond Token, or bought. A Bud collection game with a spin gauge that counts your spins left; no cell multipliers. It starts with 3 spins. Every spin uses one, and any spin that lands something new (a drop or a feature) sets it back to 3 if it was lower. A PEAK Token can land in an empty cell: it adds 5 spins on top, then leaves. The bonus ends when no spins are left. At the end you win the total of every drop left plus every collector's total, times the bet, capped at the max win.")}</p>
  <p><b>FRESH POWDER</b> — ${t("4 or more PEAK Tokens, or bought. 10 free spins of the base game with sticky cell multipliers: a cell that reached x8 keeps x8 into the next spin and keeps growing.")}</p>
  <p><b>BLACK DIAMOND</b> — ${t("3 Black Diamond Tokens, or 3 or more tokens of both kinds together (such as 2 PEAK Tokens and 1 Black Diamond Token), or bought. 10 free spins with sticky cell multipliers, every cell starting at x4, and Ice Bongs landing far more often. The biggest bonus in the game.")}</p>
  <p>${t("Re-triggers: in FRESH POWDER and BLACK DIAMOND, a free spin that ends with 3 or more PEAK Tokens on the board adds 5 free spins (up to 60 free spins in all). In STASH, every PEAK Token that lands adds 5 spins to the spin gauge. No bonus can start inside another.")}</p>''',
     '''  <p><b>DATA DUMP</b> — ${t("Exactly 3 Scream Screens and no Death Screen, or bought. A Data Chip collection game with a signal meter that counts your spins left; no cell multipliers. It starts with 3 spins. Every spin uses one, and any spin that lands something new (a chip or a feature) sets it back to 3 if it was lower. A Scream Screen can land in an empty cell: it adds 5 spins on top, then leaves. The bonus ends when no spins are left. At the end you win the total of every chip left plus every collector's total, times the bet, capped at the max win.")}</p>
  <p><b>OUTBREAK</b> — ${t("4 or more Scream Screens, or bought. 10 free spins of the base game with sticky cell multipliers: a cell that reached x8 keeps x8 into the next spin and keeps growing.")}</p>
  <p><b>ZERO DAY</b> — ${t("3 Death Screens, or 3 or more scatters of both kinds together (such as 2 Scream Screens and 1 Death Screen), or bought. 10 free spins with sticky cell multipliers, every cell starting at x4, and Upload Towers landing far more often. The biggest bonus in the game.")}</p>
  <p>${t("Re-triggers: in OUTBREAK and ZERO DAY, a free spin that ends with 3 or more Scream Screens on the board adds 5 free spins (up to 60 free spins in all). In DATA DUMP, every Scream Screen that lands adds 5 spins to the signal meter. No bonus can start inside another.")}</p>'''),
    ('''(every free spin of FRESH POWDER and BLACK DIAMOND and every STASH spin has its own chance)''', '''(every free spin of OUTBREAK and ZERO DAY and every DATA DUMP spin has its own chance)'''),
    ('''buy a bonus (STASH, FRESH POWDER, BLACK DIAMOND) or turn on a special spin (HIGHER CHANCE, AVALANCHE SPIN).''',
     '''buy a bonus (DATA DUMP, OUTBREAK, ZERO DAY) or turn on a special spin (OVERCLOCK, MELTDOWN).'''),
    ('''(with HIGHER CHANCE or AVALANCHE SPIN on, at that spin's price)''', '''(with OVERCLOCK or MELTDOWN on, at that spin's price)'''),
]

# ---- 2026-11-30 social mode (Stake's jurisdiction requirements): the wording table says what the sentence said.
# The word-for-word table left "paying" on the info page and turned "the new board is paid again" into "the new
# board is won again"; these two edits replace the table and T() with the three-pass version (the same text as
# High Peaks' rules.js). Check: tools/social_check.py.
RULES += [
    (r'''  // Restricted phrase -> replacement, from Stake's jurisdiction-requirements table. Longer
  // phrases first so "buy bonus" is swapped before "buy" gets a chance at it.
  const SWEEPS = [
    ["pay table", "win table"], ["paytable", "win table"], ["payouts", "wins"], ["payout", "win"],
    ["buying", "getting"], ["gambling", "play"],
    ["buy bonus", "get bonus"], ["bonus buy", "bonus"], ["total bet", "total play"],
    ["at the cost of", "for"], ["cost of", "can be played for"], ["pays out", "wins"],
    ["paid out", "won"], ["pay out", "win"], ["win feature", "play feature"],
    ["place your bets", "come and play"], ["betting", "playing"], ["bets", "plays"], ["bet", "play"],
    ["bought", "instantly triggered"], ["buy", "get"], ["purchase", "play"],
    ["cash", "coins"], ["money", "coins"], ["currency", "token"], ["credit", "balance"],
    ["wager", "play"], ["gamble", "play"], ["stake", "play amount"],
    ["pays", "wins"], ["paid", "won"], ["pay", "win"], ["costs", "is played for"], ["cost", "amount"],
  ];
''',
     r'''  // Restricted phrase -> replacement, from Stake's jurisdiction-requirements table
  // (studio.engine.io/docs/approval-guidelines/jurisdiction-requirements). Three passes, the most specific first,
  // so that a sentence still says what it said (reviewer, 2026-11-30: "the original context and meaning of each
  // sentence remain unchanged"):
  //   SWEEPS_EXACT  a whole label with its own wording: the bonus button's "Buy" (over "Bonus": "buy bonus" is
  //                 "get bonus" in the table), and a card button with no room for more;
  //   SWEEPS_SAY    phrases of this game's own copy where a word-for-word swap would change the sentence
  //                 ("the new board is paid again" is not "the new board is won again"; a bet is a "play amount"
  //                 wherever it is an amount);
  //   SWEEPS        Stake's table itself, longer phrases first so "buy bonus" is swapped before "buy" gets at it.
  const SWEEPS_EXACT = { "buy": "get", "lower the bet": "lower the play" };
  const SWEEPS_SAY = [
    ["paying symbols", "win-table symbols"], ["paying symbol", "win-table symbol"],
    ["is paid again", "is checked for wins again"],
    ["it is paid and the board refills", "its win is awarded and the board refills"],
    ["is settled and paid", "is settled and any win is added to your balance"],
    ["is paid at once", "is awarded at once"], ["pays a jackpot", "awards a jackpot"],
    ["a buy asks you to confirm", "a bonus asks you to confirm"], ["buy a bonus", "get a bonus"],
    ["bet too high", "play amount too high"], ["current bet", "current play amount"], ["same bet", "same play amount"],
    ["your bet", "your play amount"], ["that bet", "that play amount"], ["the bet", "the play amount"],
  ];
  const SWEEPS = [
    ["be awarded to player's accounts", "appear in player's accounts"], ["place your bets", "come and play"],
    ["at the cost of", "for"], ["cost of", "can be played for"],
    ["pay table", "win table"], ["paytable", "win table"], ["payouts", "wins"], ["payout", "win"],
    ["buy bonus", "get bonus"], ["bonus buy", "bonus"], ["total bet", "total play"], ["win feature", "play feature"],
    ["pays out", "wins"], ["paid out", "won"], ["pay out", "win"],
    ["buying", "getting"], ["bought", "instantly triggered"], ["buy", "play"], ["purchase", "play"],
    ["betting", "playing"], ["rebet", "respin"], ["bets", "plays"], ["bet", "play"],
    ["gambling", "play"], ["gamble", "play"], ["wager", "play"], ["stake", "play amount"],
    ["cash", "coins"], ["money", "coins"], ["currency", "token"], ["credit", "balance"],
    ["funds", "balance"], ["fund", "balance"], ["deposit", "get coins"], ["withdraw", "redeem"],
    ["payer", "winner"], ["paying", "winning"], ["pays", "wins"], ["paid", "won"], ["pay", "win"],
    ["costs", "is played for"], ["cost", "amount"],
  ];
'''),
    (r'''  function T(text, social) {
    if (!social) return text;
    let out = text;
    for (const [from, to] of SWEEPS) {
      out = out.replace(new RegExp("\\b" + from + "\\b", "gi"), m => recase(m, to));
    }
    return out;
  }
''',
     r'''  const sweep = (text, table) => {
    let out = text;
    for (const [from, to] of table) {
      out = out.replace(new RegExp("\\b" + from.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "\\b", "gi"), m => recase(m, to));
    }
    return out;
  };
  function T(text, social) {
    if (!social) return text;
    const s = String(text), core = s.trim(), whole = SWEEPS_EXACT[core.toLowerCase()];
    if (whole) return s.replace(core, recase(core, whole));
    return sweep(sweep(s, SWEEPS_SAY), SWEEPS);
  }
'''),
]


# ---- 2026-11-30 Gold Coins (XGC): the live RGS sends maxBet 0 for every mode, which means "no cap of its own",
# not "mode off". Read as "off" it locked the whole game on stake.us under GC (Engine's test of High Peaks, the same
# code): no base spin, no bonus mode, no /play request. frontend/rgs.js modeMaxBet now gives null for 0; this is the
# page's side of it. Check: tools/gc_wallet_check.py.
INDEX_AFTER += [
    ('''// A mode's own bet cap from authenticate (gameModes[].maxBet): over it the RGS refuses the round; 0 = the mode is off (XGC)''',
     '''// A mode's own bet cap from authenticate (gameModes[].maxBet): over it the RGS refuses the round. RGS.modeMaxBet gives
// null for "no cap" - including the maxBet: 0 the live RGS sends for every mode under Gold Coins (XGC)'''),
    ('''return mx === null || (mx > 0 && b <= mx); };''', '''return mx === null || b <= mx; };'''),
]


# ---- 2026-12-01 BOARD FX (Engine's review: "Poor animations"; owner: "the animations were rated poor and could be
# improved overall ... add more fx as well"). frontend/boardfx.js draws the comic + glitch effects round and over the
# board; these are its hooks on the round's beats - every one a call that returns at once (the round never waits on
# an effect, except the quarter second a bonus's end page-tear takes to shut). tools/screamware/qa_boardfx.py checks.
INDEX_AFTER += [
    ('<script src="glitchfx.js"></script>\n', '<script src="glitchfx.js"></script>\n<script src="boardfx.js"></script>\n'),
    # the symbols idle more often - something on the board is always moving, never a third of it at once (a phone keeps
    # the old pace: nothing extra moving at rest there)
    ('const SYM_IDLE_REST = [4000, 11000];   // ms an icon rests between its idle cycles, at random (the first 0 to the most after it lands)\n'
     'const SYM_IDLE_MAX_SHARE = .2;        // at most this share of the board mid-idle at once: a start over it waits a moment',
     '// (2026-12-01, the review\'s "poor animations": something on the board should always be moving, but never a third of\n'
     '// it at once) A desktop rests an icon 1.5-5 s between idles with up to 30% of the board mid-idle; a phone keeps the\n'
     '// old 4-11 s and 20% (the phone tier: as little as can be moving at rest).\n'
     'const SYM_IDLE_REST = window.MOBILE ? [4000, 11000] : [1500, 5000];   // ms an icon rests between its idle cycles, at random (the first 0 to the most after it lands)\n'
     'const SYM_IDLE_MAX_SHARE = window.MOBILE ? .2 : .3;   // at most this share of the board mid-idle at once: a start over it waits a moment'),
    # a cluster pays: its sound effect, a shock ring, splats and pixels, the window shakes, a scanline sweep
    ('      const winX = cents(w.win) / Math.max(1, bet()), big = Math.min(1, Math.log10(1 + Math.max(0, winX)) / 2);   // 1x .15, 10x .52, 100x 1\n',
     '      const winX = cents(w.win) / Math.max(1, bet()), big = Math.min(1, Math.log10(1 + Math.max(0, winX)) / 2);   // 1x .15, 10x .52, 100x 1\n'
     '      if (window.BoardFX) BoardFX.cluster(w.positions.map(rc), w.symbol, size, winX);   // AAAH! ZZAP! SHNK! ... (boardfx.js)\n'),
    # a fast fall gets comic speed lines (.cell.tdrop.spd::before, desktop)
    ('  cell.style.setProperty("--bnc", (.45 + .55 * blur).toFixed(2));\n  return time;',
     '  cell.style.setProperty("--bnc", (.45 + .55 * blur).toFixed(2));\n'
     '  cell.classList.toggle("spd", blur > .4);   // a fast fall: comic speed lines over it (boardfx.js, desktop)\n  return time;'),
    # the reveal: paper dust where each tile lands; a scatter switches on like a CRT
    ('      landFoley(shownSym[r] && shownSym[r][y], r);   // what it is made of, where it is\n',
     '      landFoley(shownSym[r] && shownSym[r][y], r);   // what it is made of, where it is\n'
     '      if (window.BoardFX) BoardFX.dust(r, y, true);\n'),
    ('        c.classList.add("scatland");\n',
     '        c.classList.add("scatland");\n        if (window.BoardFX) BoardFX.scatter(r, y, crew ? "BS" : "DS");   // a CRT switching on in its cell\n'),
    # two scatters down: TV static over the reels still to land, until their icons come in
    ('    goldReels.forEach(el => { el.classList.add("antic"); anticOn(el); });',
     '    goldReels.forEach(el => { el.classList.add("antic"); anticOn(el); if (window.BoardFX) BoardFX.staticOn(el); });'),
    ('        later(allOut + inExtra, () => reel.style.setProperty("--tempo", String(tt)));   // (the fall reads the reel\'s clock)',
     '        later(allOut + inExtra, () => { reel.style.setProperty("--tempo", String(tt)); if (window.BoardFX) BoardFX.staticOff(reel); });   // (the fall reads the reel\'s clock; the static clears as its icons come in)'),
    ('function anticOff(reel) {\n', 'function anticOff(reel) {\n  if (window.BoardFX) BoardFX.staticOff(reel);\n'),
    # the tumble's refill: dust as each tile lands (a scatter: its CRT), and the board's tiny bounce as it settles
    ('          landFoley(l.sym, l.reel);\n',
     '          landFoley(l.sym, l.reel);\n'
     '          if (window.BoardFX) { BoardFX.dust(l.reel, l.row); if (l.sym && (l.sym.name === "BS" || l.sym.name === "DS")) BoardFX.scatter(l.reel, l.row, l.sym.name); }\n'),
    ('    await delay(500 * slowest);\n    eachCell((el, r, y) => {',
     '    await delay(500 * slowest);\n    if (window.BoardFX && landers.length) BoardFX.settle();   // the refill settles with a tiny bounce\n    eachCell((el, r, y) => {'),
    # a cell multiplier goes up: its badge glitches, pixels fly off it
    ('  if (pop && v >= 2) bumpBadge(r, y);\n}',
     '  if (pop && v >= 2) { bumpBadge(r, y); if (window.BoardFX) BoardFX.multUp(r, y, v); }\n}'),
    # the Glitch Bomb: KA-BLAM!, a shockwave, debris (the base game and DATA DUMP)
    ('      sfx("zippoBurn");\n      fireBox((ev.cells || []).map(rc));\n',
     '      sfx("zippoBurn");\n      fireBox((ev.cells || []).map(rc));\n      if (window.BoardFX) BoardFX.bomb((ev.cells || []).map(rc), rc(ev));\n'),
    ('    fireBox(area);\n', '    fireBox(area);\n    if (window.BoardFX) BoardFX.bomb(area, rc(ev));\n'),
    # a DEL / ALL key: its command typed into a DOS window by the key, then the wipe
    ('      const card = scratchCard(ev, gold);\n',
     '      const card = scratchCard(ev, gold);\n'
     '      if (window.BoardFX) BoardFX.command(rc(ev), gold ? ["SELECT ALL", "DEL *.*"] : ["DEL *." + (ev.target ? (SYM[ev.target] || { label: ev.target }).label : "NUL")],\n'
     '        (ev.burned || []).length, gold);\n'),
    ('    tick(`<b>${ev.kind === "gold" ? "GOLD ALL KEY" : "DEL KEY"}</b> collects`);',
     '    if (window.BoardFX) BoardFX.command(me, ev.kind === "gold" ? ["SELECT ALL", "COPY *.*"] : ["COPY *.CHIP"], (ev.collected || []).length, ev.kind === "gold", "COPIED");\n'
     '    tick(`<b>${ev.kind === "gold" ? "GOLD ALL KEY" : "DEL KEY"}</b> collects`);'),
    # the Upload Tower's beam: sparks off its falling front
    ('  const breaks = [...(ev.burned || []), ev], dropMs = REDUCED_MOTION ? 0 : 520 * tempo();\n',
     '  const breaks = [...(ev.burned || []), ev], dropMs = REDUCED_MOTION ? 0 : 520 * tempo();\n'
     '  if (window.BoardFX) BoardFX.beam({ x: col.x + col.w / 2 - bw / 2, y: col.y - pb.h * .16, w: bw, h: bh }, dropMs, full);   // sparks off its front\n'),
    # the scatters that start a bonus shout
    ('    Cam.trigger(cells, ev.symbol === "DS");\n',
     '    Cam.trigger(cells, ev.symbol === "DS");\n    if (window.BoardFX) BoardFX.trigger((ev.positions || []).map(rc), ev.symbol);   // SCREEE! / FLATLINE!\n'),
    ('      Cam.trigger(cells);\n      charReact("bonus");\n',
     '      Cam.trigger(cells);\n      if (window.BoardFX) BoardFX.trigger(ev.positions.map(rc), "BS");\n      charReact("bonus");\n'),
    # a big-win tier crossed: the sunburst, the confetti, the screen-wide tear
    ('  if (window.GlitchFX) { GlitchFX.burst(null, 240 + lvl * 70, 1.3 + lvl * .45); GlitchFX.popups(3 + lvl * 3); }\n  Cam.headline(lvl);',
     '  if (window.GlitchFX) { GlitchFX.burst(null, 240 + lvl * 70, 1.3 + lvl * .45); GlitchFX.popups(3 + lvl * 3); }\n'
     '  if (window.BoardFX) BoardFX.tier(wrap, head, lvl);   // a halftone sunburst behind the title, pixel confetti, a screen-wide tear\n'
     '  Cam.headline(lvl);'),
    # the bonus: a page of the comic torn shut and ripped open into its intro, out of it, and at its end
    ('    wrap.classList.add("black");                // the game fades to black\n',
     '    wrap.classList.add("black");                // the game fades to black\n'
     '    // (boardfx.js) under a page of the comic torn shut, ripped open onto the wall as it comes up (a desktop\'s)\n'
     '    if (window.BoardFX) BoardFX.pageTear({ fillup: "#FFE312", premium: "#1FC8FF", midnight: "#FF2E93" }[kind] || "#B8FF1F", T("MEANWHILE..."), 560);\n'),
    ('      wrap.classList.remove("up");             // the wall and the words fade to black\n',
     '      wrap.classList.remove("up");             // the wall and the words fade to black\n'
     '      if (window.BoardFX) BoardFX.pageTear({ fillup: "#FFE312", premium: "#1FC8FF", midnight: "#FF2E93" }[kind] || "#B8FF1F", "", 760);\n'),
    ('    await totalWinScreen(cents(ev.amount), { total: true });\n    bonusOver();',
     '    await totalWinScreen(cents(ev.amount), { total: true });\n'
     '    if (window.BoardFX) await BoardFX.pageTear(null, T("LATER..."), 640 * tempo());   // the bonus board goes under a torn page\n'
     '    bonusOver();'),
]

# ---------------------------------------------------------------- 2026-12-01, the symbol animations pass 2
# The idles are now 32 frames at the full 30 fps (pack_sym.py), held cut out at screen size: twice the frames, twice
# the memory. A phone plays no idle at all (memory/ios-phone-tier-rules: nothing animating at rest on a phone), so it
# never fetches the idle sheets either - its symbol memory ends up below what it was before this pass.
INDEX_AFTER += [
    ('for (const clip of ["hit", "idle", "burn"]) await Promise.all(',
     'for (const clip of (window.MOBILE ? ["hit", "burn"] : ["hit", "idle", "burn"])) await Promise.all('),
    ('  if (document.hidden || REDUCED_MOTION) return;\n  const now = performance.now();\n  let idling = 0;',
     '  if (document.hidden || REDUCED_MOTION || window.MOBILE) return;   // a phone rests: no idles (see the preload)\n'
     '  const now = performance.now();\n  let idling = 0;'),
]

# ---------------------------------------------------------------- owner, 2026-12-02 (zeqpz/screamware 3f58714)
# Made on GitHub by hand in frontend/index.html; carried into the generator here (2026-12-05) so a regenerated page keeps
# it - the generator then reproduced 3f58714's page (with d2ae493's loading screen) byte for byte. The bonus screen's
# white how-it-works lettering is in front_pass.css; the smaller kaboom is in boardfx.js.
# - "The kaboom FX are covering over our original exit animations ... make them smaller" / "When the kaboom covers
#   everything green get rid of that part and just make the animations break apart the same time as the kaboom": no
#   green frame glow (boardFlash) or tile glows (glowTiles) on a cluster; the paid icons play their exit clip as the
#   word goes off (breakCells), and the tumble's break skips them. DATA DUMP keeps the old act (its chips stay put).
# - "Make the normal gameplay 30% faster": BASE_PACE = 1/1.3; clipWait() lets a step wait for a whole symbol clip.
# - the bonus screen's how-it-works box glitches (GlitchFX.burst, quiet) every 2.6-4.2 s while it waits.
# - "Add a slight zoom in with the cinematic camera to the FS / XFS symbols": Cam.scatter (reveal and tumble landings).
INDEX_AFTER += [
    ('  .cell.burning .ico { filter: none; }   /* (SCREAMWARE: no frost glow - the exit clip is its own glitch tear and pixel burst) */\n',
     '  .cell.burning .ico { filter: none; }   /* (SCREAMWARE: no frost glow - the exit clip is its own glitch tear and pixel burst) */\n'
     '  .cell.burning .wfxb, .cell.burning .wfx { display: none !important; }   /* (2026-12-02) the win sparkle never covers the break */\n'),
    ('const tempo = () => (state.skip || $("turbo").checked) ? TEMPO_FAST : state.bonus === "fillup" ? BONUS_PACE : 1;\n',
     '// The normal pace (owner, 2026-12-02: "make the normal gameplay 30% faster"): the base game and the two bonuses that\n'
     "// play at its pace run every hold, wait and CSS animation 1.3x faster. The symbols' own clips keep their speed, and a\n"
     '// step that waits for one waits for all of it (clipWait), so a win act or an exit is never cut short by the faster pace.\n'
     'const BASE_PACE = 1 / 1.3;\n'
     'const tempo = () => (state.skip || $("turbo").checked) ? TEMPO_FAST : state.bonus === "fillup" ? BONUS_PACE : BASE_PACE;\n'),
    ('const hold = ms => new Promise(r => setTimeout(r, ms * tempo())).then(() => Pause.gate());   // never collapses, only quickens\n',
     'const hold = ms => new Promise(r => setTimeout(r, ms * tempo())).then(() => Pause.gate());   // never collapses, only quickens\n'
     "// A symbol clip's own length, in real ms (clips never speed up): at the normal pace a step waits at least this long, so\n"
     '// the clip plays out in full. Rapid and Skip hurry on as before (they never waited for whole clips).\n'
     'const clipWait = ms => (ms > 0 && tempo() > TEMPO_FAST) ? new Promise(r => setTimeout(r, ms)) : null;\n'),
    ('  }\n'
     '  // home: back to rest, and the animations dropped once there (nothing left on the layers)\n',
     '  }\n'
     '  // an FS / XFS landing (owner, 2026-12-02: "add a slight zoom in with the cinematic camera to the FS / XFS symbols"):\n'
     '  // in on it - a touch more for the XFS - then home again by itself, so it never leaves the board zoomed; a cluster,\n'
     '  // a bonus trigger or rest() takes over from wherever it is\n'
     '  function scatter(el, extreme = false) {\n'
     '    if (!ready()) return;\n'
     '    const F = centreOf([el]);\n'
     '    if (!F) return;\n'
     '    const to = aim(F, 1 + amp(extreme ? .15 : .12), .18, 0);\n'
     '    const inn = 380 * sp(), all = inn + 1300 * sp();\n'
     '    const mine = play(spring(t => t < inn ? to : REST, all, t => t < inn ? 300 * sp() : 650 * sp()), all);\n'
     '    setTimeout(() => { if (gen === mine) reset(); }, all + 40);\n'
     '  }\n'
     '  // home: back to rest, and the animations dropped once there (nothing left on the layers)\n'),
    ('  return { cluster, punch, quake, sweep, trigger, headline, rest, reset, restRect, pose };\n',
     '  return { cluster, punch, quake, sweep, trigger, scatter, headline, rest, reset, restRect, pose };\n'),
    ('        if (window.BoardFX) BoardFX.scatter(r, y, crew ? "BS" : "DS");   // a CRT switching on in its cell\n',
     '        if (window.BoardFX) BoardFX.scatter(r, y, crew ? "BS" : "DS");   // a CRT switching on in its cell\n'
     '        Cam.scatter(c, !crew);   // and the camera leans in on it (FS; a touch more for the XFS)\n'),
    ('}\n'
     'function flashCells(list, colour = "#B8FF1F") {\n',
     '}\n'
     '// A paid cluster breaking apart on its kaboom (winInfo): each icon plays its exit clip (burn) along the cluster with a\n'
     "// small stagger and its break sound, and its cell is emptied just before the clip's last frame - the same path as a\n"
     "// tumble's break (tumbleBoard), which then skips these cells. A cell is marked (_burnT) at once, so nothing breaks it\n"
     "// twice; an icon whose exit sheet is not in yet is left for the tumble's own break. Returns when the last one is done.\n"
     'function breakCells(positions) {\n'
     '  const list = (positions || []).map(rc).filter(([r, y]) => shownSym[r] && shownSym[r][y] && shownSym[r][y].name !== "X" && !cellEls[r][y]._burnT);\n'
     '  const gap = Math.min(40, Math.floor(300 / Math.max(1, list.length))) * tempo();\n'
     '  const vol = Math.max(.5, 1 / Math.sqrt(Math.max(1, list.length / 5)));\n'
     '  let end = 0, i = 0;\n'
     '  for (const [r, y] of list) {\n'
     '    const cell = cellEls[r][y], rig = rigOf(cell), clip = CLIP_OF.burn || "burn";\n'
     '    const sheet = rig && SYMF.sheets.get(rig._name + "_" + clip), ms = winClipMs([cell], "burn");\n'
     '    if (!ms || !sheet || !sheet.ok || REDUCED_MOTION) continue;\n'
     '    const at0 = i * gap, rate = (.94 + Math.random() * .14) * .94 * (1 + Math.min(i, 8) * .007);\n'
     '    i++;\n'
     '    end = Math.max(end, at0 + ms);\n'
     '    clearTimeout(cell._burnT);\n'
     '    cell._burnT = setTimeout(() => { cell._burnT = 0; setCell(r, y, { name: "X" }); cell.classList.remove("burning"); }, at0 + ms * .96);\n'
     '    setTimeout(() => {\n'
     '      if (!cell._burnT) return;   // the cell was filled again meanwhile (setCell clears the mark)\n'
     '      cell.classList.add("burning");\n'
     '      rigPlay(cell, "burn");\n'
     '      setTimeout(() => { sfxGap("iceBreak", 30, rate, { pan: sndPan(r), vol }); multEls[r][y].classList.add("bare"); }, 200 * tempo());   // frame 6: it bursts\n'
     '    }, at0);\n'
     '  }\n'
     '  return end;\n'
     '}\n'
     'function flashCells(list, colour = "#B8FF1F") {\n'),
    ('    boardFlash("win", ev.wins.length);\n',
     '    // (owner, 2026-12-02: "when the kaboom covers everything green get rid of that part") no green frame glow and no\n'
     '    // green tile glows on a cluster any more (boardFlash / glowTiles); the kaboom itself is smaller (boardfx.js)\n'),
    ('      for (const p of w.positions) { const cell = at(p); winFx(cell); cell.classList.add("winhit"); rigPlay(cell, "win"); }\n',
     '      // (owner, 2026-12-02: "just make the animations break apart the same time as the kaboom") the paid icons break\n'
     '      // away - their own exit clip - as the sound effect goes off, instead of a win act first and the break in the\n'
     "      // tumble (which skips a cell already broken, and drops its refill as before). DATA DUMP's chips stay put: there\n"
     '      // the icons still act. winhit keeps them lit under the spotlight while they go.\n'
     '      const breaks = state.bonus !== "fillup";\n'
     '      for (const p of w.positions) { const cell = at(p); cell.classList.add("winhit"); if (!breaks) { winFx(cell); rigPlay(cell, "win"); } }\n'
     '      const actMs = breaks ? 0 : winClipMs(w.positions.map(at));\n'),
    ('      const drawMs = glowTiles(w.positions);\n',
     ''),
    ('      if (window.BoardFX) BoardFX.cluster(w.positions.map(rc), w.symbol, size, winX);   // AAAH! ZZAP! SHNK! ... (boardfx.js)\n',
     '      if (window.BoardFX) BoardFX.cluster(w.positions.map(rc), w.symbol, size, winX);   // AAAH! ZZAP! SHNK! ... (boardfx.js)\n'
     '      const breakMs = breaks ? breakCells(w.positions) : 0;   // ... and the cluster breaks apart with it\n'),
    ('      const lit = w.positions.map(at);\n'
     '      await hold(Math.max(600, drawMs + 260, winClipMs(lit) + 80, chipMs + 120));\n',
     '      await Promise.all([hold(Math.max(600, chipMs + 120, actMs + 80)), clipWait(Math.max(actMs, breakMs) + 80)]);\n'),
    ('      await delay(Math.max(BURST_AT + BREAK_HOLD + 240, burnMs));   // the last one has shattered and gone\n',
     '      await Promise.all([delay(Math.max(BURST_AT + BREAK_HOLD + 240, burnMs)), clipWait(burnMs)]);   // the last one has shattered and gone\n'),
    ('          if (window.BoardFX) { BoardFX.dust(l.reel, l.row); if (l.sym && (l.sym.name === "BS" || l.sym.name === "DS")) BoardFX.scatter(l.reel, l.row, l.sym.name); }\n',
     '          if (window.BoardFX) { BoardFX.dust(l.reel, l.row); if (l.sym && (l.sym.name === "BS" || l.sym.name === "DS")) BoardFX.scatter(l.reel, l.row, l.sym.name); }\n'
     '          if (l.sym && (l.sym.name === "BS" || l.sym.name === "DS")) Cam.scatter(cellEls[l.reel][l.row], l.sym.name === "DS");\n'),
    ('      if (autoplaying()) holdTimer = setTimeout(go, Math.max(2200, 4500 * tempo()));   // quicker in Rapid, never too quick to read\n',
     '      if (autoplaying()) holdTimer = setTimeout(go, Math.max(2200, 4500 * tempo()));   // quicker in Rapid, never too quick to read\n'
     '      // the how-it-works box: a short burst of bad signal every 2.6-4.2 s while the screen waits for the player - quiet\n'
     '      // (strength 1: no swish sound), lines and blocks only on a phone; first once the box has risen in (brise, ~2 s)\n'
     '      const how = wrap.querySelector(".bhow");\n'
     '      if (window.GlitchFX && how && !REDUCED_MOTION) {\n'
     '        const jolt = () => {\n'
     '          if (!wrap.isConnected || phase !== 1) return;\n'
     '          if (!document.hidden) GlitchFX.burst(how, 180 + Math.random() * 120, 1);\n'
     '          setTimeout(jolt, 2600 + Math.random() * 1600);\n'
     '        };\n'
     '        setTimeout(jolt, 2300);\n'
     '      }\n'),
]

"""SCREAMWARE: the phone tier - Engine's live test, 2026-12-05: "We've tested the game on an iPhone 12, running iOS
18.6.2. The game crashes shortly after initiating a play or shortly after re-entering the game."

Safari kills a page that outgrows its memory. SCREAMWARE was made from High Peaks (2eb3e5e) BEFORE High Peaks got its
phone tier (zeqpz/skiiresort 5670905, after the same note from Engine on 2026-11-30): window.MOBILE was set here and
the new visuals read it (scenelife.js / glitchfx.js / boardfx.js / uplink.js), but the base game under them still ran
its desktop self on a phone - every symbol clip at full size, five music cues decoded, 194 effects as 48 kHz stereo
floats, the burst canvas held for good at 2x layout size, board-sized layers animating on every spin.

PHONE (applied last by reskin_front.py, after front_pass.css) carries High Peaks 5670905's index.html changes over as
they are - the hunks that find their text here - then the parts that had to be written for this page (the stylesheet
block, the scene plate, the late pictures). Desktop is untouched: every change is behind window.MOBILE / html.mob.

    python tools/screamware/reskin_front.py          (then tools/screamware/qa/phone_mem.py, phone_play.py)
"""
import json, os


# ---------------------------------------------------------------- High Peaks 5670905, as it is
PHONE = [
    # (High Peaks 5670905, hunk 3)
    ('    const fit = board.getBoundingClientRect().width / board.offsetWidth || 1;\n    tileGeo = { k: Math.min(2, (window.devicePixelRatio || 1) * fit), W: board.offsetWidth, H: board.offsetHeight, at: [] };\n    for (let r = 0; r < REELS; r++) {',
     "    const fit = board.getBoundingClientRect().width / board.offsetWidth || 1;\n    // (phones: 2 device px per css px at most, as the board's own canvas - at 3 it was a 5.8 MB canvas of flat tiles)\n    const tdpr = window.MOBILE ? Math.min(2, window.devicePixelRatio || 1) : (window.devicePixelRatio || 1);\n    tileGeo = { k: Math.min(2, tdpr * fit), W: board.offsetWidth, H: board.offsetHeight, at: [] };\n    for (let r = 0; r < REELS; r++) {"),
    # (High Peaks 5670905, hunk 4)
    ('function wander(targets, frames, { seg = 6, rate = 8 } = {}) {\n  let t = 0;',
     'function wander(targets, frames, { seg = 6, rate = 8 } = {}) {\n  if (window.MOBILE) return;   // (phones: nothing wanders at idle - each wandering element is a layer of its own)\n  let t = 0;'),
    # (High Peaks 5670905, hunk 5)
    ("const SYM_HOLD_HEADROOM = 1.1;\n// the board's own names for the moments, and the clips that play. The Falcos symbols have idle / land / hit /",
     "const SYM_HOLD_HEADROOM = 1.1;\n// (phones) the win and exit clips' size against the desktop's: they play for under a second, swelling and flying apart\n// (zeqpz/falcos 51a0562 uses the same). All 36 held at this size are ~14 MB of textures; at full size ~38 MB.\nconst SYM_PHONE_CLIP = .6;\n// the board's own names for the moments, and the clips that play. The Falcos symbols have idle / land / hit /"),
    # (High Peaks 5670905, hunk 5)
    ('// sheet px per rig unit the biggest symbol needs at rest on this screen, times the headroom -> the density to load\nconst symDpr = () => Math.min(window.devicePixelRatio || 1, window.BoardGL && BoardGL.on ? BoardGL.MAX_RES : 99);\nfunction symWantDensity() {',
     '// sheet px per rig unit the biggest symbol needs at rest on this screen, times the headroom -> the density to load\nconst symDpr = () => Math.min(window.devicePixelRatio || 1, window.MOBILE ? 2 : 99, window.BoardGL && BoardGL.on ? BoardGL.MAX_RES : 99);\nfunction symWantDensity() {'),
    # (High Peaks 5670905, hunk 6)
    ('  const L = Math.max(screen.availWidth || 0, screen.availHeight || 0);\n  const grow = Math.max(1, Math.min(L / innerWidth, L / innerHeight) || 1);\n  const k = unit * (fit > 0 ? fit : 1) * dpr * grow * SYM_HOLD_HEADROOM / (parseInt(SYMF.density.slice(1), 10) / 10);',
     "  const L = Math.max(screen.availWidth || 0, screen.availHeight || 0);\n  const grow = window.MOBILE ? 1 : Math.max(1, Math.min(L / innerWidth, L / innerHeight) || 1);   // (a phone's window does not grow)\n  const k = unit * (fit > 0 ? fit : 1) * dpr * grow * SYM_HOLD_HEADROOM / (parseInt(SYMF.density.slice(1), 10) / 10);"),
    # (High Peaks 5670905, hunk 7)
    ('    // Multi with the headroom of their pop)\n    const url = `assets/sym/${SYMF.density}/${key}.webp`, k = SYM_HOLD.includes(clip) ? SYMF.k : Math.min(1, SYMF.k * SYM_HEADROOM / SYM_HOLD_HEADROOM);\n    s = { ok: false, ready: null, atlas: null };',
     '    // Multi with the headroom of their pop)\n    const url = `assets/sym/${SYMF.density}/${key}.webp`, k = SYM_HOLD.includes(clip) ? SYMF.k : Math.min(1, SYMF.k * SYM_HEADROOM / SYM_HOLD_HEADROOM) * (window.MOBILE ? SYM_PHONE_CLIP : 1);   // (phones: the win and exit clips smaller)\n    s = { ok: false, ready: null, atlas: null };'),
    # (High Peaks 5670905, hunk 9)
    ('  const w = board.offsetWidth + BURST_PAD * 2, h = board.offsetHeight + BURST_PAD * 2;\n  const dpr = Math.min(2, devicePixelRatio || 1);\n  burstDpr = dpr;',
     "  const w = board.offsetWidth + BURST_PAD * 2, h = board.offsetHeight + BURST_PAD * 2;\n  // (phones: at the density the screen shows it - under #app's scale of ~.37, 2 px per layout px was a 26 MB canvas\n  // for a board drawn ~1070 px across)\n  const fitK = window.MOBILE && board.offsetWidth ? board.getBoundingClientRect().width / board.offsetWidth : 1;\n  const dpr = Math.min(2, (devicePixelRatio || 1) * (fitK > 0 && fitK < 1 ? fitK : 1));\n  burstDpr = dpr;"),
    # (High Peaks 5670905, hunk 10)
    ('function warmBursts() {\n  if (REDUCED_MOTION) return;\n  const jobs = Object.keys(FLAT).flatMap(name => [1, 2, 3].map(upTo => [name, upTo]));',
     "function warmBursts() {\n  // (phones: none cut ahead - the tear is only what plays when a symbol's exit clip is not in yet, and cutting every\n  // symbol's kit held ~100 little canvases and all 18 flat pictures decoded; one is cut in ~15 ms when it is wanted)\n  if (REDUCED_MOTION || window.MOBILE) return;\n  const jobs = Object.keys(FLAT).flatMap(name => [1, 2, 3].map(upTo => [name, upTo]));"),
    # (High Peaks 5670905, hunk 11)
    ('function makeSmears() {\n  if (REDUCED_MOTION) return;\n  const names = Object.keys(FLAT), tries = {};',
     'function makeSmears() {\n  if (REDUCED_MOTION || window.MOBILE) return;   // (phones show no motion-blur smears: none are made)\n  const names = Object.keys(FLAT), tries = {};'),
    # (High Peaks 5670905, hunk 12)
    ("function burstMeasure(r, y, sym) {\n  if (REDUCED_MOTION || !shardLayer()) return null;\n  // the picture on the tile: a flat icon, or an animated symbol (its rig box is the icon's own",
     'function burstMeasure(r, y, sym) {\n  // (phones: the burst canvas is not made here - every win measures its cells, and with the exit clips in almost none\n  // tears: the canvas, 8 MB, was made at the first win and held for good. burstIcon makes it when one does.)\n  if (REDUCED_MOTION || !(window.MOBILE ? $("board") : shardLayer())) return null;\n  // the picture on the tile: a flat icon, or an animated symbol (its rig box is the icon\'s own'),
    # (High Peaks 5670905, hunk 13)
    ('function burstIcon(m) {\n  if (!m) return;\n  const { pic, name, img, c, drawW } = m, t = tempo(), now = performance.now();',
     'function burstIcon(m) {\n  if (!m || (window.MOBILE && !shardLayer())) return;\n  const { pic, name, img, c, drawW } = m, t = tempo(), now = performance.now();'),
    # (High Peaks 5670905, hunk 13)
    ('  const { pic, name, img, c, drawW } = m, t = tempo(), now = performance.now();\n  const kit = burstKit(name || "?", img), col = BURST_COLOUR[artOf(name)] || "#ffffff";\n  // it heats up while it strains (drawn from now on), and blows at the top of the strain',
     '  const { pic, name, img, c, drawW } = m, t = tempo(), now = performance.now();\n  const kit = burstKit(name || "?", img, window.MOBILE ? 1 : 3), col = BURST_COLOUR[artOf(name)] || "#ffffff";   // (phones: its one way of tearing)\n  // it heats up while it strains (drawn from now on), and blows at the top of the strain'),
    # (High Peaks 5670905, hunk 14)
    ('  if (bursts.length) burstRaf = requestAnimationFrame(burstStep);\n  else { burstRaf = 0; burstLast = 0; shardWipe(); }\n}',
     '  if (bursts.length) burstRaf = requestAnimationFrame(burstStep);\n  else {\n    burstRaf = 0; burstLast = 0; shardWipe();\n    if (window.MOBILE) { shardCanvas.width = 0; shardCanvas.height = 0; }   // (phones: not held between bursts - shardLayer sizes it again)\n  }\n}'),
    # (High Peaks 5670905, hunk 15)
    ('  if (!REDUCED_MOTION && bd._thud) bd._thud.cancel();\n  if (!REDUCED_MOTION) bd._thud = bd.animate([\n    { transform: "none", easing: ease },',
     '  if (!REDUCED_MOTION && bd._thud) bd._thud.cancel();\n  if (!REDUCED_MOTION && !window.MOBILE) bd._thud = bd.animate([   // (phones: the board is never animated whole - a 48 MB layer)\n    { transform: "none", easing: ease },'),
    # (High Peaks 5670905, hunk 16)
    ('    const els = [$("camfar"), $("camnear"), document.querySelector(".stage")];\n    if (els.some(e => !e)) return;\n    path = fn; t0 = performance.now(); dur = Math.max(1, ms);',
     '    const els = [$("camfar"), $("camnear"), document.querySelector(".stage")];\n    if (els.some(e => !e) || window.MOBILE) return;   // (phones: the camera holds still - moving it animates the stage and two window-sized layers, ~65 MB)\n    path = fn; t0 = performance.now(); dur = Math.max(1, ms);'),
    # (High Peaks 5670905, hunk 17)
    ('  fetch(OPUS_OK ? MUSIC[name].ogg : MUSIC[name].aac).then(r => r.ok ? r.arrayBuffer() : null).catch(() => null));\naudioLater.then(() => fetchMusic("base")).then(() => Object.keys(MUSIC).forEach(name => fetchMusic(name)));\nconst musicTrack = {};   // name -> Promise<{ buf, at } | null>; at: where the cue\'s first frame sits in buf, in seconds',
     '  fetch(OPUS_OK ? MUSIC[name].ogg : MUSIC[name].aac).then(r => r.ok ? r.arrayBuffer() : null).catch(() => null));\n// (phones, 2026-11-30; zeqpz/falcos 24d9831) The music is not decoded at all there: one <audio> element streams the cue\n// that is playing (MUSIC_STREAM, streamTo below - the sister games\' way, zeqpz/orleans and poweroutage, which pass on\n// Engine\'s iPhone 12). decodeAudioData holds a whole cue as float samples - the base loop alone is 28 MB at 48 kHz\n// stereo, 39 MB with the intro beside it, and more while it resamples - and every reload Engine reported on Falcos\n// came as a cue was being decoded. A phone only brings the cue files into the browser\'s cache, one after another;\n// nothing of them is held. ?musicstream=0 decodes the music as before (QA).\nconst MUSIC_STREAM = !!window.MOBILE && !/[?&]musicstream=0\\b/.test(location.search);\nif (MUSIC_STREAM) audioLater.then(() => Object.values(MUSIC).reduce((p, m) => p.then(() => fetch(OPUS_OK ? m.ogg : m.aac).then(r => r.blob()).catch(() => {})), Promise.resolve()));\nelse audioLater.then(() => fetchMusic("base")).then(() => Object.keys(MUSIC).forEach(name => fetchMusic(name)));\n// Decoded sound on a phone: every decoded sample is a 32-bit float at the context\'s rate, and High Peaks has 222\n// effects - 64 MB of them as 48 kHz stereo. A phone\'s context runs at 32 kHz (the sister games\' rate) and each effect\n// is kept in mono (monoOf: a plain copy, no second context), a third of that: 21 MB. At most two decode at once.\n// Desktop is untouched: decodeSnd is plain decodeAudioData there.\nconst AUDIO_RATE = window.MOBILE ? 32000 : 0;\nfunction monoOf(buf) {\n  if (!window.MOBILE || !buf || buf.numberOfChannels < 2 || !actx) return buf;\n  try {\n    const k = buf.numberOfChannels, out = actx.createBuffer(1, buf.length, buf.sampleRate), o = out.getChannelData(0);\n    for (let c = 0; c < k; c++) { const d = buf.getChannelData(c); for (let i = 0; i < d.length; i++) o[i] += d[i] / k; }\n    return out;\n  } catch (e) { return buf; }\n}\nlet sndBusy = 0;\nconst sndWaiting = [];\nfunction decodeSnd(bytes) {\n  if (!window.MOBILE) return actx.decodeAudioData(bytes);\n  const turn = sndBusy < 2 ? (sndBusy++, Promise.resolve()) : new Promise(r => sndWaiting.push(r));\n  const next = () => { const w = sndWaiting.shift(); if (w) w(); else sndBusy--; };\n  return turn.then(() => actx.decodeAudioData(bytes)).then(monoOf).then(b2 => { next(); return b2; }, e => { next(); throw e; });\n}\nconst musicTrack = {};   // name -> Promise<{ buf, at } | null>; at: where the cue\'s first frame sits in buf, in seconds'),
    # (High Peaks 5670905, hunk 17)
    ('  const m = MUSIC[name];\n  const fromOgg = () => fetchMusic(name).then(b => actx.decodeAudioData(b)).then(buf => ({ buf, at: 0 }));\n  const fromAac = () => (OPUS_OK ? fetch(m.aac).then(r => r.arrayBuffer()) : fetchMusic(name)).then(b => actx.decodeAudioData(b))\n    .then(buf => ({ buf, at: Math.max(0, (m.aacStart - Math.max(0, m.aacFrames - buf.duration * MUSIC_RATE)) / MUSIC_RATE) }));',
     '  const m = MUSIC[name];\n  const fromOgg = () => fetchMusic(name).then(b => decodeSnd(b)).then(buf => ({ buf, at: 0 }));\n  const fromAac = () => (OPUS_OK ? fetch(m.aac).then(r => r.arrayBuffer()) : fetchMusic(name)).then(b => decodeSnd(b))\n    .then(buf => ({ buf, at: Math.max(0, (m.aacStart - Math.max(0, m.aacFrames - buf.duration * MUSIC_RATE)) / MUSIC_RATE) }));'),
    # (High Peaks 5670905, hunk 18)
    ('// while the one before it plays (NEXT) or as it is asked for, and let go once it has faded out.\nconst MUSIC_KEEP = ["base", "intro"], MUSIC_NEXT = { intro: "bonus", bonus: "total" };\n// Fade the wanted cue up and every other one down, over `fade` seconds. Before the first touch it',
     '// while the one before it plays (NEXT) or as it is asked for, and let go once it has faded out.\nconst MUSIC_KEEP = window.MOBILE ? ["base"] : ["base", "intro"], MUSIC_NEXT = { intro: "bonus", bonus: "total" };\n// Fade the wanted cue up and every other one down, over `fade` seconds. Before the first touch it'),
    # (High Peaks 5670905, hunk 19)
    ('  if (!music.on || !actx) return;\n  const live = music.playing[name];',
     '  if (!music.on || !actx) return;\n  if (stream.el) { streamTo(name, fade); return; }   // (phones: streamed, never decoded)\n  const live = music.playing[name];'),
    # (High Peaks 5670905, hunk 20)
    ('}\n// the first touch opens the sound: the wanted loop fades up slowly under the game',
     '}\n// (MUSIC_STREAM) the one element the music streams through: made, wired into the music bus and first played in the\n// first touch (iOS lets an element play by itself after that), then handed each cue in turn - a short fade out and in\n// instead of an overlapping cross-fade, and a loop goes round by a seek (a seam of a few ms where it was sample-exact)\nconst stream = { el: null, g: null, name: null, swap: 0, loopStart: 0, len: 0, timer: 0, leaving: false, aac: /[?&]musicaac=1\\b/.test(location.search) };   // (?musicaac=1: the AAC copies, QA)\nfunction streamInit() {\n  if (stream.el || !actx) return !!stream.el;\n  try {\n    const el = new Audio();\n    el.preload = "auto";\n    const g = actx.createGain();\n    g.gain.value = 0;\n    g.connect(musicBus);\n    actx.createMediaElementSource(el).connect(g);\n    Object.assign(stream, { el, g });\n    document.addEventListener("visibilitychange", () => {\n      if (document.hidden) el.pause();\n      else if (stream.name && music.on) el.play().catch(() => {});\n    });\n    // The first touch\'s pointerdown is not a press the browser lets sound start from on a touch screen (that is the\n    // finger\'s lift, or the click): the element is asked again on each of those until it is playing.\n    const kick = () => { if (stream.name && music.on && el.paused && !el.ended && !document.hidden) el.play().catch(() => {}); if (actx && actx.state === "suspended") actx.resume().catch(() => {}); };\n    for (const t of ["pointerup", "touchend", "click", "keydown"]) addEventListener(t, kick, true);\n  } catch (e) { stream.el = null; return false; }   // (no media source node: the music is decoded as before)\n  return true;\n}\n// seconds into the playing cue\'s loop\nconst streamPos = () => {\n  const el = stream.el, p = el ? el.currentTime - stream.loopStart : 0;\n  return stream.len > 0 && p > 0 ? p % stream.len : 0;\n};\nfunction streamTo(name, fade) {\n  const m = MUSIC[name], el = stream.el, g = stream.g;\n  if (!m || (stream.name === name && !stream.leaving)) return;\n  const now = actx.currentTime, out = stream.name ? (m.head ? .08 : Math.min(.6, fade)) : 0;\n  if (stream.name && !stream.leaving) {\n    if (LOOP_RESUMES.includes(stream.name)) music.resume[stream.name] = streamPos();\n    g.gain.cancelScheduledValues(now); g.gain.setValueAtTime(g.gain.value, now); g.gain.linearRampToValueAtTime(0, now + out);\n  }\n  const token = ++stream.swap;\n  stream.leaving = true;\n  const swap = () => {\n    if (token !== stream.swap) return;\n    stream.name = name; stream.leaving = false;\n    stream.loopStart = 0; stream.len = m.frames / MUSIC_RATE;\n    g.gain.cancelScheduledValues(actx.currentTime); g.gain.setValueAtTime(0, actx.currentTime);\n    const aac = !OPUS_OK || stream.aac;\n    el.src = aac ? m.aac : m.ogg;\n    el.play().catch(() => {});   // (in the first touch this is the press that lets it play from now on)\n    // an Opus copy the element says it can play and then cannot (an older iOS): the AAC copy, from then on\n    el.onerror = () => { if (stream.aac || token !== stream.swap) return; stream.aac = true; stream.name = null; stream.swap++; streamTo(name, fade); };\n    const go = () => {\n      if (token !== stream.swap) return;\n      const R = MUSIC_RATE;\n      // the AAC copy carries the encoder\'s frames and a little of the loop\'s end in front of the cue (aacStart)\n      const at = aac && isFinite(el.duration) ? Math.max(0, (m.aacStart - Math.max(0, m.aacFrames - el.duration * R)) / R) : 0;\n      stream.loopStart = at + (m.headLen || 0) / R;\n      try { el.currentTime = m.head ? at : stream.loopStart + (music.resume[name] || 0); } catch (e) { /* plays from the top */ }\n      const t = actx.currentTime;\n      g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(m.level, t + (m.head ? .02 : fade));\n    };\n    if (el.readyState >= 1) go(); else el.addEventListener("loadedmetadata", go, { once: true });\n  };\n  if (out > 0) setTimeout(swap, out * 1000); else swap();\n  // round the loop: back by its length once it reaches its end (or the file does)\n  if (!stream.timer) stream.timer = setInterval(() => {\n    const e = stream.el;\n    if (!e || !stream.name || stream.leaving || stream.len <= 0 || (e.paused && !e.ended)) return;\n    const end = stream.loopStart + stream.len;\n    if (e.ended || e.currentTime >= end - .03) {\n      try { e.currentTime = stream.loopStart + Math.max(0, Math.min(stream.len - .1, e.currentTime - end)); } catch (x) {}\n      if (e.paused) e.play().catch(() => {});\n    }\n  }, 40);\n}\n// the first touch opens the sound: the wanted loop fades up slowly under the game'),
    # (High Peaks 5670905, hunk 20)
    ('  music.on = true;\n  musicTo(music.want, 2.5);',
     '  music.on = true;\n  if (MUSIC_STREAM) streamInit();\n  musicTo(music.want, 2.5);'),
    # (High Peaks 5670905, hunk 21)
    ('\nfunction audio() {',
     "\n// one effect decoded (one decode per file: the names sharing it share the buffer)\nfunction sfxDecodeOne(name) {\n  if (sfxDecoding[name]) return sfxDecoding[name];\n  if (!sfxRaw[name] || !actx) return Promise.resolve();\n  const url = SFX[name];\n  const dec = sfxDecodeByUrl[url] || (sfxDecodeByUrl[url] = sfxRaw[name].then(b => b && decodeSnd(b))\n    .catch(() => aacOf(url).then(b => b && decodeSnd(b))));   // an Opus copy that will not decode: the AAC\n  return (sfxDecoding[name] = dec\n    .then(buf => { if (buf) sfxBuf[name] = buf; if (window.MOBILE) { delete sfxRaw[name]; delete sfxRawByUrl[url]; } })   // (phones: the file's bytes are let go)\n    .catch(() => {}));   // a missing clip just means silence, never a broken round\n}\nfunction audio() {"),
    # (High Peaks 5670905, hunk 21)
    ('  if (!actx) {\n    actx = new Ctx();\n    // everything routes through one of two buses so the volume sliders (and mute) are a',
     '  if (!actx) {\n    if (AUDIO_RATE) { try { actx = new Ctx({ sampleRate: AUDIO_RATE }); } catch (e) { actx = null; } }   // (phones; an old webkitAudioContext takes no options)\n    if (!actx) actx = new Ctx();\n    // everything routes through one of two buses so the volume sliders (and mute) are a'),
    # (High Peaks 5670905, hunk 21)
    ('    applyVolumes();\n    for (const name of Object.keys(SFX)) {\n      const url = SFX[name];   // one decode per file: the names sharing it share the buffer\n      const dec = sfxDecodeByUrl[url] || (sfxDecodeByUrl[url] = sfxRaw[name].then(b => b && actx.decodeAudioData(b))\n        .catch(() => aacOf(url).then(b => b && actx.decodeAudioData(b))));   // an Opus copy that will not decode: the AAC\n      sfxDecoding[name] = dec\n        .then(buf => { if (buf) sfxBuf[name] = buf; })\n        .catch(() => {});   // a missing clip just means silence, never a broken round\n    }',
     "    applyVolumes();\n    const names = Object.keys(SFX);\n    if (!window.MOBILE) for (const name of names) sfxDecodeOne(name);\n    else {\n      // (phones) the loading screen's own clips now, the rest one at a time, a beat apart: each stereo decode is let\n      // go for its mono copy, and decoding all 222 at the first touch held every one of those at once. One asked for\n      // before its turn is decoded there and then (sfx).\n      for (const name of SFX_EARLY) sfxDecodeOne(name);\n      const rest = names.filter(name => !SFX_EARLY.includes(name));\n      const pump = () => {\n        const name = rest.shift();\n        if (!name) return;\n        const had = !!sfxDecoding[name];\n        sfxDecodeOne(name).then(() => setTimeout(pump, had ? 0 : 90));\n      };\n      pump();\n    }"),
    # (High Peaks 5670905, hunk 21)
    ('// browsers only allow audio once the player has interacted — first gesture opens the context\naddEventListener("pointerdown", () => { audio(); startMusic(); if (actx) loadTrack("intro"); }, { once: true });   // the intro is decoded ahead of the first bonus\n',
     '// browsers only allow audio once the player has interacted — first gesture opens the context\naddEventListener("pointerdown", () => { audio(); startMusic(); if (actx && !stream.el && !window.MOBILE) loadTrack("intro"); }, { once: true });   // the intro is decoded ahead of the first bonus\n'),
    # (High Peaks 5670905, hunk 22)
    ('    // the moment it has, as long as that is still the same beat, otherwise let it go\n    const at = performance.now(), pending = sfxDecoding[name];\n    if (pending) pending.then(() => { if (sfxBuf[name] && performance.now() - at < 600) sfx(name, rate, o); });',
     '    // the moment it has, as long as that is still the same beat, otherwise let it go\n    const at = performance.now(), pending = sfxDecoding[name] || (window.MOBILE ? sfxDecodeOne(name) : null);   // (phones: not its turn yet - decoded now)\n    if (pending) pending.then(() => { if (sfxBuf[name] && performance.now() - at < 600) sfx(name, rate, o); });'),
    # (High Peaks 5670905, hunk 23)
    ('  if (vol.sfx <= 0) return () => {};\n  const ctx = audio();\n  if (!ctx || !sfxBuf[name]) return () => {};\n  const level = SFX_VOL[name] ?? .4;',
     '  if (vol.sfx <= 0) return () => {};\n  const ctx = audio();\n  if (ctx && !sfxBuf[name] && window.MOBILE) sfxDecodeOne(name);   // (phones: not its turn yet - decoded now, there the next time)\n  if (!ctx || !sfxBuf[name]) return () => {};\n  const level = SFX_VOL[name] ?? .4;'),
    # (High Peaks 5670905, hunk 24)
    ("  if (vol.sfx <= 0) return () => {};\n  const ctx = audio();\n  if (!ctx || !sfxBuf[name]) return () => {};\n  const level = (SFX_VOL[name] ?? .4) * gainMul;   // this clip's own level, not the player's mix",
     "  if (vol.sfx <= 0) return () => {};\n  const ctx = audio();\n  if (ctx && !sfxBuf[name] && window.MOBILE) sfxDecodeOne(name);   // (phones: not its turn yet - decoded now, there the next time)\n  if (!ctx || !sfxBuf[name]) return () => {};\n  const level = (SFX_VOL[name] ?? .4) * gainMul;   // this clip's own level, not the player's mix"),
    # (High Peaks 5670905, hunk 25)
    ('}\nsetTimeout(() => { fxSheet("winburst").catch(() => {}); }, 3000);\n// The Lighter\'s area goes up: the simple fire - a glow over exactly the cells burning (the area\'s own shape, 2x3 or',
     '}\n// (phones never show it - html.mob .twburst is hidden - and a sheet that size is tens of MB decoded, held from 3 s in)\nif (!window.MOBILE) setTimeout(() => { fxSheet("winburst").catch(() => {}); }, 3000);\n// The Lighter\'s area goes up: the simple fire - a glow over exactly the cells burning (the area\'s own shape, 2x3 or'),
    # (High Peaks 5670905, hunk 28)
    ('  for (let i = heldPics.length - 1; i >= 0; i--) if (gone(heldPics[i])) heldPics.splice(i, 1);\n}',
     '  for (let i = heldPics.length - 1; i >= 0; i--) if (gone(heldPics[i])) heldPics.splice(i, 1);\n  // (phones: the big pictures are not held once the game is in - what is on screen holds itself. The numerals and\n  // the win lettering stay held: they are small - 5 MB all told - and made afresh for every figure that counts, so\n  // with nothing holding them one bonus asked the server for a digit ~900 times wherever answers are not cached.)\n  if (window.MOBILE) { const keep = heldPics.filter(i => /assets\\/(num|letters)\\//.test(i.src)); heldPics.length = 0; heldPics.push(...keep); }\n}'),
    # (High Peaks 5670905, hunk 29)
    ('  // 2026-11-10: "remove all the things falling behind it")\n  spriteFx(wrap, "winburst", { cls: "twburst", before: wrap.querySelector(".twin"), fadeIn: 120, fadeOut: 380 });\n  const twin = wrap.querySelector(".twin"), flash = wrap.querySelector(".twflash");',
     '  // 2026-11-10: "remove all the things falling behind it")\n  if (!window.MOBILE) spriteFx(wrap, "winburst", { cls: "twburst", before: wrap.querySelector(".twin"), fadeIn: 120, fadeOut: 380 });\n  const twin = wrap.querySelector(".twin"), flash = wrap.querySelector(".twflash");'),
    # (High Peaks 5670905, hunk 30)
    ('  bar.classList.remove("away");\n  bar.classList.add("back");',
     '  bar.classList.remove("away");\n  // (phones: it cuts back. Its pop is off there - html.mob - so no animationend would ever take .back off again, and\n  // .back carries pointer-events: none: the whole bar would stop taking a touch after the first win screen)\n  if (window.MOBILE) return;\n  bar.classList.add("back");'),
    # (High Peaks 5670905, hunk 31)
    ('  if (el.hidden) return;\n  if (REDUCED_MOTION || document.hidden) { el.hidden = true; return; }\n  el.classList.add("leaving"); el.inert = true;   // first, so it is never drawn as gone in between',
     '  if (el.hidden) return;\n  // (phones: a menu cuts out - its exit animated the whole panel, a layer at its layout size x 9 under the scaled page)\n  if (REDUCED_MOTION || document.hidden || window.MOBILE) { el.hidden = true; return; }\n  el.classList.add("leaving"); el.inert = true;   // first, so it is never drawn as gone in between'),
]

# ---------------------------------------------------------------- written for this page
PHONE += [
    # the bonus scene's plate: on a phone the city plate under it is not drawn meanwhile, and the bonus plate is let go
    # once the city is back (each is a decoded picture the size of the wall) - High Peaks 5670905's Scene hunk, for
    # SCREAMWARE's own Scene.to
    ('    if (p) { a.style.setProperty("--alt", `url("${p.url}")`); a.classList.add("on"); }\n'
     '    else a.classList.remove("on");\n',
     '    if (p) { a.style.setProperty("--alt", `url("${p.url}")`); a.classList.add("on"); }\n'
     '    else a.classList.remove("on");\n'
     '    if (window.MOBILE) {   // (phones: the city plate is not held under a bonus plate, the bonus plate not after it)\n'
     '      $("bgwall").classList.toggle("altup", !!p);\n'
     '      if (!p) a.style.removeProperty("--alt");\n'
     '    }\n'),
    # the pictures that wait until the game is up: on a phone brought into the browser's cache one at a time and not
    # held (a held picture keeps its decoded pixels once it has been on screen: the win screens, the buy menu, every
    # bonus scene) - High Peaks 5670905's preloadLater hunk
    ('function preloadLater() {\n  for (const u of assetUrls().filter(u => LATER_PIC.test(u))) {\n',
     'function preloadLater() {\n'
     '  // (phones: brought into the browser\'s cache one at a time and not held - a held picture keeps its decoded pixels\n'
     '  // once it has been on screen, and these are the win screens, the buy menu and every bonus scene)\n'
     '  if (window.MOBILE) { assetUrls().filter(u => LATER_PIC.test(u)).reduce((p, u) => p.then(() => fetch(u).then(r => r.blob()).catch(() => {})), Promise.resolve()); return; }\n'
     '  for (const u of assetUrls().filter(u => LATER_PIC.test(u))) {\n'),
]

# the Bonus panel's pictures: a phone's cards draw the phone copies (tools/screamware/phone_art.py -> assets/m/menu/,
# each >= 10% over the most a phone draws it): 18.6 MB decoded on the panel -> 6.8. The logos' full copies stay for the
# bonus intro, the mode splash and DATA DUMP's summary, which draw them big.
PHONE += [
    ('    `<img class="bcart" src="assets/menu/${o.art}.webp" alt="" draggable="false">` +\n'
     '    `<div class="bcbody"><img class="bclogo" src="assets/menu/${o.logo}.webp" alt="${T(o.title)}" draggable="false">` +\n',
     '    `<img class="bcart" src="assets/${window.MOBILE ? "m/" : ""}menu/${o.art}.webp" alt="" draggable="false">` +   // (phones: assets/m/, phone_art.py)\n'
     '    `<div class="bcbody"><img class="bclogo" src="assets/${window.MOBILE ? "m/" : ""}menu/${o.logo}.webp" alt="${T(o.title)}" draggable="false">` +\n'),
    ('  for (const n of ["chance", "fillup", "premium", "nitro", "midnight"]) urls.add("assets/menu/" + n + ".webp");\n',
     '  for (const n of ["chance", "fillup", "premium", "nitro", "midnight"]) urls.add("assets/" + (window.MOBILE ? "m/" : "") + "menu/" + n + ".webp");\n'
     '  if (window.MOBILE) for (const n of ["logo_fillup", "logo_premium_zombie", "logo_midnight", "logo_nitro", "logo_chance"]) urls.add("assets/m/menu/" + n + ".webp");   // (the cards\' logos on a phone)\n'),
    ('const LATER_PIC = /assets\\/(menu\\/|fillup\\/|',
     'const LATER_PIC = /assets\\/(menu\\/|m\\/menu\\/|fillup\\/|'),
]

# the reel static's noise tile: the stylesheet names it (front_pass.css .bfx-static), so the preloader fetched and held it
# on a phone too, where the static never runs (boardfx.js staticOn). phone_play.py's desktop-only check caught it.
PHONE += [
    ('  return [...new Set([...urls].map(u => /(bonus_wall|scene\\/plate_\\w+?)\\.webp$/.test(u) && !/_m\\.webp$/.test(u) ? plateUrl(u) : u))];\n',
     '  if (window.MOBILE) urls.delete("assets/fx/noise.webp");   // (phones: no reel static, boardfx.js)\n'
     '  return [...new Set([...urls].map(u => /(bonus_wall|scene\\/plate_\\w+?)\\.webp$/.test(u) && !/_m\\.webp$/.test(u) ? plateUrl(u) : u))];\n'),
]

# the board's frame as its pieces (tools/screamware/phone_frame.py -> assets/m/frame/), Engine's iPhone 12, 2026-12-06:
# "the game still crashes after a few spins ... usually due to the device running out of memory". The frame is one
# <img> the size of the board over the board's WebGL canvas, so WebKit gives it a layer of its own, backed at its
# LAYOUT box x DPR^2 x 4 - under #app's transform: scale(~.35) that is the unscaled board, ~43 MB, for a picture whose
# middle is clear. On a phone it is its four bands and the bits that hang into the opening, each an <img> of its own
# box (~39% of the frame's area); #paintframe stays as the frame's box, drawing nothing (the notices read it).
# Power Outage's review-3 fix (its four .fbar bars), for this frame and both of its shapes.
_FR = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                  "frontend", "assets", "m", "frame", "frame.json")))
_FR_KEYS = {k[len("frame_"):]: list(v["pieces"]) for k, v in _FR.items()}
PHONE += [
    ('<img id="framelogo" src="assets/logo.webp" alt="SCREAMWARE" draggable="false"></div>\n',
     '<img id="framelogo" src="assets/logo.webp" alt="SCREAMWARE" draggable="false"></div>\n'
     '    <script>\n'
     '    // (phones: the frame as its pieces, tools/screamware/phone_frame.py - one picture the size of the board over the\n'
     '    // board\'s canvas was a ~43 MB layer on an iPhone; #paintframe stays as the frame\'s box, drawing nothing)\n'
     '    if (window.MOBILE) (() => {\n'
     '      const f = document.getElementById("paintframe"), pic = f && f.closest("picture");\n'
     '      if (!pic) return;\n'
     '      const d = document.createElement("div");\n'
     '      d.id = "paintframe"; d.setAttribute("aria-hidden", "true");\n'
     '      pic.replaceWith(d);\n'
     '      // every browser on an iPhone or iPad is WebKit, which backs a layer at its own layout size (html.wkfit: the\n'
     '      // pieces and the logo laid out at the size they show, scaled back up - the stylesheet\'s phone block)\n'
     '      const ua = navigator.userAgent || "";\n'
     '      document.documentElement.classList.toggle("wkfit", /iP(hone|od|ad)/.test(ua) || (/Macintosh/.test(ua) && (navigator.maxTouchPoints || 0) > 1));\n'
     '      const P = ' + json.dumps(_FR_KEYS, separators=(",", ":")) + ';\n'
     '      const mq = matchMedia("(orientation: landscape) and (min-aspect-ratio: 4/3)");   // (the <picture>\'s own switch)\n'
     '      const put = () => {\n'
     '        const set = mq.matches ? "wide" : "sq";\n'
     '        for (const e of d.parentNode.querySelectorAll(":scope > .fpiece")) e.remove();\n'
     '        for (const k of P[set]) {\n'
     '          const i = document.createElement("img");\n'
     '          i.className = "fpiece fp-" + set + "-" + k; i.alt = ""; i.draggable = false; i.setAttribute("aria-hidden", "true");\n'
     '          i.src = "assets/m/frame/frame_" + set + "_" + k + ".webp";\n'
     '          d.before(i);\n'
     '        }\n'
     '      };\n'
     '      put();\n'
     '      if (mq.addEventListener) mq.addEventListener("change", put); else if (mq.addListener) mq.addListener(put);\n'
     '    })();\n'
     '    </script>\n'),
]


def _frame_css():
    out = ["  /* the board's frame as its pieces (front_phone.py, phone_frame.py): each where it lies on the frame, which fills\n"
           "     the board's box; the frame's own box draws nothing.\n"
           "     On an iPhone (html.wkfit) each piece, and the logo, is laid out at the size it shows (--pf: #app's scale) and\n"
           "     scaled back up by a transform of its own: WebKit backs a layer at its own layout box x DPR^2, so over the\n"
           "     board's canvas a piece laid out at the board's unscaled size cost ~1/fit^2 (~8x) the pixels it shows. Same\n"
           "     place, same size. (Chrome draws a layer at the scale it shows already, and drew these a touch softer.) */",
           "  html.mob .fpiece { position: absolute; z-index: 3; display: block; pointer-events: none; user-select: none; -webkit-user-select: none; }",
           "  html.mob div#paintframe { visibility: hidden; }",
           "  html.mob.wkfit { --pf: var(--fit, 1); }",
           "  html.mob.wkfit .fpiece, html.mob.wkfit #framelogo { transform-origin: 0 0; transform: scale(calc(1 / var(--pf, 1))); }",
           "  html.mob.wkfit #framelogo { width: calc(var(--sg-w) * 100% * var(--pf, 1)); height: calc(var(--sg-h) * 100% * var(--pf, 1)); }"]
    for name, v in _FR.items():
        set_ = name[len("frame_"):]
        for k, (l, t, w, h) in v["pieces"].items():
            out.append(f"  html.mob .fpiece.fp-{set_}-{k} {{ left: {l * 100:.4f}%; top: {t * 100:.4f}%; "
                       f"width: calc({w * 100:.4f}% * var(--pf, 1)); height: calc({h * 100:.4f}% * var(--pf, 1)); }}")
    return "\n".join(out) + "\n"


# appended to the stylesheet after front_pass.css: High Peaks 5670905's block, less what this page has not got (the
# sign patches), plus SCREAMWARE's own pieces (PHONE_CSS_OWN below)
PHONE_CSS = r'''
  /* ---------- the phone tier (window.MOBILE, html.mob): Engine's iPhone 12 crashed at a play and on re-entry,
     2026-12-05 (High Peaks 5670905, after zeqpz/falcos 51a0562 .. 24d9831 and zeqpz/poweroutage's review 3) ----------
     WebKit backs every composited layer at its LAYOUT size x DPR^2, and #app is scaled to ~.37 on a phone: one element
     the size of the board that animates, leans or blends is ~48 MB there. So on a phone nothing the size of the screen
     is a layer of its own. */
  /* no filters, backdrop blurs or blend modes anywhere (each is a software-painted or blended layer on iOS) */
  html.mob *, html.mob *::before, html.mob *::after { filter: none !important; -webkit-backdrop-filter: none !important; backdrop-filter: none !important; mix-blend-mode: normal !important; }
  /* the scenery is absolute, not fixed (WebKit composites a fixed element as a layer of its own; the page never
     scrolls, so it is the same place), flat and still */
  html.mob .camlayer, html.mob #bgwall { position: absolute; }
  html.mob .stage, html.mob #bgwall { transform: none !important; animation: none !important; }
  html.mob .stage { transition: none !important; }
  html.mob .glassfx { display: none !important; }
  /* the board never animates as a whole (its pop, lean-in and thud were each a board-sized layer, with layers for all
     that lies over it); nor does its glow ring */
  html.mob #board, html.mob .board, html.mob .board.pop, html.mob .board.zoomin { animation: none !important; transition: none !important; scale: 1 !important; }
  html.mob .board::after, html.mob .board.pop::after { animation: none !important; }
  html.mob .frameglow, html.mob .board.flash .frameglow { animation: none !important; display: none !important; }
  html.mob .smear { display: none !important; }
  /* the banner, the rail and the free-spins counter cut in and out (the page's own timers take them off) */
  html.mob .banner.show, html.mob .banner.show.out { animation: none !important; }
  html.mob .banner.show.out, html.mob #fsCard.leaving { visibility: hidden; }
  html.mob .rail { transition: none !important; }
  html.mob #fsCard.on, html.mob #fsCard.leaving { animation: none !important; }
  /* the bonus scenes hold still and cut in: the plate off the page once the city is back, the city plate under it not
     drawn meanwhile */
  html.mob #bgalt { transition: none !important; }
  html.mob #bgalt:not(.on) { display: none !important; }
  html.mob #bgwall.altup { background-image: none !important; }
  html.mob #bgalt .zclouds { display: none !important; }
  /* the win screens: no burst sprite sheet (never fetched on a phone), no screen-sized flash, no fade of the whole screen */
  html.mob .fxsprite.twburst, html.mob .twflash { display: none !important; }
  html.mob .totalwin { transition: none !important; }
  /* the Bonus panel and the bar's pop-ups cut in and hold still, on a near-black of their own (no blur behind them) */
  html.mob .bonuspop, html.mob .bonuspop.fit { animation: none !important; }
  html.mob #bonusWrap .bshop, html.mob .hudpop { background: rgba(10, 10, 12, .93); }
  html.mob #bonusWrap, html.mob #infoWrap, html.mob #infoWrap .infopanel, html.mob .hudpop { animation: none !important; }
  html.mob #bonusWrap .bssnow { display: none !important; }
  html.mob #bonusWrap .bc .bcart { animation: none !important; transition: none !important; will-change: auto !important; }
  html.mob #bonusWrap .bclogo, html.mob #bonusWrap .bc .bcbtn { animation: none !important; }
  /* the bar cuts out of a win screen's way and back (hudBack never leaves .back on a phone) */
  html.mob .bottom, html.mob .bottom.back, html.mob .bottom.away { animation: none !important; transition: none !important; }
  html.mob .bottom.away { visibility: hidden; }
  html.mob #jpBar .jp::after { animation: none !important; }
  html.mob .bonusbtn, html.mob .bonusbtn::before, html.mob .bonusbtn::after, html.mob #bonusBtn, html.mob #bonusBtn::before, html.mob #bonusBtn::after, html.mob .bonusbtn .bglow { animation: none !important; }
  /* the opening screens cut instead of fading over one another, and a screen's pictures are not painted while another
     screen covers it */
  html.mob .intro .intrograin { display: none !important; }
  html.mob .intro, html.mob .features, html.mob body.features-fade #app { transition: none !important; }
  html.mob .features:not(.up) { visibility: hidden; }
  html.mob body.features-up #app, html.mob body:has(> #intro:not(.gone)) #app { visibility: hidden; }
  html.mob .fbox, html.mob .features .fcont .ftxt { transform: none !important; }
  html.mob .fbox, html.mob .fbox::after, html.mob .fbox .ficon::before, html.mob .fbox .ficon img, html.mob .fbox .fjp { animation: none !important; }
  html.mob .bonusintro, html.mob .bonusintro .wall, html.mob .bonusintro .inner { transition: none !important; }
  html.mob .bonusintro .inner { transform: none !important; }
  /* (SCREAMWARE) a lit jackpot plaque's glow is a filter marked !important in the base page, and .jp.lit outranks the
     blanket rule above: on a phone it is the plain plaque, lit by its scale alone */
  html.mob #jpBar .jp.lit, html.mob .jp.lit { filter: none !important; }
  /* (SCREAMWARE, 2026-12-06) DATA DUMP's summary over the board cuts in and out: its fade and swell were a layer the
     size of the board (~22 MB on an iPhone) and its logo's slam another ~9 (fillSummary takes it off on a timer) */
  html.mob .fillsum, html.mob .fillsum.out, html.mob .fillsum .fslogo { animation: none !important; }
'''
PHONE_CSS += _frame_css()

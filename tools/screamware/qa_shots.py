"""SCREAMWARE QA: moments of the real game, photographed in headless Chrome while they play (the stdlib DevTools
driver Documents/workflow/tools/cdp.py, imported read-only). The mock RGS must be running on :8855.

    python tools/screamware/qa_shots.py OUT_DIR SCENARIO [WxH] [device]

Scenarios
  intro       the three intro cards (before CLICK TO PLAY)
  scene       the game at rest (the scene, the frame, the jackpot windows)
  menu        the Bonus Buy menu open
  rules       the game information page
  win         a board of win amounts and the total win screen's numerals
  beam        the Upload Tower's beam fires in a column (index.html pumpShow), x16
  beammax     the same, MAX
  popups      GlitchFX on its own: a burst, a cascade of pop-ups, both wipes
  scenes      every scene in turn (Scene.to): normal, zombie, midnight, nitro, fillup
  spins N     N base spins, a shot after each
  buy MODE    buy a bonus (fillup | premium | midnight) or switch a special spin on (chance | nitro): a shot a second
  replayID    a real book played back (base mode), e.g. replay1005 (the jackpot round)
  bigwin      the total win screen at 120x the bet (every tier's title, the pop-ups)

  Board FX (frontend/boardfx.js), slowed FX_SLOW times (BoardFX.qaSlow + DevTools' animation playback rate) so a
  shot - about a second to take - lands mid-effect; each ends with the effects run at full speed and the particle
  canvas read back once they are over (BoardFX.census: "left" must be 0, "dom" 0):
  fx_cluster  two clusters paid through the real handler (handlers.winInfo): sound effects, rings, splats, shake, sweep
  fx_tumble   a tumble through handlers.tumbleBoard: speed lines over the falling tiles, dust, the settle
  fx_mult     multipliers going up on six cells (setMult): the badges glitch, pixels fly
  fx_scatter  two scatters landing (their CRT flash) and the static over the reels still to land
  fx_bomb     the Glitch Bomb's blast (fireBox + BoardFX.bomb)
  fx_keys     a DEL key and a gold ALL key through handlers.featureFire: the typed command, the wipe
  fx_beam     the Upload Tower's beam with its sparks (pumpShow)
  fx_bigwin   the win screen's tiers: sunburst, confetti, tear (totalWinScreen at 120x)
  fx_tear     the page tear (the bonus intro's transition) on its own
  fx_trigger  the scatters' shout as a bonus triggers
  fx_wipe     every effect at once at full speed, then the canvas read back (pass a WxH and device as usual)

Each writes OUT_DIR/<scenario>_<WxH>_<n>.png and prints the page's console errors and failed requests.
device: desktop (default) or mobile (the phone tier: ?device=mobile).
"""
import json, os, sys, time

CDP_DIR = os.path.join(os.path.expanduser("~"), "Documents", "workflow", "tools")
BASE = "http://localhost:8855"
ENTER = "(() => { const el = document.querySelector('.fhit') || document.elementFromPoint(innerWidth / 2, innerHeight * .83); el && el.click(); return true; })()"
PUMP = ("(() => {{ window.__ps = 0; const R = {reel}, M = {mult}; if (!state.grid || !state.grid.length) state.grid = emptyGrid(); pumpShow({{ reel: R, row: 3, grade: '{grade}', mult: M, "
        "cells: M ? [1, 2, 3, 4, 5].map(row => ({{ reel: R, row, from: 1, to: M }})) : [], burned: [1, 2, 4, 5].map(row => ({{ reel: R, row }})) }})"
        ".then(r => {{ window.__ps = 1; setTimeout(() => {{ r.dial.remove(); r.glow.remove(); }}, 1500); }}).catch(e => {{ window.__ps = String(e && e.stack || e); }}); return true; }})()")
ERRS = "window.__errs = window.__errs || []; addEventListener('error', e => window.__errs.push(String(e.message)));"


FX_SLOW = 6
P = "const P = (r, y) => ({ reel: r, row: y + 1 });"
FX = {
    "fx_cluster": ("handlers.winInfo({ wins: [{ symbol: 'H2', positions: [P(1,1),P(2,1),P(2,2),P(3,2),P(3,3),P(4,3),P(2,3),P(1,2),P(4,2),P(3,1),P(1,3),P(4,1)], win: 2400, meta: { multiplier: 1 } },"
                   " { symbol: 'L1', positions: [P(5,3),P(6,3),P(5,4),P(6,4),P(4,4)], win: 60, meta: { multiplier: 1 } }] });",
                   (.0, .3, .5, .7, .9, 1.4, 1.6, 2.2, 2.6)),
    # (the tumble's own timers run at full speed, so its slowed fall would be cut short: the real handler is run first
    #  at full speed with the speed lines counted in the page - TUMBLE_REAL - and a fall staged through the same setDrop
    #  is photographed slowed)
    "fx_tumble": ("for (const [r, y] of [[1,0],[1,1],[1,2],[2,0],[2,1],[3,0],[3,1],[3,2],[4,0]]) { const c = cellEls[r][y], f = (3 - y) * CELL_STEP + CELL_STEP;"
                  " c.classList.remove('tdrop'); restyle(c); const time = setDrop(c, f, 1); c.classList.add('tdrop'); setTimeout(() => BoardFX.dust(r, y), 500 * time * DROP_CONTACT * 6);"
                  " setTimeout(() => { c.classList.remove('tdrop', 'spd'); }, 500 * time * 6 + 200); } setTimeout(() => BoardFX.settle(), 2600);",
                  (.0, .25, .25, .5, .6, 1.0)),
    "fx_mult": ("if (!state.grid || !state.grid.length) state.grid = emptyGrid(); [[1,1,2],[2,1,4],[3,2,8],[4,2,32],[5,3,128],[2,4,512]].forEach(([r, y, v], i) => setTimeout(() => setMult(r, y, v), i * 90));",
                (.15, .1, .1, .3)),
    "fx_scatter": ("BoardFX.scatter(1, 2, 'BS'); setTimeout(() => BoardFX.scatter(3, 0, 'DS'), 400); [4, 5, 6].forEach(r => BoardFX.staticOn(reelEls[r])); setTimeout(() => [4, 5, 6].forEach(r => BoardFX.staticOff(reelEls[r])), 9000);",
                   (.0, .3, .6, 1.2, 2.5)),
    "fx_bomb": ("const cells = []; for (let r = 2; r <= 4; r++) for (let y = 1; y <= 3; y++) cells.push([r, y]); fireBox(cells); BoardFX.bomb(cells, [3, 2]);",
                (.0, .2, .4, .6, 1.0, 1.6)),
    "fx_keys": ("if (!state.grid || !state.grid.length) state.grid = emptyGrid(); const t = shownSym[0][0].name; const hits = []; for (let r = 0; r < 7; r++) for (let y = 0; y < 5; y++) if (shownSym[r][y].name === t) hits.push(P(r, y));"
                " handlers.featureFire({ kind: 'scratch', reel: 3, row: 3, target: t, cells: hits.map(p => ({ ...p, from: 1, to: 2 })), burned: hits }).then(() => window.__k1 = 1);",
                (.3, .6, 1.0, 1.6, 2.4, 3.4, 4.6)),
    "fx_beam": (None, (.05, .3, .45, .6, .9, 1.5)),
    "fx_bigwin": ("totalWinScreen(120 * bet(), { total: false });", (.6, .9, 1.2, 1.6, 2.4, 3.0, 4.0, 5.0)),
    "fx_tear": ("BoardFX.pageTear('#1FC8FF', 'MEANWHILE...', 700);", (.0, .25, .5, .9)),
    "fx_trigger": ("BoardFX.trigger([[1, 1], [4, 3], [6, 0]], 'BS');", (.0, .3, .6, 1.0)),
}
TUMBLE_REAL = ("(async () => { " + P + " let most = 0, on = true; const look = () => { most = Math.max(most, document.querySelectorAll('.cell.tdrop.spd').length); if (on) requestAnimationFrame(look); }; look();"
               " await handlers.tumbleBoard({ explodingSymbols: [1,2,3].flatMap(r => [1,2,3].map(y => P(r, y))), newSymbols: Array.from({ length: 7 }, () => [{ name: 'L2' }, { name: 'H1' }, { name: 'L3' }, { name: 'H4' }, { name: 'L5' }, { name: 'H3' }]) });"
               " on = false; return most; })()")
ALL = ("(() => { " + P + " if (!state.grid || !state.grid.length) state.grid = emptyGrid();"
       " BoardFX.cluster([[1,1],[2,1],[2,2],[3,2],[3,3],[4,3],[2,3],[1,2]], 'H1', 8, 12); BoardFX.cluster([[5,3],[6,3],[5,4],[6,4],[4,4]], 'L5', 5, .5);"
       " const c = []; for (let r = 2; r <= 4; r++) for (let y = 1; y <= 3; y++) c.push([r, y]); BoardFX.bomb(c, [3, 2]);"
       " for (let r = 0; r < 7; r++) for (let y = 0; y < 5; y++) BoardFX.dust(r, y, y % 2);"
       " [[1,1,2],[2,1,4],[3,2,8]].forEach(([r, y, v]) => setMult(r, y, v)); BoardFX.scatter(0, 4, 'BS'); BoardFX.trigger([[1,1],[5,2]], 'DS');"
       " const box = cellsBox([[3,0],[3,4]]); BoardFX.beam({ x: box.x, y: box.y, w: box.w, h: box.h }, 520, true); BoardFX.staticOn(reelEls[6]);"
       " setTimeout(() => BoardFX.staticOff(reelEls[6]), 700); BoardFX.command([3, 2], ['DEL *.SCREAMER'], 4, false); return 1; })()")


def fx(b, scen, shot):
    """the board FX scenarios (see the docstring)"""
    import time as _t
    if scen != "fx_wipe":
        b.ws.call("Animation.enable")
        b.ws.call("Animation.setPlaybackRate", playbackRate=1 / FX_SLOW)
        b.js(f"BoardFX.qaSlow({FX_SLOW}); true")
        code, waits = FX[scen]
        if scen == "fx_tumble":
            b.ws.call("Animation.setPlaybackRate", playbackRate=1)
            b.js(f"BoardFX.qaSlow(1); true")
            print("real tumble, most tiles with speed lines at once:", b.js(TUMBLE_REAL))
            b.ws.call("Animation.setPlaybackRate", playbackRate=1 / FX_SLOW)
            b.js(f"BoardFX.qaSlow({FX_SLOW}); true")
        if scen == "fx_beam":
            b.js(PUMP.format(reel=3, grade="plus", mult=16))
        else:
            b.js("(() => { " + P + " " + code + " return 1; })()")
        for w in waits:
            _t.sleep(w)
            shot()
        b.js("BoardFX.qaSlow(1); true")
        b.ws.call("Animation.setPlaybackRate", playbackRate=1)
    else:
        b.js(ALL)
        _t.sleep(.25)
        shot("mid")
    # every effect over: nothing may be left on the canvas or in the page
    b.wait("(() => { const c = BoardFX.census(); return !c.running && !c.items && !c.particles && !c.dom; })()", 40)
    _t.sleep(.4)
    print("census:", json.dumps(b.js("BoardFX.census()")))


def main():
    out, scen = sys.argv[1], sys.argv[2]
    rest = sys.argv[3:]
    arg = rest.pop(0) if rest and "x" not in rest[0] and rest[0] not in ("desktop", "mobile") else ""
    size = rest.pop(0) if rest and "x" in rest[0] else "1600x900"
    device = rest.pop(0) if rest else "desktop"
    w, h = (int(v) for v in size.split("x"))
    sys.path.insert(0, CDP_DIR)
    import cdp
    os.makedirs(out, exist_ok=True)
    b = cdp.Browser(w, h)
    n = [0]
    tag = f"{scen}{arg}_{size}" + ("_m" if device == "mobile" else "")

    def shot(label=""):
        p = os.path.join(out, f"{tag}_{n[0]}{('_' + label) if label else ''}.png"); n[0] += 1
        b.shot(p)
        return p
    try:
        url = f"{BASE}/index.html?sessionID=qa{int(time.time()) % 100000}&rgs_url={BASE}&lang=en&device={device}"
        if scen.startswith("replay"):
            url = f"{BASE}/index.html?replay=true&game=highpeaks&version=1&mode=base&event={scen[6:]}&amount=1000000&rgs_url={BASE}&lang=en&device={device}"
        b.open(url, settle=1.0)
        b.js(ERRS)
        if not b.wait("typeof state !== 'undefined' && !!document.querySelector('.cell')", 60):
            raise RuntimeError("the game never came up")
        if scen.startswith("replay"):
            time.sleep(2.5)
            b.js("(() => { const p = [...document.querySelectorAll('button')].find(x => /^play$/i.test(x.textContent.trim())); p && p.click(); return !!p; })()")
            for _ in range(int(arg or 26)):
                time.sleep(.7)
                shot()
        else:
            # the SMUKIEZ ident holds while the game loads; then the three cards are dealt and wait for a click
            b.wait("(() => { const i = document.getElementById('intro'), f = document.querySelector('.fhit'); return (!i || i.classList.contains('gone')) && !!(f && f.getBoundingClientRect().width > 0); })()", 90)
            time.sleep(2.4)
            if scen == "intro":
                shot()
            for _ in range(8):
                b.js(ENTER)
                if b.wait("!document.body.classList.contains('features-up')", 3):
                    break
            time.sleep(2.4)
        if scen == "scene":
            shot()
            print("layout:", json.dumps(b.js(
                "(() => { const r = e => { if (!e) return null; const q = e.getBoundingClientRect(); return [q.left, q.top, q.width, q.height].map(v => Math.round(v)); };"
                " return { frame: r(document.getElementById('paintframe')), logo: r(document.getElementById('framelogo')), jp: r(document.getElementById('jpBar')),"
                " hud: r(document.querySelector('.hudframe')), bonus: r(document.getElementById('bonusBtn')),"
                " cell: r(document.querySelector('.cell')), mob: !!window.MOBILE, canvases: document.querySelectorAll('canvas').length, life: !!(window.SceneLife && SceneLife.on),"
                " cls: document.documentElement.className }; })()")))
        elif scen in ("beam", "beammax"):
            mx = scen == "beammax"
            b.js(PUMP.format(reel=4, grade="fulltank" if mx else "plus", mult=0 if mx else 16))
            for wait in (.0, .05, .08, .1, .3, .45, .45, .45, .5, .6, .5, .5):
                time.sleep(wait)
                shot()
            print("pumpShow:", b.js("window.__ps"))
        elif scen == "menu":
            b.js("document.querySelector('.bonusbtn').click()")
            time.sleep(1.8)
            shot()
        elif scen == "rules":
            b.js("document.getElementById('menuBtn').click()")
            time.sleep(1.2)
            shot()
            print("restricted words in the rules (normal mode):", json.dumps(b.js("RULES.restricted(document.getElementById('rulesBody').innerText).filter(w => /cost/i.test(w))")))
            b.js("document.querySelector('#infoWrap .infopanel').scrollTop = 900")
            time.sleep(.4); shot()
            b.js("document.querySelector('#infoWrap .infopanel').scrollTop = 2200")
            time.sleep(.4); shot()
        elif scen == "win":
            b.js("(() => { const P = (r, y) => ({ reel: r, row: y + 1 }); placeWinChip([P(1, 1), P(2, 1)], 1250000, 1); placeWinChip([P(4, 3), P(5, 3)], 48600000, 8); return true; })()")
            for wait in (.5, .9):
                time.sleep(wait)
                shot()
        elif scen == "bigwin":
            b.js("totalWinScreen(120 * bet(), { total: false }); true")
            for wait in (.9, .9, .9, .9, .9, 1.2):
                time.sleep(wait)
                shot()
        elif scen == "popups":
            b.js("GlitchFX.burst(null, 900, 1.6); true")
            time.sleep(.25); shot("burst")
            b.js("GlitchFX.popups(8, { life: 4000 }); true")
            time.sleep(1.4); shot("popups")
            time.sleep(3.2)
            b.js("GlitchFX.wipe('tear', '#FF2E93'); true")
            time.sleep(.3); shot("tear")
            time.sleep(1)
            b.js("GlitchFX.wipe('dots'); true")
            time.sleep(.16); shot("dots")
            time.sleep(.2); shot("dots")
        elif scen == "scenes":
            for name in ("zombie", "midnight", "nitro", "fillup", "normal"):
                b.js(f"Scene.to('{name}'); true")
                time.sleep(.26); shot(name + "_wipe")
                time.sleep(2.4); shot(name)
        elif scen == "spins":
            for _ in range(int(arg or 6)):
                b.js("document.getElementById('spinBtn').click()")
                time.sleep(.35); shot("start")
                b.wait("!state.playing", 60)
                time.sleep(.3)
                shot()
                print("round win:", b.js("document.getElementById('roundWin').textContent"))
        elif scen == "buy":
            b.js("document.querySelector('.bonusbtn').click()")
            time.sleep(1.4)
            b.js(f"(() => {{ const c = document.querySelector('#bonusWrap .bc[data-mode=\"{arg}\"] .bcbtn'); c.click(); return true; }})()")
            time.sleep(.5)
            shot("confirm")
            b.js(f"(() => {{ const c = document.querySelector('#bonusWrap .bc[data-mode=\"{arg}\"] .bcbtn'); c.click(); return true; }})()")
            t0 = time.time()
            clicks = 0
            while time.time() - t0 < (75 if arg in ("fillup", "premium", "midnight") else 14):
                time.sleep(1.5)
                shot()
                # the bonus intro and the total win screen wait for a click
                if b.js("(() => { const e = document.querySelector('.bonusintro.up, .totalwin .twcont'); if (e && getComputedStyle(e).opacity > .5) { (document.querySelector('.bonusintro') || document.querySelector('.totalwin')).click(); return true; } return false; })()"):
                    clicks += 1
                if clicks >= 2 and b.js("!state.playing"):
                    break
            time.sleep(1.5); shot("end")
        elif scen.startswith("fx_"):
            fx(b, scen, shot)
        if not scen.startswith("fx_"):
            print("boardfx:", json.dumps(b.js("window.BoardFX ? BoardFX.census() : null")))
        print("errors:", json.dumps(b.js("window.__errs")))
        bad = [m for m in b.console() if "favicon" not in m]
        print("console:", json.dumps(bad[:12], indent=1) if bad else "clean")
        print("shots:", n[0], "->", out, tag)
    finally:
        b.close()


if __name__ == "__main__":
    main()

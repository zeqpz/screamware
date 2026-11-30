"""SCREAMWARE QA: moments of the real game, photographed in headless Chrome while they play (the stdlib DevTools
driver Documents/workflow/tools/cdp.py, imported read-only). The mock RGS must be running on :8855.

    python tools/screamware/qa_shots.py OUT_DIR SCENARIO [WxH] [device]

Scenarios
  intro       the three intro cards (before CLICK TO PLAY)
  scene       the game at rest (the scene, the frame, the jackpot windows, the Watcher)
  menu        the Bonus Buy menu open
  rules       the game information page
  win         a board of win amounts and the total win screen's numerals
  beam        the Upload Tower's beam fires in a column (index.html pumpShow), x16
  beammax     the same, MAX
  popups      GlitchFX on its own: a burst, a cascade of pop-ups, both wipes
  watcher     the Watcher's six faces, and a swap caught mid-glitch
  scenes      every scene in turn (Scene.to): normal, zombie, midnight, nitro, fillup
  spins N     N base spins, a shot after each
  buy MODE    buy a bonus (fillup | premium | midnight) or switch a special spin on (chance | nitro): a shot a second
  replayID    a real book played back (base mode), e.g. replay1005 (the jackpot round)
  bigwin      the total win screen at 120x the bet (every tier's title, the pop-ups)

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
                " watcher: r(document.getElementById('watcherBox')), hud: r(document.querySelector('.hudframe')), bonus: r(document.getElementById('bonusBtn')),"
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
        elif scen == "watcher":
            for kind in ("idle", "anticipation", "win", "big_win", "bonus", "lose"):
                b.js(f"Watcher.react('{kind}'); true")
                time.sleep(.09); shot(kind + "_mid")
                time.sleep(.6); shot(kind)
            print("watcher:", json.dumps(b.js("Watcher.state()")))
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
        print("errors:", json.dumps(b.js("window.__errs")))
        bad = [m for m in b.console() if "favicon" not in m]
        print("console:", json.dumps(bad[:12], indent=1) if bad else "clean")
        print("shots:", n[0], "->", out, tag)
    finally:
        b.close()


if __name__ == "__main__":
    main()

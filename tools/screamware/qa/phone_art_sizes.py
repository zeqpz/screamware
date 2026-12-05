"""SCREAMWARE: how big a phone draws the Bonus panel's pictures and the win titles, in device pixels - the floor for
their phone copies (assets/m/, tools/screamware/phone_art.py: each copy >= 10% over the biggest seen here).

    python tools/screamware/qa/phone_art_sizes.py [--base http://localhost:8855]

Headless Chrome as phones (iPhone 12 portrait with Safari's toolbar, landscape, a 440 x 956 iPhone Pro Max), the game
entered, the Bonus panel opened, then a big win (fixed book) to its win screen. Prints, per picture, its natural size
and the most device px it takes on any of them.
"""
import json, os, sys, time

a = sys.argv[1:]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
BASE = opt("--base", "http://localhost:8855")
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "Documents", "workflow", "tools", "memprobe"))
from memlib import Browser, IPHONE_UA, FORCE, INTRO_GONE, FEATURES_UP  # noqa: E402

SIZES = [(390, 664, 390, 844), (844, 340, 844, 390), (440, 790, 440, 956)]
MEASURE = """(() => { const o = {}; for (const e of document.querySelectorAll(%s)) { const r = e.getBoundingClientRect(); if (!r.width) continue;
  const k = (e.currentSrc || e.src).split('/assets/').pop(); const w = Math.round(r.width * devicePixelRatio), h = Math.round(r.height * devicePixelRatio);
  if (!o[k] || o[k][0] < w) o[k] = [w, h, e.naturalWidth, e.naturalHeight]; } return o; })()"""
best = {}
for W, H, SW, SH in SIZES:
    b = Browser(W, H, 3, ua=IPHONE_UA, mobile=True)
    try:
        b.ws.call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=3, mobile=True, screenWidth=SW, screenHeight=SH)
        b.ws.call("Page.addScriptToEvaluateOnNewDocument", source=FORCE)
        b.open(f"{BASE}/index.html?sessionID=pa{int(time.time())}&rgs_url={BASE}&lang=en&device=mobile", .3)
        b.wait(f"({INTRO_GONE}) && {FEATURES_UP}", 150); time.sleep(1.0)
        b.js("document.querySelector('.fhit').click(); 1")
        b.wait("!document.body.classList.contains('features-up') && RGS.state.authenticated", 30); time.sleep(2.5)
        got = {}
        b.js("document.getElementById('bonusBtn').click(); 1"); time.sleep(2.0)
        got.update(b.js(MEASURE % json.dumps("#bonusWrap img")))
        # every card scrolled into view (a narrow panel scrolls): the biggest each takes
        for i in range(5):
            b.js(f"(() => {{ const c = document.querySelectorAll('#bonusWrap .bc')[{i}]; if (c) c.scrollIntoView({{ block: 'center' }}); return 1; }})()"); time.sleep(.3)
            for k, v in b.js(MEASURE % json.dumps("#bonusWrap img")).items():
                if k not in got or got[k][0] < v[0]:
                    got[k] = v
        b.js("closeBonus(); 1"); time.sleep(1.0)
        b.js("window.__force.push(['base', 204]); document.getElementById('spinBtn').click(); 1")
        b.wait("!!document.querySelector('.totalwin .twlogo')", 90); time.sleep(.5)
        # every headline of the stack shown in turn at the popup's size
        for k, v in b.js("""(() => { const o = {}; const head = document.querySelector('.totalwin .twhead'); const r = head.getBoundingClientRect();
            for (const e of document.querySelectorAll('.totalwin .twlogo')) { const k = e.src.split('/assets/').pop();
              const ar = e.naturalWidth / e.naturalHeight, w = Math.min(r.width, r.height * ar);
              o[k] = [Math.round(w * devicePixelRatio), Math.round(w / ar * devicePixelRatio), e.naturalWidth, e.naturalHeight]; } return o; })()""").items():
            got[k] = v
        print(f"{W}x{H}:", json.dumps(got))
        for k, v in got.items():
            if k not in best or best[k][0] < v[0]:
                best[k] = v
    finally:
        b.close()
print("\nmost device px drawn (w, h) of natural (w, h):")
for k in sorted(best):
    w, h, nw, nh = best[k]
    print(f"  {k:34s} {w:5d} x {h:<5d} of {nw} x {nh}   ({w / nw:.2f} of its width)")

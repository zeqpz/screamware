"""SCREAMWARE QA: nothing of a burst may be left on the burst canvas once the bursts are over.

    python tools/screamware/qa_burst_wipe.py [scale ...]        default scales: 0.8 1 1.5   (mock RGS on :8855)

The bug this guards (owner, 2026-11-30: "explosion particles seem to just stay and not disappear at the end of
animations", every game of this family): the burst canvas (index.html `shardCanvas`, `burstStep`) draws under a scale
of device px per CSS px, and was wiped with clearRect(0, 0, canvas.width, canvas.height) UNDER that scale - which
reaches only width x scale. With devicePixelRatio below 1 (a zoomed-out browser, a scaled-down embed) the right and
bottom strips of the canvas were never wiped, and every piece that crossed them stayed for good.

For each scale: headless Chrome at that deviceScaleFactor, the game entered, a tile burst in every column of two
rows with the game's own burstIcon(burstMeasure(...)), wait until `bursts` is empty and the loop has stopped, then
the canvas is read back: no pixel with alpha over 8 may be left. Exit code 1 if any scale leaves some.

The board FX canvas (frontend/boardfx.js, .bfxlayer: the sound effects, rings, splats, pixels, dust, sparks) is held
to the same rule: every effect fired at once, then BoardFX.census() once they are over - "left" 0 and no effect
element still in the page.
"""
import json, os, sys, time

CDP_DIR = os.path.join(os.path.expanduser("~"), "Documents", "workflow", "tools")
BASE = "http://localhost:8855"
ENTER = "(() => { const el = document.querySelector('.fhit') || document.elementFromPoint(innerWidth / 2, innerHeight * .83); el && el.click(); return true; })()"
FIRE = ("(() => { let n = 0; for (const y of [0, 2, 4]) for (let r = 0; r < cellEls.length; r++) { const m = burstMeasure(r, y, null); if (m) { burstIcon(m); n++; } }"
        " return { fired: n, dpr: devicePixelRatio, burstDpr, canvas: shardCanvas ? [shardCanvas.width, shardCanvas.height] : null }; })()")
LEFT = ("(() => { if (!shardCanvas) return { none: true }; const w = shardCanvas.width, h = shardCanvas.height, d = shardCtx.getImageData(0, 0, w, h).data;"
        " let all = 0, x0 = w, y0 = h; const reach = [Math.round(w * burstDpr), Math.round(h * burstDpr)]; let inside = 0;"
        " for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 8) { all++; if (x < x0) x0 = x; if (y < y0) y0 = y; if (x < reach[0] && y < reach[1]) inside++; }"
        " return { left: all, insideOldWipe: inside, firstX: all ? x0 : null, firstY: all ? y0 : null, oldWipeReached: reach, canvas: [w, h] }; })()")


BFX = ("(() => { const c = []; for (let r = 2; r <= 4; r++) for (let y = 1; y <= 3; y++) c.push([r, y]);"
       " BoardFX.cluster([[0,0],[1,0],[1,1],[2,1],[0,1]], 'H3', 5, 2); BoardFX.cluster([[4,3],[5,3],[6,3],[6,4],[5,4],[4,4]], 'L4', 9, 30);"
       " BoardFX.bomb(c, [3, 2]); for (let r = 0; r < 7; r++) for (let y = 0; y < 5; y++) BoardFX.dust(r, y); BoardFX.trigger([[6, 0], [0, 4]], 'DS');"
       " const box = cellsBox([[6,0],[6,4]]); BoardFX.beam({ x: box.x, y: box.y, w: box.w, h: box.h }, 520, false); return 1; })()")


def run(scale, w=1280, h=720):
    sys.path.insert(0, CDP_DIR)
    import cdp
    b = cdp.Browser(w, h)
    try:
        b.ws.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=scale, mobile=False)
        b.open(f"{BASE}/index.html?sessionID=bw{int(time.time()) % 100000}&rgs_url={BASE}&lang=en&device=desktop", settle=1.0)
        if not b.wait("typeof state !== 'undefined' && !!document.querySelector('.cell')", 60):
            raise RuntimeError("the game never came up")
        b.wait("(() => { const i = document.getElementById('intro'), f = document.querySelector('.fhit'); return (!i || i.classList.contains('gone')) && !!(f && f.getBoundingClientRect().width > 0); })()", 40)
        time.sleep(2.4)
        for _ in range(8):
            b.js(ENTER)
            if b.wait("!document.body.classList.contains('features-up')", 3):
                break
        time.sleep(2.0)
        fired = b.js(FIRE)
        done = b.wait("bursts.length === 0 && !burstRaf", 25)
        time.sleep(.3)
        left = b.js(LEFT)
        b.js(BFX)
        bdone = b.wait("(() => { const c = BoardFX.census(); return !c.running && !c.items && !c.particles && !c.dom; })()", 25)
        time.sleep(.3)
        bfx = b.js("BoardFX.census()")
        bfx.pop("fired", None)
        return dict(scale=scale, fired=fired, finished=bool(done), **(left or {}), boardfx=dict(finished=bool(bdone), **bfx))
    finally:
        b.close()


if __name__ == "__main__":
    scales = [float(a) for a in sys.argv[1:]] or [0.8, 1.0, 1.5]
    bad = 0
    for s in scales:
        r = run(s)
        bx = r.get("boardfx") or {}
        ok = r.get("finished") and r.get("left") == 0 and (r.get("fired") or {}).get("fired", 0) > 0 and bx.get("finished") and bx.get("left") == 0 and bx.get("dom") == 0
        bad += not ok
        print("PASS" if ok else "FAIL", json.dumps(r), flush=True)
    sys.exit(1 if bad else 0)

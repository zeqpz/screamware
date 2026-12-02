"""SCREAMWARE QA for the moving scenery (frontend/scenelife.js): every scene photographed 8 times 0.4 s apart in
headless Chrome, as contact sheets, with scenelife's own draw-time numbers. The mock RGS must be running on :8855.

    python tools/screamware/qa_scene_motion.py OUT [WxH] [bare] [mobile]

  OUT/<scene>_<WxH>_<n>.png        the frames (the game as it is: board, HUD and all)
  OUT/sheet_<scene>_<WxH>.png      the 8 frames, 4 x 2 at 40 %
  OUT/cols_<scene>_<WxH>.png       the strips beside the board (left | right, at 1:1) of every frame, side by side
  bare: hide the page over the scene (board, HUD) to see the whole plate move - OUT/bare_*.png
  mobile: ?mobile=1 - checks no scene canvas is made (one shot, no sheets)
Prints draw time per scene (median / p95 / max ms of SceneLife's draw()), console errors and failed requests.
"""
import json, os, sys, time
from PIL import Image

CDP_DIR = os.path.join(os.path.expanduser("~"), "Documents", "workflow", "tools")
BASE = "http://localhost:8855"
ENTER = "(() => { const el = document.querySelector('.fhit') || document.elementFromPoint(innerWidth / 2, innerHeight * .83); el && el.click(); return true; })()"
ERRS = "window.__errs = window.__errs || []; addEventListener('error', e => window.__errs.push(String(e.message)));"
BARE = "(() => { for (const el of document.body.children) if (el.id !== 'camfar' && el.tagName !== 'SCRIPT') el.style.visibility = 'hidden'; return true; })()"
SCENES = ("zombie", "midnight", "nitro", "fillup", "normal")      # the base last, so its state starts fresh too


def main():
    out = sys.argv[1]
    rest = sys.argv[2:]
    size = next((a for a in rest if "x" in a), "1600x900")
    bare, mobile = "bare" in rest, "mobile" in rest
    w, h = (int(v) for v in size.split("x"))
    sys.path.insert(0, CDP_DIR)
    import cdp
    os.makedirs(out, exist_ok=True)
    b = cdp.Browser(w, h)
    pre = "bare_" if bare else ""
    try:
        url = f"{BASE}/index.html?sessionID=qa{int(time.time()) % 100000}&rgs_url={BASE}&lang=en&device=desktop" + ("&mobile=1" if mobile else "")
        b.open(url, settle=1.0)
        b.js(ERRS)
        if not b.wait("typeof state !== 'undefined' && !!document.querySelector('.cell')", 60):
            raise RuntimeError("the game never came up")
        b.wait("(() => { const i = document.getElementById('intro'), f = document.querySelector('.fhit'); return (!i || i.classList.contains('gone')) && !!(f && f.getBoundingClientRect().width > 0); })()", 90)
        time.sleep(2.0)
        for _ in range(8):
            b.js(ENTER)
            if b.wait("!document.body.classList.contains('features-up')", 3):
                break
        time.sleep(1.5)
        if mobile:
            p = os.path.join(out, f"mobile_{size}.png"); b.shot(p)
            print("mobile:", json.dumps(b.js("({ mob: !!window.MOBILE, life: !!(window.SceneLife && SceneLife.on), sceneCanvas: !!document.getElementById('scenelife'), canvases: document.querySelectorAll('canvas').length })")))
        else:
            if bare:
                b.js(BARE)
            for name in SCENES:
                b.js(f"Scene.to('{name}'); true")
                time.sleep(2.8)
                b.js("SceneLife.stats(true); true")
                frames = []
                for i in range(8):
                    p = os.path.join(out, f"{pre}{name}_{size}_{i}.png")
                    b.shot(p); frames.append(p)
                    time.sleep(.4)
                time.sleep(2.0)
                s = b.js("SceneLife.stats()")
                print(f"{name:9s} draw ms: median {s.get('median', 0):.2f}  p95 {s.get('p95', 0):.2f}  max {s.get('max', 0):.2f}  (n={s.get('n')})   sprite build {s.get('buildMs', 0):.0f} ms")
                sheets(out, pre, name, size, frames, w, h)
            print("layout:", json.dumps(b.js("(() => { const r = e => { if (!e) return null; const q = e.getBoundingClientRect(); return [q.left, q.top, q.width, q.height].map(v => Math.round(v)); };"
                                         " const c = document.querySelector('#scenelife canvas'); return { frame: r(document.getElementById('paintframe')), life: r(document.getElementById('scenelife')), canvas: c ? [c.width, c.height] : null }; })()")))
        print("errors:", json.dumps(b.js("window.__errs")))
        bad = [m for m in b.console() if "favicon" not in m]
        print("console:", json.dumps(bad[:12], indent=1) if bad else "clean")
        failed = [m["params"]["entry"].get("url", "") for m in b.ws.events if m["method"] == "Log.entryAdded" and m["params"]["entry"]["level"] == "error"]
        if failed:
            print("failed urls:", json.dumps(failed[:12], indent=1))
    finally:
        b.close()


def sheets(out, pre, name, size, frames, w, h):
    ims = [Image.open(p).convert("RGB") for p in frames]
    tw, th = int(w * .4), int(h * .4)
    sheet = Image.new("RGB", (tw * 4 + 12, th * 2 + 4), (40, 40, 40))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % 4) * (tw + 4), (i // 4) * (th + 4)))
    sheet.save(os.path.join(out, f"{pre}sheet_{name}_{size}.png"))
    # the strips beside the board, 1:1: the left 19 % and the right 19 % of the window
    cw = int(w * .19)
    cols = Image.new("RGB", ((cw * 2 + 6) * len(ims) + 8 * (len(ims) - 1), h), (255, 0, 255))
    x = 0
    for im in ims:
        cols.paste(im.crop((0, 0, cw, h)), (x, 0)); cols.paste(im.crop((w - cw, 0, w, h)), (x + cw + 6, 0))
        x += cw * 2 + 6 + 8
    cols.save(os.path.join(out, f"{pre}cols_{name}_{size}.png"))


if __name__ == "__main__":
    main()

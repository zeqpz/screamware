"""SCREAMWARE: the page itself. Makes frontend/index.html and frontend/rules.js from High Peaks' (git 2eb3e5e, the
commit this game started from) by exact-string edits - so this file documents everything that changed in them:

    python tools/screamware/reskin_front.py

  1. names and words (docs/IDEATION.md sections 4-5), storage keys, the page title;
  2. the scene: layers.js / skyfx.js / scenefx.js / charrig.js / yeti.js / icebong.js out; scenelife.js, watcher.js,
     uplink.js, glitchfx.js in, and their hooks;
  3. the palette: every colour in the stylesheet and the script is moved by hue to art/screamware/STYLE.md's
     (orange and amber -> acid green, yellows -> warning yellow, blues -> hot magenta, navy and ice -> ink and paper);
  4. tools/screamware/front_pass.css appended to the stylesheet (the frame, jackpot windows, cards, lettering).

An edit that no longer finds its text stops the run (the page changed under it): nothing is written.
The HUD's layout, hudfit.js, the SMUKIEZ intro, the Bonus Buy menu's layout, the resume behaviour and the money
formatting are not touched.
"""
import colorsys, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "2eb3e5e"

sys.path.insert(0, HERE)
import front_edits as E
import front_phone as P


def show(path):
    return subprocess.run(["git", "-C", ROOT, "show", f"{BASE}:{path}"], capture_output=True, check=True).stdout.decode("utf-8")


CRLF, LF, NUL = chr(13) + chr(10), chr(10), chr(0)


class Page:
    """the text being edited. What an edit writes is held aside as a token until the palette pass is over, so the
    recolouring only ever sees High Peaks' own colours (the new text's colours are already the palette's)."""

    def __init__(self, text, name):
        self.t, self.name, self.n, self.held = text.replace(CRLF, LF), name, 0, {}

    def _hold(self, new):
        key = f"{NUL}NEW{len(self.held)}{NUL}"
        self.held[key] = new
        return key

    def sub(self, old, new, count=1, hold=True):
        have = self.t.count(old)
        if have != count:
            raise SystemExit(f"{self.name}: expected {count} of {old[:110]!r}, found {have}")
        self.t = self.t.replace(old, self._hold(new) if hold else new)
        self.n += 1

    def between(self, start, end, new):
        """replace from `start` up to (not including) `end`"""
        if self.t.count(start) != 1:
            raise SystemExit(f"{self.name}: marker {start[:90]!r} found {self.t.count(start)} times")
        a = self.t.index(start)
        b = self.t.index(end, a + len(start))
        self.t = self.t[:a] + self._hold(new) + self.t[b:]
        self.n += 1

    def release(self):
        for key, new in self.held.items():
            self.t = self.t.replace(key, new)
        self.held = {}


# ---------------------------------------------------------------- the palette, by hue
def remap(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    H = h * 360
    if s < .13:
        return r, g, b                                   # ink, paper, greys
    if v < .2:                                           # a tinted near-black: plain ink
        k = v * .92
        return tuple(round(c * 255) for c in (k, k, k * 1.06))

    def out(hue, sat, val):
        return tuple(round(c * 255) for c in colorsys.hsv_to_rgb(hue / 360, max(0, min(1, sat)), val))
    if 10 <= H < 40:                                     # orange, amber, gold -> acid green
        return out(79, s * .98, v)
    if 40 <= H < 64:                                     # yellow -> warning yellow
        return out(53.5, s * 1.18, v)
    if 64 <= H < 165:                                    # greens -> acid green
        return out(79, s * 1.05, v)
    if 165 <= H < 200:                                   # cyan
        return out(194, s * 1.1, v)
    if 200 <= H < 252:                                   # blues: navy -> ink, ice -> paper, the bright ones -> hot magenta
        if v < .5:
            k = v * .5
            return tuple(round(c * 255) for c in (k, k, k * 1.05))
        if s < .32:
            return tuple(round(c * 255) for c in (v, v * .985, v * .94))
        return out(331, s * 1.28, v)
    if 252 <= H < 300:                                   # violet
        return out(264, s * 1.1, v)
    if 300 <= H < 346:                                   # magenta
        return out(331, s * 1.05, v)
    return r, g, b                                       # red stays signal red


def recolour(text):
    def hx(m):
        v = m.group(1)
        r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4))
        n = remap(r, g, b)
        if n == (r, g, b):
            return m.group(0)
        s = "#%02X%02X%02X" % n
        return s if v.upper() == v else s.lower() if v.lower() == v else s

    def rg(m):
        r, g, b = int(m.group(2)), int(m.group(3)), int(m.group(4))
        n = remap(r, g, b)
        return m.group(0) if n == (r, g, b) else f"{m.group(1)}{n[0]}, {n[1]}, {n[2]}"
    text = re.sub(r"#([0-9a-fA-F]{6})\b", hx, text)
    return re.sub(r"(rgba?\(\s*)(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})", rg, text)


def main():
    # ---- index.html
    p = Page(show("frontend/index.html"), "index.html")
    for old, new, *n in E.INDEX:
        p.sub(old, new, *(n or [1]))
    for start, end, new in E.INDEX_BLOCKS:
        p.between(start, end, new)
    # the palette: the stylesheet and the script, but not what is marked KEEP (functional colours)
    keep = {}
    for i, s in enumerate(E.KEEP):
        if s not in p.t:
            raise SystemExit(f"index.html: KEEP text not found: {s[:80]!r}")
        key = f"\x00KEEP{i}\x00"
        keep[key] = s
        p.t = p.t.replace(s, key)
    p.t = recolour(p.t)
    for key, s in keep.items():
        p.t = p.t.replace(key, s)
    p.release()
    for old, new, *n in E.INDEX_AFTER:
        p.sub(old, new, *(n or [1]), hold=False)
    css = open(os.path.join(HERE, "front_pass.css"), encoding="utf-8").read().replace("\r\n", "\n")
    p.sub("</style>\n</head>", css.rstrip("\n") + "\n</style>\n</head>", hold=False)
    # the phone tier last (front_phone.py: Engine's iPhone 12, 2026-12-05), its stylesheet block after everything
    for old, new, *n in P.PHONE:
        p.sub(old, new, *(n or [1]), hold=False)
    p.sub("</style>\n</head>", P.PHONE_CSS.strip("\n") + "\n</style>\n</head>", hold=False)
    open(os.path.join(ROOT, "frontend", "index.html"), "w", encoding="utf-8", newline="\n").write(p.t)
    print(f"index.html: {p.n} edits, {len(p.t):,} chars")

    # ---- rules.js
    r = Page(show("frontend/rules.js"), "rules.js")
    for old, new, *n in E.RULES:
        r.sub(old, new, *(n or [1]), hold=False)
    open(os.path.join(ROOT, "frontend", "rules.js"), "w", encoding="utf-8", newline="\n").write(r.t)
    print(f"rules.js: {r.n} edits")

    # ---- what a player can read must hold no High Peaks word (comments and internal ids are not checked)
    leftovers(p.t, "index.html")
    leftovers(r.t, "rules.js")


WORDS = r"\b(peaks?|powder|diamond|avalanche|stash|yeti|bongs?|buds?|lift pass|ski|skis|snow|snowboard|joint|lighter|blizzard|whiteout|dusting|glacier|brownie|beanie|cocoa|goggles|pizza|lodge|summit|higher chance)\b"
# ("token" is not on the list: the page says it of the currency being played with; "lighter" alone is a canvas
#  blend mode's name)


def leftovers(text, name):
    """string literals and markup text with a High Peaks word in them"""
    body = re.sub(r"<style>.*?</style>", "", text, flags=re.S)
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    hits = []
    for line in body.split("\n"):
        code = re.sub(r"(^|[^:'\"`\\])//.*$", r"\1", line)          # drop line comments (not URLs)
        for m in re.finditer(r"(['\"`])((?:\\.|(?!\1).)*)\1|>([^<>{}]+)<", code):
            s = m.group(2) if m.group(2) is not None else m.group(3)
            if s and s != "lighter" and re.search(WORDS, s, re.I) and not re.match(r"^[\w./-]+\.(webp|js|json|ogg|aac|wav)$", s) and not re.match(r"^sfx_[\w]+$|^assets/", s):
                hits.append(s.strip()[:110])
    for h in sorted(set(hits)):
        print(f"  {name}: still says: {h}")
    if not hits:
        print(f"  {name}: no High Peaks words left in strings or markup")


if __name__ == "__main__":
    main()

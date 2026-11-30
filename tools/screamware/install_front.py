"""SCREAMWARE front-end art installer: everything in frontend/assets that the reskin changes EXCEPT the symbols
(assets/sym, assets/flat - the Blender rigs' worker) and the sounds.

    python tools/screamware/install_front.py [step ...]        no step = all of them, in order

Steps
  plates   the scenes: bonus_wall (base, the hacked city), scene/plate_zombie (OUTBREAK, the cyan poster wall),
           plate_midnight (ZERO DAY, the lair), plate_nitro (MELTDOWN: the city with its green spot colour moved to
           electric violet and darkened), plate_fillup (DATA DUMP: the wall in warning yellow); each with its 1600x900
           _m twin for a phone-sized window
  life     scene/life_<scene>.webp + scene/life.json: for every lit screen / window in a plate, three patches of the
           same pixels with only the spot colour changed (dim + scanlines, hot, a second colour) - what
           frontend/scenelife.js flickers, rolls and glitches (art/screamware/life_rects.json says where they are)
  frame    frame_wide / frame_sq (.webp + .json): art/screamware/raw/r2_frame.png WIDENED, not squashed - columns are
           inserted where its title bar and status bar are plain (mirrored repeats, so no seam), transparent ones in
           the opening - to the icon grid's real shape; logo.webp
  ui       board backing, bonus button, jackpot windows, the "?", the signal gauge, DATA DUMP's cell, the intro card,
           banner / amount / splash plates, the win burst sheet, the Watcher's faces, the cursor
  type     the win titles and mode logos (cut from the generated sheets r3_titles / r3_modes / r3_outbreak), the win
           numerals (comic shout digits, drawn here) and the ransom-note alphabet (drawn here)
  menu     the five Bonus Buy cards (made from the scene plates and the sticker cuts)
  clean    remove High Peaks art nothing reads any more
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zinekit as Z
from zinekit import INK, PAPER, GREEN, MAGENTA, CYAN, VIOLET, YELLOW, RED, save_webp

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(ROOT, "art", "screamware")
RAW = os.path.join(ART, "raw")
CUT = os.path.join(ART, "cut")
FE = os.path.join(ROOT, "frontend", "assets")
Image.MAX_IMAGE_PIXELS = None

# the icon grid the frames must fit (index.html: --cell-w / --cell-h / --cell-gap, .board's --gw / --gh + 12 px)
GRID_WIDE = (7 * (150 + 10) + 6 * 6 + 12, 5 * 134 + 4 * 6 + 10 + 12)     # 1168 x 716, a landscape window
GRID_SQ = (7 * (106 + 10) + 6 * 6 + 12, 5 * 134 + 4 * 6 + 10 + 12)       # 860 x 716, an upright phone


def raw(name):
    return Image.open(os.path.join(RAW, name))


def cut(name):
    return Image.open(os.path.join(CUT, name)).convert("RGBA")


def kb(n):
    return f"{n / 1024:.0f} KB"


# ------------------------------------------------------------------ plates
def plate_pair(im, stem, big=(2560, 1440), q=84):
    a = save_webp(im.resize(big, Image.LANCZOS) if im.size != big else im, os.path.join(FE, stem + ".webp"), q=q)
    b = save_webp(im.resize((1600, 900), Image.LANCZOS), os.path.join(FE, stem + "_m.webp"), q=q - 2)
    print(" ", stem, big, kb(a), "+ _m", kb(b))


def meltdown_plate():
    """MELTDOWN: the city with its acid green moved to electric violet, the whole night darker and bluer"""
    city = np.array(raw("r2_bg_city.png").convert("RGB"))
    out, _ = Z.recolour_spot(city, 77, VIOLET, width=42, dark=.86, paper=(.84, .82, 1.0))
    # violet prints far darker than acid green: lift the spot a little so the windows still glow
    a = out.astype(np.float32)
    v = a.max(-1, keepdims=True)
    lift = np.clip((a[..., 2:3] - a[..., 1:2]) / 140, 0, 1)       # how violet a pixel is
    a = a + (255 - a) * lift * .16
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def datadump_plate():
    """DATA DUMP: the poster wall with its cyan moved to warning yellow"""
    wall = np.array(raw("r2_bg_wall_cyan.png").convert("RGB"))
    out, _ = Z.recolour_spot(wall, 197, YELLOW, width=40, dark=.97, paper=(1.0, .985, .95))
    return Image.fromarray(out)


def plates():
    print("plates")
    city = raw("r2_bg_city.png").convert("RGB")
    a = save_webp(city, os.path.join(FE, "bonus_wall.webp"), q=84)
    b = save_webp(city.resize((1600, 900), Image.LANCZOS), os.path.join(FE, "bonus_wall_m.webp"), q=82)
    print("  bonus_wall", city.size, kb(a), "+ _m", kb(b))
    plate_pair(raw("r2_bg_wall_cyan.png").convert("RGB"), "scene/plate_zombie")
    plate_pair(raw("r2_bg_lair.png").convert("RGB"), "scene/plate_midnight")
    plate_pair(meltdown_plate(), "scene/plate_nitro")
    plate_pair(datadump_plate(), "scene/plate_fillup")


# ------------------------------------------------------------------ frame
FRAME_HOLE = (225, 290, 1865, 1748)          # r2_frame.png's opening (measured: transparent 225..1864 x 290..1747)
TOP_PLAIN = 560                               # the title bar's plain halftone runs ~460..1230: repeats start here
BOT_PLAIN = 1040                              # the status bar's plain run ~1010..1340


def clean_frame():
    """r2_frame.png without the white margin the model left round it (opaque paper outside the window's outer ink
    line - on the scene it read as a stray white box): everything near-white that can be reached from the
    picture's edge without crossing ink is cleared. Ink is thickened a little first, so a hairline gap in an
    outline (the stickers and tape that stick out past the window) does not let the clearing leak in."""
    a = np.array(raw("r2_frame.png").convert("RGBA"))
    v = a.astype(int)
    light = ((v[..., :3].min(-1) > 150) & ((v[..., :3].max(-1) - v[..., :3].min(-1)) < 60)) | (v[..., 3] < 128)
    wall = ndimage.binary_dilation(~light, iterations=2)
    lab, _ = ndimage.label(~wall)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    outside = np.isin(lab, list(edge))
    outside = ndimage.binary_dilation(outside, iterations=3) & light          # back up to the ink line
    x0h, y0h, x1h, y1h = FRAME_HOLE
    outside[y0h - 40:y1h + 40, x0h - 40:x1h + 40] = False                    # (never the opening's side: it is clear already)
    a[outside, 3] = 0
    a[outside, :3] = 0
    al = ndimage.uniform_filter(a[..., 3].astype(np.float32), 3)
    a[..., 3] = np.minimum(a[..., 3], al).astype(np.uint8)                    # a soft pixel on the new edge
    return a


def widen_frame(n, top_pieces=2, bot_pieces=4):
    """Insert n columns into r2_frame.png without scaling anything. Rows that cross the opening get transparent
    columns; rows of the title bar and of the status bar get mirrored repeats of a plain stretch of themselves (an
    even number of pieces - flipped, straight, ... - so every joint is a mirror joint: the ink lines and the halftone
    meet themselves and no seam shows). The insertion point of a row is where its own stretch ends, so nothing drawn
    (crack, tape, buttons, stickers, eyeball, drips) is cut or moved against its neighbours."""
    src = clean_frame()
    H, W = src.shape[:2]
    out = np.zeros((H, W + n, 4), np.uint8)
    x0h, y0h, x1h, y1h = FRAME_HOLE
    mid = (y0h + y1h) // 2
    for y in range(H):
        row = src[y]
        top = y < mid
        pieces = top_pieces if top else bot_pieces
        pw = n // pieces
        a = TOP_PLAIN if top else BOT_PLAIN
        b = a + pw                                     # the stretch [a, b); columns go in after b - 1
        if y0h <= y < y1h and row[a:b, 3].max() < 8:   # the opening: nothing there, so nothing to repeat
            fill = np.zeros((n, 4), np.uint8)
        else:
            s = row[a:b]
            fill = np.concatenate([s[::-1] if k % 2 == 0 else s for k in range(pieces)], 0)
            if fill.shape[0] < n:                      # n not a multiple of the piece count: pad from the last piece
                fill = np.concatenate([fill, s[:n - fill.shape[0]]], 0)
        out[y, :b] = row[:b]
        out[y, b:b + n] = fill
        out[y, b + n:] = row[b:]
    return Image.fromarray(out, "RGBA")


def frame_one(name, grid, out_w, logo_w, logo_cx=None):
    x0h, y0h, x1h, y1h = FRAME_HOLE
    # The logo is a label taped across the title bar. It is as wide as asked and as tall as its picture makes it,
    # and it must end clear of the opening (10 px over it) so it never lies on the top row of symbols: the picture
    # gets clear rows on top for the part of it that stands over the window's top edge.
    lg = cut("r2_logo_0.png")
    lh = logo_w * lg.height / lg.width
    pad_top = max(0, int(math.ceil(lh + 10 - y0h)))
    hole_w, hole_h = x1h - x0h, y1h - y0h
    n = int(round(hole_h * grid[0] / grid[1] - hole_w))
    n -= n % 4                                         # 2 pieces on top, 4 below
    im = widen_frame(n)
    W, H = im.size
    # room over the title bar for the logo's overhang; and clear columns on the right so the opening sits in the
    # MIDDLE of the picture (the scroll bar's band is narrower than the stickered left one, and the page lays the
    # board out with one side band: index.html .board --bpx)
    pad_right = max(0, x0h - (W - (x1h + n)))
    if pad_top or pad_right:
        big = Image.new("RGBA", (W + pad_right, H + pad_top), (0, 0, 0, 0))
        big.paste(im, (0, pad_top))
        im = big
        H += pad_top
        W += pad_right
    hole = (x0h, y0h + pad_top, x1h + n, y1h + pad_top)
    lw = logo_w
    cx = (hole[0] + hole[2]) / 2 if logo_cx is None else logo_cx
    sign = (cx - lw / 2, hole[1] - 10 - lh, cx + lw / 2, hole[1] - 10)
    k = out_w / W
    out = im.resize((out_w, round(H * k)), Image.LANCZOS)
    size = save_webp(out, os.path.join(FE, name + ".webp"), q=90)
    meta = {"frame_size": [out.width, out.height],
            "opening": [round(hole[0] / W, 5), round(hole[1] / H, 5), round(hole[2] / W, 5), round(hole[3] / H, 5)],
            "sign": [round(sign[0] / W, 5), round(sign[1] / H, 5), round(sign[2] / W, 5), round(sign[3] / H, 5)],
            "inserted_columns": n, "source": "screamware r2_frame.png widened by tools/screamware/install_front.py"}
    json.dump(meta, open(os.path.join(FE, name + ".json"), "w"))
    o, s = meta["opening"], meta["sign"]
    print(f"  {name} {out.size} {kb(size)}  +{n} columns  opening {(hole[2] - hole[0]) / (hole[3] - hole[1]):.4f}:1 (grid {grid[0] / grid[1]:.4f}:1)")
    print(f"    --fo-l: {o[0]:.5f}; --fo-t: {o[1]:.5f}; --fo-w: {o[2] - o[0]:.5f}; --fo-h: {o[3] - o[1]:.5f}; "
          f"--sg-l: {s[0]:.5f}; --sg-t: {s[1]:.5f}; --sg-w: {s[2] - s[0]:.5f}; --sg-h: {s[3] - s[1]:.5f};")
    return meta


def frame():
    print("frame")
    frame_one("frame_wide", GRID_WIDE, 2000, logo_w=1100)
    frame_one("frame_sq", GRID_SQ, 1600, logo_w=1320)
    lg = cut("r2_logo_0.png")
    lg = lg.resize((1320, round(1320 * lg.height / lg.width)), Image.LANCZOS)
    print("  logo", lg.size, kb(save_webp(lg, os.path.join(FE, "logo.webp"), q=92)))


if __name__ == "__main__":
    import front_ui, front_type          # the other steps (they import this module's paths and helpers)
    STEPS = {"plates": plates, "life": front_ui.life, "frame": frame, "ui": front_ui.ui, "type": front_type.type_,
             "menu": front_type.menu, "clean": front_type.clean}
    for s in sys.argv[1:] or list(STEPS):
        STEPS[s]()



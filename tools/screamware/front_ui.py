"""install_front.py's `life` and `ui` steps: the scene-life masks and every code-drawn UI piece."""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scipy import ndimage

import zinekit as Z
from zinekit import INK, PAPER, GREEN, MAGENTA, CYAN, VIOLET, YELLOW, RED, save_webp
import install_front as I

FE, RAW, CUT, ART = I.FE, I.RAW, I.CUT, I.ART
kb = I.kb

# ------------------------------------------------------------------ scene life
# Where each plate's lit things are, in plate px (3840 x 2160), found with the spot-colour scan and picked by eye.
# kind: win = a lit window (flickers off, gets "hacked" to the second colour), bill = the billboard (glitches between
# two states), crt = a monitor (scanlines, a rolling bar, pixel-block glitches), led = rack lights (twinkle),
# glow = something that breathes (the jar, the iris), blink = a warning light.
LIFE_RECTS = {
    "city": dict(plate="r2_bg_city.png", hue=77, rects=[
        ("win", 88, 776, 528, 1524), ("win", 204, 1796, 452, 2148), ("win", 580, 1412, 764, 1656),
        ("win", 616, 1792, 768, 2088), ("win", 968, 1624, 1060, 1760), ("win", 872, 1636, 928, 1744),
        ("win", 920, 1920, 1016, 2076), ("win", 1244, 1780, 1328, 1892), ("win", 3396, 1076, 3612, 1432),
        ("win", 3404, 1516, 3648, 1840), ("win", 3680, 1052, 3828, 1360), ("win", 3700, 1504, 3828, 1716),
        ("win", 3236, 1304, 3300, 1496), ("win", 3088, 1532, 3212, 1628), ("win", 1380, 1876, 1564, 2000),
        ("bill", 3092, 28, 3792, 860)]),
    "wall": dict(plate="r2_bg_wall_cyan.png", hue=197, rects=[
        ("crt", 180, 592, 452, 892), ("crt", 124, 1004, 416, 1288), ("crt", 164, 1420, 492, 1696),
        ("glow", 1204, 104, 1812, 540), ("glow", 3340, 852, 3652, 1128),
        ("blink", 2700, 268, 2872, 424), ("blink", 3496, 1436, 3652, 1572),
        ("win", 2524, 150, 3050, 240), ("win", 2888, 1144, 3372, 1272), ("win", 3336, 1284, 3800, 1428)]),
    "lair": dict(plate="r2_bg_lair.png", hue=331, rects=[
        ("crt", 240, 196, 528, 560), ("crt", 52, 548, 288, 816), ("crt", 208, 916, 492, 1272),
        ("crt", 188, 1348, 376, 1544), ("crt", 436, 728, 600, 968), ("crt", 572, 1180, 724, 1368),
        ("crt", 564, 544, 680, 716),
        ("led", 3276, 548, 3552, 800), ("led", 3284, 1150, 3424, 1340), ("led", 3284, 1450, 3404, 1620),
        ("led", 3060, 930, 3140, 1180), ("led", 2688, 1440, 2828, 1680), ("led", 3070, 1400, 3140, 1630),
        ("led", 2970, 1160, 3040, 1280), ("glow", 2176, 190, 2490, 330)]),
}
LIFE_SCENES = {
    # scene (index.html Scene) -> its mask atlas, the spot colour its screens are printed in, the second colour a
    # hacked screen turns, and its extras
    "normal":   dict(atlas="city", spot="#B8FF1F", alt="#FF2E93", moon=[2864, 264, 262]),
    "nitro":    dict(atlas="city", spot="#8A3CFF", alt="#FFFFFF", moon=[2864, 264, 262], lightning=dict(x=[620, 3000], y=[0, 1320])),
    "zombie":   dict(atlas="wall", spot="#1FC8FF", alt="#FF2E93"),
    "fillup":   dict(atlas="wall", spot="#FFE312", alt="#FF3B2F"),
    "midnight": dict(atlas="lair", spot="#FF2E93", alt="#1FC8FF"),
}
LIFE_SCALE = .5        # the masks are kept at half the plate's size (the canvas is never drawn bigger)


def life():
    print("life")
    out = {"size": [3840, 2160], "scale": LIFE_SCALE, "atlases": {}, "scenes": LIFE_SCENES}
    for name, d in LIFE_RECTS.items():
        plate = Image.open(os.path.join(RAW, d["plate"])).convert("RGB")
        small = plate.resize((int(3840 * LIFE_SCALE), int(2160 * LIFE_SCALE)), Image.LANCZOS)
        _, k = Z.recolour_spot(np.array(small), d["hue"], (255, 255, 255), width=40)
        k = ndimage.gaussian_filter(k, .6)
        # shelf-pack the rects
        boxes = [(kind, int(x0 * LIFE_SCALE), int(y0 * LIFE_SCALE), int(math.ceil(x1 * LIFE_SCALE)), int(math.ceil(y1 * LIFE_SCALE)))
                 for kind, x0, y0, x1, y1 in d["rects"]]
        order = sorted(range(len(boxes)), key=lambda i: -(boxes[i][4] - boxes[i][2]))
        AW, x, y, rowh, place = 1024, 0, 0, 0, {}
        for i in order:
            _, x0, y0, x1, y1 = boxes[i]
            w, h = x1 - x0, y1 - y0
            if x + w > AW:
                x, y, rowh = 0, y + rowh + 2, 0
            place[i] = (x, y)
            x += w + 2
            rowh = max(rowh, h)
        AH = y + rowh
        atlas = np.zeros((AH, AW), np.float32)
        screens = []
        for i, (kind, x0, y0, x1, y1) in enumerate(boxes):
            ax, ay = place[i]
            atlas[ay:ay + y1 - y0, ax:ax + x1 - x0] = k[y0:y1, x0:x1]
            screens.append({"k": kind, "r": [round(x0 / LIFE_SCALE), round(y0 / LIFE_SCALE), round((x1 - x0) / LIFE_SCALE), round((y1 - y0) / LIFE_SCALE)],
                            "a": [ax, ay, x1 - x0, y1 - y0]})
        im = Image.new("RGBA", (AW, AH), (255, 255, 255, 0))
        im.putalpha(Image.fromarray((np.clip(atlas, 0, 1) * 255).astype(np.uint8), "L"))
        size = save_webp(im, os.path.join(FE, "scene", f"life_{name}.webp"), q=60, alpha_q=82)
        out["atlases"][name] = {"src": f"life_{name}.webp", "w": AW, "h": AH, "screens": screens}
        print(f"  life_{name} {AW}x{AH} {len(screens)} screens {kb(size)}")
    json.dump(out, open(os.path.join(FE, "scene", "life.json"), "w"), separators=(",", ":"))


# ------------------------------------------------------------------ drawing: boxes and windows
def rect_mask(size, box, r=0):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    if r:
        d.rounded_rectangle([box[0], box[1], box[2] - 1, box[3] - 1], r, fill=255)
    else:
        d.rectangle([box[0], box[1], box[2] - 1, box[3] - 1], fill=255)
    return m


def inset(box, n):
    return (box[0] + n, box[1] + n, box[2] - n, box[3] - n)


def ink_rect(im, box, fill, line=5, seed=0, r=0, wob=1.5):
    """a filled box with a brushed black outline"""
    Z.paste_col(im, INK, Z.rough(rect_mask(im.size, box, r), wob, seed))
    Z.paste_col(im, fill, Z.rough(rect_mask(im.size, inset(box, line), max(0, r - line)), wob * .7, seed + 1))


def tone(im, box, colour, lo, hi, direction="v", pitch=9, seed=0, alpha=1.0, angle=45):
    """halftone dots of `colour` inside box, a ramp from lo to hi coverage"""
    w, h = box[2] - box[0], box[3] - box[1]
    if w <= 0 or h <= 0:
        return
    m = Z.halftone((w, h), pitch, angle, None, lo, hi, direction, seed)
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    layer = Image.new("RGBA", (w, h), tuple(colour) + (255,))
    layer.putalpha(m)
    im.alpha_composite(layer, (box[0], box[1]))


def glyph(im, box, kind, colour=INK):
    """a title-bar button's mark, drawn in fat pixels: _ (minimise), o (maximise), x (close)"""
    pat = {"_": ["00000", "00000", "00000", "00000", "11111"],
           "o": ["11111", "10001", "10001", "10001", "11111"],
           "x": ["10001", "01010", "00100", "01010", "10001"]}[kind]
    w = box[2] - box[0]
    px = max(1, int(w * .56 / 5))
    ox = box[0] + (w - px * 5) // 2
    oy = box[1] + (box[3] - box[1] - px * 5) // 2
    d = ImageDraw.Draw(im)
    for y, row in enumerate(pat):
        for x, b in enumerate(row):
            if b == "1":
                d.rectangle([ox + x * px, oy + y * px, ox + (x + 1) * px - 1, oy + (y + 1) * px - 1], fill=tuple(colour) + (255,))


def window_art(w, h, colour, title=None, title_h=64, px=6, body=PAPER, shadow=10, seed=1, buttons=("_", "o", "x"),
               margin=10, line=5, body_tone=(.03, .2), grain=8, sliver=None):
    """A retro pop-up window in the board frame's hand: xerox-white chrome with a brushed ink outline, a title bar
    in one spot colour under coarse halftone (its name in fat pixels, its three buttons), a body, and a hard ink
    shadow down and to the right. Returns (picture, title bar box, body box) - the boxes in the picture's px."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    box = (0, 0, w - shadow, h - shadow)
    Z.paste_col(im, INK, Z.rough(rect_mask((w, h), (shadow, shadow, w, h)), 1.2, seed + 9))
    ink_rect(im, box, PAPER, line, seed)
    tone(im, inset(box, line), (70, 70, 74), .0, .32, "v", 7, seed, .7)
    tb = (margin + line, margin + line, w - shadow - margin - line, margin + line + title_h)
    off = sliver or colour
    Z.paste_col(im, off, rect_mask((w, h), (tb[0] + 4, tb[1] + 3, tb[2] + 4, tb[3] + 3)))      # the off-register sliver
    ink_rect(im, tb, colour, 4, seed + 2)
    tone(im, inset(tb, 4), INK, -.5, .4, "h", 8, seed + 3)                 # dots only toward the buttons: the name stays clear
    x_end = tb[2] - 8
    if buttons:
        bs = title_h - 18
        for i, kind in enumerate(reversed(buttons)):
            bx = tb[2] - 9 - (i + 1) * bs - i * 7
            bb = (bx, tb[1] + 9, bx + bs, tb[1] + 9 + bs)
            Z.paste_col(im, INK, rect_mask((w, h), (bb[0] + 3, bb[1] + 3, bb[2] + 3, bb[3] + 3)))
            ink_rect(im, bb, PAPER, 3, seed + 20 + i, wob=.8)
            glyph(im, inset(bb, 3), kind)
            x_end = bx - 10
    if title:
        t = Z.pixel_text(title, px, INK)
        if t.width > x_end - tb[0] - px * 2:                      # too long for the bar: smaller pixels
            px2 = max(2, int(px * (x_end - tb[0] - px * 2) / t.width))
            t = Z.pixel_text(title, px2, INK)
        im.alpha_composite(t, (tb[0] + px * 2, tb[1] + (title_h - t.height) // 2 + 1))
    bb = (margin + line, tb[3] + margin - 2, w - shadow - margin - line, h - shadow - margin - line)
    ink_rect(im, bb, body, 4, seed + 4)
    dark = sum(body) < 300
    tone(im, inset(bb, 4), PAPER if dark else INK, body_tone[0], body_tone[1], "v", 8, seed + 5, .55 if dark else .8)
    if grain:
        im = Z.add_grain(im, grain, seed, specks=120)
    return im, tb, bb


def torn_slab(w, h, fill=INK, edge=PAPER, sliver=GREEN, seed=3, tone_col=PAPER, tone_lv=(-.55, .3), jag=.03, edge_w=9, tilt=.03):
    """a torn strip of black paper: its ragged white torn edge showing, a sliver of spot colour printed off-register
    under it, faint halftone on its face"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pts = Z.torn_poly(w - 14, h - 14, seed, inset=.035, step=max(10, w // 70), jag=jag, tilt=tilt)
    pts = [(x + 4, y + 4) for x, y in pts]
    core = Z.poly_mask((w, h), pts)
    rim = Z.rough(Z.dilate(core, edge_w), 2.2, seed + 1)
    if sliver:
        Z.paste_col(im, sliver, ImageChops.offset(rim, 7, 6))
    Z.paste_col(im, INK, Z.dilate(rim, 2))
    Z.paste_col(im, edge, rim)
    face = Z.rough(core, 2.6, seed + 2)
    Z.paste_col(im, fill, face)
    ht = Z.halftone((w, h), 9, 45, None, tone_lv[0], tone_lv[1], "h", seed, jitter=0)
    ht = ImageChops.multiply(ht, face).point(lambda v: int(v * .42))
    Z.paste_col(im, tone_col, ht)
    return Z.add_grain(im, 7, seed)


# ------------------------------------------------------------------ ui pieces
def board_bg():
    """dark xerox paper behind the reels: blotchy toner black, faint halftone toward the corners, two fold creases"""
    w, h = 1280, 720
    rng = np.random.default_rng(7)
    low = Image.fromarray((rng.random((h // 40 + 2, w // 40 + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    low = np.array(low.filter(ImageFilter.GaussianBlur(12))).astype(np.float32)
    base = 17 + (low - 128) * .07
    a = np.stack([base, base, base * 1.06], -1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lev = np.clip(np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) - .55, 0, 1) * .5
    ht = np.array(Z.halftone((w, h), 11, 45, lev, seed=3)).astype(np.float32) / 255
    a += ht[..., None] * 15
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    r = random.Random(5)
    for (x0, y0, x1, y1) in ((w * .5, 0, w * .5 + 6, h), (0, h * .52, w, h * .52 + 5)):       # the folds
        pts, n = [], 40
        for i in range(n + 1):
            t = i / n
            pts.append((x0 + (x1 - x0) * t + r.uniform(-1.5, 1.5), y0 + (y1 - y0) * t + r.uniform(-1.5, 1.5)))
        d.line(pts, fill=(255, 255, 255, 16), width=2)
        d.line([(x + 2, y + 2) for x, y in pts], fill=(0, 0, 0, 90), width=2)
    im = Z.add_grain(im, 5, 11, specks=260)
    return save_webp(im, os.path.join(FE, "board_bg.webp"), q=80)


def fit_square(src, size, pad=.02):
    im = I.cut(src)
    box = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    k = size * (1 - 2 * pad) / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    box.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2))
    return box


JP = {"grand": YELLOW, "major": MAGENTA, "minor": CYAN, "mini": GREEN}


def jackpots():
    """MINI.EXE ... GRAND.EXE: four pop-up windows, the value lettered live over each body (index.html .jp)"""
    meta = {}
    for i, (lvl, col) in enumerate(JP.items()):
        im, tb, bb = window_art(640, 292, col, title=lvl.upper() + ".EXE", title_h=70, px=6, seed=40 + i, shadow=12,
                                sliver=MAGENTA if col != MAGENTA else CYAN)
        save_webp(im, os.path.join(FE, "jackpot", f"plaque_{lvl}.webp"), q=88)
        meta = {"body": [round(bb[0] / 640, 4), round(bb[1] / 292, 4), round(bb[2] / 640, 4), round(bb[3] / 292, 4)]}
    print("  jackpot plaques 640x292, body box", meta["body"])
    q = fit_square("r2_feat_sheet_4.png", 320)
    save_webp(q, os.path.join(FE, "jackpot", "q.webp"), q=90)


def gauge():
    """DATA DUMP's spin gauge: a signal-strength meter. A die-cut sticker panel (1200 x 334) with three rising
    bars cut open - the page's three <i> bars show through them (index.html .fgauge)."""
    w, h = 1200, 334
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    panel = (150, 22, 1050, 312)
    m = rect_mask((w, h), panel, 44)
    Z.paste_col(im, INK, ImageChops.offset(Z.dilate(m, 10), 8, 8))                    # hard shadow
    Z.paste_col(im, INK, Z.rough(Z.dilate(m, 13), 1.5, 2))                            # keyline
    Z.paste_col(im, PAPER, Z.rough(Z.dilate(m, 9), 1.2, 3))                           # the sticker's white border
    Z.paste_col(im, INK, Z.rough(m, 1.5, 4))
    Z.paste_col(im, (22, 22, 26), Z.rough(rect_mask((w, h), inset(panel, 5), 40), 1, 5))
    tone(im, inset(panel, 12), PAPER, .0, .2, "h", 9, 6, .5)
    t = Z.pixel_text("SIGNAL", 8, PAPER)
    im.alpha_composite(t, (panel[0] + 52, (panel[1] + panel[3] - t.height) // 2))
    d = ImageDraw.Draw(im)
    bars = []
    bx, bw, gap = panel[0] + 372, 136, 36
    for i in range(3):
        bh = 96 + i * 66
        b = (bx + i * (bw + gap), panel[3] - 40 - bh, bx + i * (bw + gap) + bw, panel[3] - 40)
        Z.paste_col(im, INK, rect_mask((w, h), (b[0] - 9, b[1] - 9, b[2] + 9, b[3] + 9), 12))
        Z.paste_col(im, PAPER, rect_mask((w, h), (b[0] - 4, b[1] - 4, b[2] + 4, b[3] + 4), 9))
        bars.append(b)
    a = np.array(im)
    for b in bars:                                                                    # the openings
        a[b[1]:b[3], b[0]:b[2], 3] = 0
    im = Z.add_grain(Image.fromarray(a, "RGBA"), 7, 8, specks=80)
    save_webp(im, os.path.join(FE, "fillup", "gauge.webp"), q=90)
    css = "; ".join(f"i{n + 1}: left {b[0] / w * 100 - .5:.2f}% top {b[1] / h * 100 - 1:.2f}% width {(b[2] - b[0]) / w * 100 + 1:.2f}% height {(b[3] - b[1]) / h * 100 + 2:.2f}%"
                    for n, b in enumerate(bars))
    print("  gauge bars ->", css)


def fill_cell():
    """DATA DUMP's cell: a dark socket for a Data Chip (nine-sliced by tileStamp)"""
    s = 384
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    box = (6, 6, s - 6, s - 6)
    Z.paste_col(im, INK, rect_mask((s, s), box, 30))
    Z.paste_col(im, (236, 232, 220), rect_mask((s, s), inset(box, 7), 25))
    Z.paste_col(im, (18, 18, 22), rect_mask((s, s), inset(box, 13), 20))
    tone(im, inset(box, 22), PAPER, .0, .12, "v", 12, 2, .35)
    save_webp(im, os.path.join(FE, "fillup", "cell.webp"), q=90)


def cards():
    """the three intro cards: pop-up windows, the title lettered live on the bar, the copy on the paper body"""
    meta = None
    for name, col, seed in (("feature_card", GREEN, 60), ("feature_card_j", YELLOW, 61), ("feature_card_x", MAGENTA, 62)):
        im, tb, bb = window_art(720, 970, col, title=None, title_h=112, seed=seed, shadow=16, margin=12, line=6,
                                body_tone=(.0, .26), sliver=MAGENTA if col != MAGENTA else CYAN)
        save_webp(im, os.path.join(FE, name + ".webp"), q=88)
        meta = (tb, bb)
    tb, bb = meta
    print(f"  feature cards 720x970: title bar {tb[0] / 720:.4f} {tb[1] / 970:.4f} {tb[2] / 720:.4f} {tb[3] / 970:.4f}; "
          f"body {bb[0] / 720:.4f} {bb[1] / 970:.4f} {bb[2] / 720:.4f} {bb[3] / 970:.4f}")


def plates_small():
    save_webp(torn_slab(1440, 293, seed=11, sliver=GREEN, jag=.045), os.path.join(FE, "banner_box.webp"), q=88)
    save_webp(torn_slab(1400, 585, seed=12, sliver=MAGENTA, jag=.03), os.path.join(FE, "total_bg.webp"), q=88)


def winburst():
    """fx/winburst: 40 frames (640 x 360, 6 across) of a comic burst going off behind the win title - two jagged
    stars slamming out, a ring of halftone, torn scraps flying - in the sheet format the page's spriteFx plays"""
    FW, FH, N, COLS = 640, 360, 40, 6
    sheet = Image.new("RGBA", (FW * COLS, FH * math.ceil(N / COLS)), (0, 0, 0, 0))
    rng = random.Random(21)
    scraps = [dict(a=rng.uniform(0, math.tau), v=rng.uniform(.5, 1.25), s=rng.uniform(9, 26), r=rng.uniform(0, 6.28),
                   w=rng.uniform(-9, 9), c=rng.choice([PAPER, PAPER, GREEN, MAGENTA, INK, YELLOW])) for _ in range(34)]
    S = 2                                                   # supersample
    for f in range(N):
        t = f / (N - 1)
        im = Image.new("RGBA", (FW * S, FH * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        cx, cy = FW * S / 2, FH * S / 2
        grow = 1 - (1 - min(1, t / .28)) ** 3              # the slam out
        fade = max(0, 1 - max(0, t - .5) / .5)
        for (col, spikes, k, rot, seed, delay) in ((MAGENTA, 15, 1.0, .2, 5, .05), (GREEN, 17, .84, 0, 6, 0), (PAPER, 13, .56, .1, 7, .03)):
            g = 1 - (1 - min(1, max(0, t - delay) / .28)) ** 3
            if g <= 0:
                continue
            pts = Z.starburst((FW * S, FH * S), spikes, .6, seed, .2)
            sc = (.18 + .82 * g) * k * (1 + .06 * math.sin(t * 40 + seed))
            ca, sa = math.cos(rot + t * .25), math.sin(rot + t * .25)
            P = [(cx + ((x - cx) * ca - (y - cy) * sa) * sc, cy + ((x - cx) * sa + (y - cy) * ca) * sc) for x, y in pts]
            al = int(255 * fade)
            d.polygon(P, fill=tuple(col) + (al,), outline=INK + (al,))
            d.line(P + [P[0]], fill=INK + (al,), width=5 * S, joint="curve")
        # the scraps
        for s in scraps:
            dist = (1 - (1 - t) ** 2.2) * s["v"] * FW * S * .52
            x = cx + math.cos(s["a"]) * dist
            y = cy + math.sin(s["a"]) * dist * .62 + (t ** 2) * 120 * S * .4
            rot = s["r"] + s["w"] * t
            sz = s["s"] * S * (1 - .3 * t)
            q = [(x + math.cos(rot + a) * sz * (1 if i % 2 else .62), y + math.sin(rot + a) * sz * (1 if i % 2 else .62))
                 for i, a in enumerate((0.3, 1.9, 3.5, 5.0))]
            al = int(255 * max(0, 1 - max(0, t - .6) / .4)) if t > .06 else 0
            if al:
                d.polygon(q, fill=tuple(s["c"]) + (al,), outline=INK + (al,))
        im = im.resize((FW, FH), Image.LANCZOS)
        if fade > 0 and grow > .2:                          # halftone inside the white star
            ht = Z.halftone((FW, FH), 7, 45, None, .0, .5, "r", f)
            a = np.array(im)
            white = (a[..., :3].min(-1) > 225) & (a[..., 3] > 200)
            dots = (np.array(ht) > 128) & white
            a[dots, :3] = INK
            im = Image.fromarray(a, "RGBA")
        sheet.alpha_composite(im, ((f % COLS) * FW, (f // COLS) * FH))
    size = save_webp(sheet, os.path.join(FE, "fx", "winburst.webp"), q=78, alpha_q=85)
    json.dump({"frames": N, "fps": 30, "cols": COLS, "w": FW, "h": FH}, open(os.path.join(FE, "fx", "winburst.json"), "w"))
    return size


def watcher():
    """the Watcher's six faces on one canvas each (the set at the same place in all of them: the swap never jumps)"""
    faces = [I.cut(f"r2_watcher_{i}.png") for i in range(6)]
    W = max(f.width for f in faces) + 8
    H = max(f.height for f in faces) + 8
    for i, f in enumerate(faces):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        im.alpha_composite(f, ((W - f.width) // 2, H - 4 - f.height))        # feet on one line
        save_webp(im, os.path.join(FE, "watcher", f"face_{i}.webp"), q=90)
    json.dump({"w": W, "h": H, "faces": {"idle": 0, "anticipation": 1, "win": 2, "big_win": 3, "bonus": 4, "lose": 5, "glance": 5},
               "screen": [.19, .245, .80, .66]}, open(os.path.join(FE, "watcher", "watcher.json"), "w"))
    print(f"  watcher faces {W}x{H}")


def ui():
    print("ui")
    print("  board_bg", kb(board_bg()))
    save_webp(fit_square("r2_chip_sheet_3.png", 400), os.path.join(FE, "bonus_btn.webp"), q=90)
    jackpots()
    gauge()
    fill_cell()
    cards()
    plates_small()
    print("  winburst", kb(winburst()))
    watcher()
    cur = I.cut("r2_chip_sheet_5.png")
    cur = cur.resize((170, round(170 * cur.height / cur.width)), Image.LANCZOS)
    save_webp(cur, os.path.join(FE, "ui", "cursor.webp"), q=90)
    sig = I.cut("r2_chip_sheet_4.png")
    sig = sig.resize((300, round(300 * sig.height / sig.width)), Image.LANCZOS)
    save_webp(sig, os.path.join(FE, "ui", "signal.webp"), q=90)

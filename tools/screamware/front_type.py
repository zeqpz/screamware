"""install_front.py's `type`, `menu` and `clean` steps: lettering (generated titles cut from their sheets, the
code-drawn numerals and ransom-note alphabet), the Bonus Buy cards, and the removal of High Peaks leftovers."""
import math, os, random, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scipy import ndimage

import zinekit as Z
from zinekit import INK, PAPER, GREEN, MAGENTA, CYAN, VIOLET, YELLOW, RED, save_webp
import install_front as I

FE, RAW, CUT, ART = I.FE, I.RAW, I.CUT, I.ART
kb = I.kb


# ------------------------------------------------------------------ cutting generated sheets
def blobs(path, rows, min_share=.004, pad=10):
    """the stickers of a generated sheet, in reading order (rows top to bottom, left to right)"""
    im = np.array(Image.open(path).convert("RGBA"))
    mask = ndimage.binary_fill_holes(im[..., 3] > 128)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    H, W = mask.shape
    found = []
    for i, s in enumerate(sizes):
        if s < mask.size * min_share:
            continue
        ys, xs = np.where(lab == i + 1)
        found.append((i + 1, xs.min(), ys.min(), xs.max(), ys.max()))
    found.sort(key=lambda b: (int(((b[2] + b[4]) / 2) // (H / rows)), b[1]))
    out = []
    for k, x0, y0, x1, y1 in found:
        x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(W - 1, x1 + pad), min(H - 1, y1 + pad)
        sub = im[y0:y1 + 1, x0:x1 + 1].copy()
        m = lab[y0:y1 + 1, x0:x1 + 1] == k
        sub[..., 3] = np.where(m, np.clip(sub[..., 3].astype(int) * 255 // 250, 0, 255), 0)
        sub[sub[..., 3] == 0, :3] = 0
        out.append(Image.fromarray(sub, "RGBA"))
    return out


def fit_w(im, w):
    return im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def cut_above(im, x0, x1, line, reach=46, reink=9):
    """Sever what sits ON TOP of a logo's letters from them (OUTBREAK's germ stood on the O and the U): in the
    columns x0..x1, walk up from just inside the letters (the line y = line(x) + 40) to the first gap of white and
    clear everything above it. A column with no gap inside `reach` px (a spike drawn into the letter's own outline)
    is cut where its neighbours are - at the lowest gap nearby, so no stub of the spike is left - and the letters'
    top edge is inked again along the cut."""
    a = np.array(im)
    v = a.astype(int)
    white = (v[..., :3].min(-1) > 196) & ((v[..., :3].max(-1) - v[..., :3].min(-1)) < 46)
    ink = (v[..., 3] > 128) & ~white
    gaps = np.full(x1 - x0, np.nan)
    for x in range(x0, x1):
        y0 = int(line(x)) + 40
        if not ink[y0, x]:
            continue                                  # between two letters: nothing to measure here
        for y in range(y0, y0 - reach - 40, -1):
            if not ink[y, x]:
                gaps[x - x0] = y
                break
    ok = ~np.isnan(gaps)
    gaps = np.interp(np.arange(len(gaps)), np.where(ok)[0], gaps[ok])
    gaps = ndimage.uniform_filter(ndimage.maximum_filter(ndimage.median_filter(gaps, 9), 41), 21)
    for x in range(x0, x1):
        g = int(round(gaps[x - x0]))
        a[:g + 1, x, :3] = 255                        # the germ's column becomes the sticker's white
        band = ink[g + 1:g + 1 + reink, x]
        a[g + 1:g + 1 + reink, x, :3] = np.where(band[:, None], np.array(INK, np.uint8)[None, :], a[g + 1:g + 1 + reink, x, :3])
    return Image.fromarray(a, "RGBA")


def lettering_only(im, erode=9, border=22, key=4, tidy=None):
    """Keep a logo's lettering (the letters and their drop block: its biggest inked body) and drop what was drawn
    round it, then give it a fresh die-cut border. Used on OUTBREAK: its first sheet drew pixel creatures too close
    to a known arcade game's, the second drew germs that read as a real virus - neither belongs on a slot."""
    a = np.array(im).astype(int)
    chroma = a[..., :3].max(-1) - a[..., :3].min(-1)
    white = (a[..., :3].min(-1) > 196) & (chroma < 46)
    ink = (a[..., 3] > 128) & ~white
    core = ndimage.binary_erosion(ink, iterations=erode)
    lab, n = ndimage.label(core)
    sizes = ndimage.sum(core, lab, range(1, n + 1))
    seed = lab == (int(np.argmax(sizes)) + 1)
    rec = ndimage.binary_dilation(seed, iterations=erode + 3) & ink
    rec = ndimage.binary_closing(rec, iterations=2)
    if tidy:                                           # stubs left where something was cut off: opened away, there only
        x0, x1, y1 = tidy
        zone = np.zeros_like(rec)
        zone[:y1, x0:x1] = True
        rec = np.where(zone, ndimage.binary_opening(rec, iterations=9), rec)
    keep = ndimage.binary_dilation(rec, iterations=2)
    bord = ndimage.binary_dilation(rec, iterations=border)
    bord = ndimage.binary_fill_holes(bord)
    keyl = ndimage.binary_dilation(bord, iterations=key)
    out = np.zeros_like(a)
    out[keyl] = (*INK, 255)
    out[bord] = (*PAPER, 255)
    src = keep & (a[..., 3] > 128)
    out[src] = a[src]
    out[src, 3] = 255
    res = Image.fromarray(out.astype(np.uint8), "RGBA")
    al = res.getchannel("A").filter(ImageFilter.GaussianBlur(.8))
    res.putalpha(al)
    return res.crop(res.getbbox())


# ------------------------------------------------------------------ win numerals: comic shout digits
NUM_H = 240
NUM_FACE, NUM_SIZE, NUM_SHEAR = "impact", 186, .16


def shout_glyph(ch, colour=GREEN, seed=0, face=NUM_FACE, size=NUM_SIZE):
    fnt = Z.font(face, size)
    l0, t0, r0, b0 = fnt.getbbox("0123456789$")
    pad = 60
    l, t, r, b = fnt.getbbox(ch)
    w = (r - l) + pad * 2 + int(NUM_SHEAR * NUM_H)
    g = Image.new("L", (w, NUM_H), 0)
    base_y = (NUM_H - (b0 - t0)) // 2 - t0 - 8                 # one baseline for all of them
    ImageDraw.Draw(g).text((pad - l + int(NUM_SHEAR * NUM_H * .5), base_y), ch, font=fnt, fill=255)
    g = g.transform(g.size, Image.AFFINE, (1, NUM_SHEAR, -NUM_SHEAR * NUM_H * .5, 0, 1, 0), Image.BICUBIC)
    box = g.getbbox()
    M = 30                                                     # room for outline, drop block and border
    g = g.crop((max(0, box[0] - M), 0, min(w, box[2] + M + 8), NUM_H))
    W = g.width
    o = Z.dilate(g, 7)
    drop = ImageChops.offset(o, 9, 9)
    body = ImageChops.lighter(o, drop)
    bord = Z.rough(Z.dilate(body, 8), 1.2, seed)
    key = Z.dilate(bord, 3)
    im = Image.new("RGBA", (W, NUM_H), (0, 0, 0, 0))
    Z.paste_col(im, INK, key)
    Z.paste_col(im, PAPER, bord)
    Z.paste_col(im, MAGENTA, ImageChops.offset(o, -4, -3))     # off-register sliver past the ink line
    Z.paste_col(im, INK, body)
    Z.paste_col(im, colour, g)
    lev = np.clip((np.mgrid[0:NUM_H, 0:W][0].astype(np.float32) / NUM_H - .42) / .5, 0, 1) * .62
    ht = Z.halftone((W, NUM_H), 9, 45, lev, seed=seed)
    Z.paste_col(im, INK, ImageChops.multiply(ht, g.filter(ImageFilter.MinFilter(3))))
    return Z.add_grain(im, 6, seed)


def numerals():
    names = {"0": "0", "1": "1", "2": "2", "3": "3", "4": "4", "5": "5", "6": "6", "7": "7", "8": "8", "9": "9",
             "$": "dollar", ",": "comma", ".": "dot", "x": "x"}
    tot = 0
    for i, (ch, name) in enumerate(names.items()):
        im = shout_glyph(ch, GREEN, seed=100 + i)
        tot += save_webp(im, os.path.join(FE, "num", name + ".webp"), q=90)
    print("  numerals", len(names), kb(tot))


# ------------------------------------------------------------------ the ransom-note alphabet
LET_H = 240
SCHEMES = [(PAPER, INK, "dots"), (INK, PAPER, "none"), (GREEN, INK, "dots"), (PAPER, INK, "none"), (MAGENTA, INK, "dots"),
           (INK, GREEN, "none"), (PAPER, INK, "lines"), (GREEN, INK, "none"), (INK, PAPER, "dots"), (PAPER, MAGENTA, "none")]
LFACES = ["impact", "georgia", "black", "times", "segoe", "courier", "georgiaz", "trebuc", "impact", "verdana", "timesbi"]


def ransom_glyph(ch, i):
    rng = random.Random(ord(ch) * 13 + 5)
    face = LFACES[(i * 3 + 1) % len(LFACES)]
    bg, fg, tex = SCHEMES[(i * 7 + 2) % len(SCHEMES)]
    size = {"courier": 196, "times": 186, "timesbi": 182, "georgia": 172, "georgiaz": 168, "impact": 176}.get(face, 160)
    gm = Z.text_mask(ch, Z.font(face, size))
    if gm.height > 150:
        k = 150 / gm.height
        gm = gm.resize((max(1, round(gm.width * k)), 150), Image.LANCZOS)
    W = max(gm.width + 58, 128)
    sw, sh = W - 14, LET_H - 34
    pts = [(x + 7, y + 15) for x, y in Z.torn_poly(sw, sh, ord(ch) + 40, inset=.03, step=14, jag=.028, tilt=.07)]
    scrap = Z.poly_mask((W, LET_H), pts)
    im = Image.new("RGBA", (W, LET_H), (0, 0, 0, 0))
    sh_l = Image.new("RGBA", (W, LET_H), INK + (150,))
    sh_l.putalpha(ImageChops.offset(scrap, 5, 6).point(lambda v: int(v * .6)))
    im.alpha_composite(sh_l)
    Z.paste_col(im, INK, Z.dilate(scrap, 2))
    if bg != PAPER:                                              # the paper's torn white edge round a printed scrap
        Z.paste_col(im, PAPER, scrap)
        scrap_in = Z.rough(scrap.filter(ImageFilter.MinFilter(9)), 2.4, ord(ch))
    else:
        scrap_in = scrap
    Z.paste_col(im, bg, scrap_in)
    if tex == "dots":
        ht = Z.halftone((W, LET_H), 9, 45, None, .04, .34 if bg != INK else .16, "v" if i % 2 else "h", i)
        Z.paste_col(im, INK if bg != INK else PAPER, ImageChops.multiply(ht, scrap_in).point(lambda v: int(v * (.9 if bg != INK else .5))))
    elif tex == "lines":
        ln = Image.new("L", (W, LET_H), 0)
        d = ImageDraw.Draw(ln)
        for y in range(0, LET_H, 9):
            d.line([(0, y), (W, y + 6)], fill=90, width=2)
        Z.paste_col(im, INK, ImageChops.multiply(ln, scrap_in))
    gl = Image.new("L", (W, LET_H), 0)
    gl.paste(gm, ((W - gm.width) // 2, (LET_H - gm.height) // 2 + 2))
    gl = gl.rotate(rng.uniform(-5, 5), Image.BICUBIC)
    if fg == PAPER or fg == GREEN:
        pass
    Z.paste_col(im, fg, gl)
    if i % 4 == 1:                                               # a strip of tape over the top edge
        tw, th = int(W * .5), 26
        tape = Image.new("RGBA", (tw, th), (226, 214, 180, 215))
        ImageDraw.Draw(tape).rectangle([0, 0, tw - 1, th - 1], outline=INK + (255,), width=2)
        tape = tape.rotate(rng.uniform(-14, 14), Image.BICUBIC, expand=True)
        im.alpha_composite(tape, (rng.randint(4, max(5, W - tape.width - 4)), 2))
    im = im.rotate(rng.uniform(-3.5, 3.5), Image.BICUBIC)
    return Z.add_grain(im, 8, ord(ch), specks=200)


def alphabet():
    tot = 0
    for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        tot += save_webp(ransom_glyph(ch, i), os.path.join(FE, "letters", ch + ".webp"), q=88)
    print("  ransom letters 26", kb(tot))


def type_():
    print("type")
    t = blobs(os.path.join(RAW, "r3_titles.png"), 2)
    assert len(t) == 4, len(t)
    for im, name in zip(t, ("big_win", "mega_win", "xtreme_win", "total_win")):
        im = fit_w(im, 1400)
        print("  ", name, im.size, kb(save_webp(im, os.path.join(FE, name + ".webp"), q=90)))
    m = blobs(os.path.join(RAW, "r3_modes.png"), 3)
    assert len(m) == 6, len(m)
    ob = Image.open(os.path.join(RAW, "r3_outbreak.png")).convert("RGBA")
    ob = lettering_only(cut_above(ob, 120, 700, lambda x: 378 - .06 * (x - 146)), tidy=(120, 700, 400))
    for im, name in ((m[0], "logo_chance"), (m[1], "logo_fillup"), (ob, "logo_premium_zombie"), (m[3], "logo_nitro"), (m[4], "logo_midnight")):
        im = fit_w(im, 900)
        print("  ", name, im.size, kb(save_webp(im, os.path.join(FE, "menu", name + ".webp"), q=90)))
    # the empty burst: the splash behind a win title (tier_bg keeps its 1600 x 890 box)
    b = m[5]
    box = Image.new("RGBA", (1600, 890), (0, 0, 0, 0))
    k = min(1600 / b.width, 890 / b.height)
    b = b.resize((round(b.width * k), round(b.height * k)), Image.LANCZOS)
    box.alpha_composite(b, ((1600 - b.width) // 2, (890 - b.height) // 2))
    print("   tier_bg", kb(save_webp(box, os.path.join(FE, "tier_bg.webp"), q=88)))
    numerals()
    alphabet()


# ------------------------------------------------------------------ the Bonus Buy cards
def sticker(im, name, cx, cy, w, rot=0):
    s = I.cut(name)
    s = s.resize((w, round(w * s.height / s.width)), Image.LANCZOS)
    if rot:
        s = s.rotate(rot, Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", s.size, (0, 0, 0, 0))
    sh.putalpha(s.getchannel("A").point(lambda v: int(v * .55)))
    im.alpha_composite(sh, (int(cx - s.width / 2) + 8, int(cy - s.height / 2) + 10))
    im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def bolt(d, x0, y0, x1, y1, rng, col, width):
    pts, n = [(x0, y0)], 9
    for i in range(1, n):
        t = i / n
        pts.append((x0 + (x1 - x0) * t + rng.uniform(-38, 38), y0 + (y1 - y0) * t + rng.uniform(-10, 10)))
    pts.append((x1, y1))
    d.line(pts, fill=INK + (255,), width=width + 10, joint="curve")
    d.line(pts, fill=col + (255,), width=width, joint="curve")
    return pts


def menu():
    print("menu")
    city = Image.open(os.path.join(RAW, "r2_bg_city.png")).convert("RGB")
    wall = Image.open(os.path.join(RAW, "r2_bg_wall_cyan.png")).convert("RGB")
    lair = Image.open(os.path.join(RAW, "r2_bg_lair.png")).convert("RGB")
    melt, dump = I.meltdown_plate(), I.datadump_plate()

    def crop(src, box, size, flip=False):
        im = src.crop(box).resize(size, Image.LANCZOS).convert("RGBA")
        return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

    # OVERCLOCK (wide): the hacked city's billboard side, the two scatters it brings more often
    c = crop(city, (1900, 0, 3840, 1091), (960, 540))
    sticker(c, "r2_hi_sheet_4.png", 560, 330, 210, -9)
    sticker(c, "r2_feat_sheet_0.png", 742, 250, 190, 8)
    save_webp(c.convert("RGB"), os.path.join(FE, "menu", "chance.webp"), q=86)
    # MELTDOWN (wide): the violet city under forked lightning, the Glitch Bomb
    c = crop(melt, (0, 420, 1940, 1511), (960, 540), flip=True)
    d = ImageDraw.Draw(c)
    rng = random.Random(4)
    p = bolt(d, 520, -10, 610, 300, rng, (236, 220, 255), 7)
    bolt(d, p[4][0], p[4][1], p[4][0] - 130, p[4][1] + 150, rng, (236, 220, 255), 4)
    bolt(d, 820, -10, 760, 190, rng, (236, 220, 255), 5)
    sticker(c, "r2_hi_sheet_5.png", 640, 372, 230, 7)
    save_webp(c.convert("RGB"), os.path.join(FE, "menu", "nitro.webp"), q=86)
    # DATA DUMP (tall): the wall in warning yellow, the three Data Chips falling
    c = crop(dump, (2500, 75, 3840, 2085), (640, 960))
    sticker(c, "r2_chip_sheet_2.png", 430, 150, 250, 12)
    sticker(c, "r2_chip_sheet_1.png", 215, 300, 270, -10)
    sticker(c, "r2_chip_sheet_0.png", 410, 470, 290, 6)
    save_webp(c.convert("RGB"), os.path.join(FE, "menu", "fillup.webp"), q=86)
    # OUTBREAK (tall): the cyan wall's stack of monitors, the FS scatter
    c = crop(wall, (0, 75, 1340, 2085), (640, 960))
    sticker(c, "r2_hi_sheet_4.png", 400, 290, 330, 7)
    save_webp(c.convert("RGB"), os.path.join(FE, "menu", "premium.webp"), q=86)
    # ZERO DAY (tall): the lair's wall of skull screens, the XFS scatter
    c = crop(lair, (0, 75, 1340, 2085), (640, 960))
    sticker(c, "r2_feat_sheet_0.png", 410, 300, 330, -6)
    save_webp(c.convert("RGB"), os.path.join(FE, "menu", "midnight.webp"), q=86)
    print("  5 cards")


# ------------------------------------------------------------------ High Peaks leftovers
GONE = ["scene/layers", "scene/cloud.webp", "scene/clouds_zombie.webp", "scene/puff.webp", "scene/scene.json",
        "scene/sign_off.webp", "scene/sign_off_l.webp", "scene/sign_off_s.webp", "scene/zsign_off_l.webp", "scene/zsign_off_s.webp",
        "yeti", "fx/flame.webp", "fx/smoke.webp", "fx/smoke_soft.webp", "jackpot/board.webp", "jackpot/grand.webp",
        "jackpot/major.webp", "jackpot/minor.webp", "jackpot/mini.webp", "feature_box.webp", "glacier"] + \
       [f"scene/signpatch_{n}{m}.webp" for n in ("lit", "midnight", "nitro", "zombie") for m in ("", "_m")]


def clean():
    print("clean")
    for rel in GONE:
        p = os.path.join(FE, rel)
        if os.path.isdir(p):
            shutil.rmtree(p)
            print("  removed", rel + "/")
        elif os.path.exists(p):
            os.remove(p)
            print("  removed", rel)

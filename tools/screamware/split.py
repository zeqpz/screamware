"""SCREAMWARE symbols: from a cut sticker to rig parts.

  python tools/screamware/split.py bare [IDS]     strip the white sticker border -> art/screamware/parts/<ID>/bare.png
                                                  (1024 canvas) + qa/bare_<n>.jpg grid sheets + an island table
  python tools/screamware/split.py parts [IDS]    cut bare.png into its parts (PARTS below) -> parts/<ID>/<part>.png,
                                                  parts.json, qa/parts_<n>.jpg (each part tinted)

Why the border comes off: the sticker's white border and keyline are put back on every rendered FRAME
(tools/screamware/pack_sym.py), so the border hugs the moving silhouette - a living sticker - and no part carries a
piece of border that would tear open when it moves.

A part is (name, how, z, pivot, parent, ...):
  how   'rest'              what no other part took
        ('poly', [...])     the art inside a polygon (canvas px)
        ('isle', [x, y])    the alpha island under a point
        ('isles', [[x,y],..]) several islands as one part
  cut   True (default): the part's pixels leave the layer under it and the hole is filled from its surroundings
        (what shows when the part moves); False: an overlay copy, the art under it stays
"""
import json, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CUT = os.path.join(ROOT, "art", "screamware", "cut")
OUT = os.path.join(ROOT, "art", "screamware", "parts")
QA = os.path.join(ROOT, "art", "screamware", "qa")
C = 1024
MARGIN = 56

SRC = {
    "H1": "r2_hi_sheet_0", "H2": "r2_hi_sheet_1", "H3": "r2_hi_sheet_2", "H4": "r2_hi_sheet_3",
    "BS": "r2_hi_sheet_4", "ZP": "r2_hi_sheet_5",
    "DS": "r2_feat_sheet_0", "GP": "r2_feat_sheet_1", "ST": "r2_feat_sheet_2", "GT": "r2_feat_sheet_3",
    "JP": "r2_feat_sheet_4",
    "FDG": "r2_chip_sheet_0", "FDA": "r2_chip_sheet_1", "FDR": "r2_chip_sheet_2",
    "L1": "r2_lo_sheet_0", "L2": "r2_lo_sheet_1", "L3": "r2_lo_sheet_2", "L4": "r2_lo_sheet_3", "L5": "r2_lo_sheet_4",
}
ORDER = ["H1", "H2", "H3", "H4", "L1", "L2", "L3", "L4", "L5", "ZP", "ST", "GT", "GP", "FDG", "FDA", "FDR", "BS", "DS", "JP"]


def strip_border(im):
    """RGBA sticker -> RGBA art without its white border and keyline, and the border's width in px."""
    a = (im[..., 3] > 128).astype(np.uint8)
    a = np.pad(a, 2)
    dt = cv2.distanceTransform(a, cv2.DIST_L2, 5)[2:-2, 2:-2]
    rgb = im[..., :3].astype(int)
    lum = rgb.mean(-1)
    sat = rgb.max(-1) - rgb.min(-1)
    white = (lum > 200) & (sat < 46)
    dark = lum < 120
    bw = None
    for b in range(10, 80):                      # the art's own ink outline: the first ring that is mostly dark
        ring = (dt >= b) & (dt < b + 1)
        if ring.sum() and dark[ring].mean() > .42:
            bw = b
            break
    if bw is None:
        bw = 30
    keep = dt >= bw - 2.5                        # the art's closing: narrow notches still hold border white
    # flood the leftover white from the cut edge inward; it may not squeeze through gaps in an ink line
    w_in = (white & keep).astype(np.uint8)
    w_open = cv2.erode(w_in, np.ones((7, 7), np.uint8))
    seed = (keep & (dt < bw + 3)).astype(np.uint8) & w_open
    n, lab = cv2.connectedComponents(w_open, connectivity=4)
    hit = np.unique(lab[seed > 0])
    hit = hit[hit > 0]
    flood = np.isin(lab, hit).astype(np.uint8)
    flood = cv2.dilate(flood, np.ones((11, 11), np.uint8)) & w_in
    art = keep & ~(flood > 0)
    art = cv2.morphologyEx(art.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    # drop specks
    n, lab, stats, _ = cv2.connectedComponentsWithStats(art.astype(np.uint8), connectivity=8)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] < 120:
            art[lab == i] = False
    out = im.copy()
    al = np.where(art, 255, 0).astype(np.uint8)
    al = cv2.GaussianBlur(al, (0, 0), .8)        # a soft pixel of edge
    al = np.where(cv2.erode(art.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, 255, al)
    out[..., 3] = al
    out[al == 0, :3] = 0
    return out, bw


def to_canvas(art):
    ys, xs = np.nonzero(art[..., 3] > 8)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    sub = Image.fromarray(art[y0:y1, x0:x1])
    s = (C - 2 * MARGIN) / max(sub.size)
    sub = sub.resize((max(1, round(sub.size[0] * s)), max(1, round(sub.size[1] * s))), Image.LANCZOS)
    cv = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    cv.alpha_composite(sub, ((C - sub.size[0]) // 2, (C - sub.size[1]) // 2))
    return cv, s


def islands(arr, min_area=150):
    a = (arr[..., 3] > 60).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(a, connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area >= min_area:
            out.append(dict(i=i, box=[int(x), int(y), int(x + w), int(y + h)], area=int(area), c=[int(cent[i][0]), int(cent[i][1])]))
    out.sort(key=lambda d: -d["area"])
    return out, lab


def grid_view(cv, label, size=768):
    """The canvas on mid grey with a labelled grid every 128 px, for reading coordinates off."""
    bg = Image.new("RGBA", (C, C), (96, 96, 104, 255))
    bg.alpha_composite(cv)
    d = ImageDraw.Draw(bg)
    try:
        f = ImageFont.truetype("arial.ttf", 22)
    except Exception:
        f = ImageFont.load_default()
    for v in range(0, C + 1, 128):
        d.line([(v, 0), (v, C)], fill=(255, 60, 60, 150), width=1)
        d.line([(0, v), (C, v)], fill=(255, 60, 60, 150), width=1)
        d.text((v + 3, 2), str(v), fill=(255, 255, 0, 255), font=f)
        d.text((2, v + 3), str(v), fill=(255, 255, 0, 255), font=f)
    for v in range(64, C, 128):
        d.line([(v, 0), (v, C)], fill=(255, 60, 60, 60), width=1)
        d.line([(0, v), (C, v)], fill=(255, 60, 60, 60), width=1)
    d.text((C - 110, C - 34), label, fill=(0, 255, 255, 255), font=f)
    return bg.convert("RGB").resize((size, size), Image.LANCZOS)


def sheet(views, path, cols=2):
    w, h = views[0].size
    rows = (len(views) + cols - 1) // cols
    s = Image.new("RGB", (cols * w, rows * h), (30, 30, 30))
    for i, v in enumerate(views):
        s.paste(v, ((i % cols) * w, (i // cols) * h))
    s.save(path, quality=88)


def do_bare(ids):
    os.makedirs(QA, exist_ok=True)
    views = []
    for sid in ids:
        im = np.array(Image.open(os.path.join(CUT, SRC[sid] + ".png")).convert("RGBA"))
        art, bw = strip_border(im)
        cv, s = to_canvas(art)
        d = os.path.join(OUT, sid)
        os.makedirs(d, exist_ok=True)
        cv.save(os.path.join(d, "bare.png"))
        isl, _ = islands(np.array(cv))
        json.dump(dict(border_px=round(bw * s, 1), scale=round(s, 4), islands=isl), open(os.path.join(d, "bare.json"), "w"))
        print(sid, "border", round(bw * s, 1), "islands:", " ".join(f"{k['c'][0]},{k['c'][1]}({k['area']})" for k in isl[:14]))
        views.append(grid_view(cv, sid))
    for n in range(0, len(views), 4):
        sheet(views[n:n + 4], os.path.join(QA, f"bare_{n // 4}.jpg"))


# ------------------------------------------------------------------------------------------------ parts
def fill_hole(rgb, alpha_keep, hole):
    """Colour for the pixels of `hole` from what is left around them (inpaint), with the paper's grain put back."""
    src = rgb.copy()
    mask = (hole > 0).astype(np.uint8) * 255
    # do not let transparent black bleed in: push the kept colours out first
    known = (alpha_keep > 0) & (hole == 0)
    if known.sum() == 0:
        return rgb
    filled = cv2.inpaint(src, mask, 5, cv2.INPAINT_TELEA)
    rnd = np.random.default_rng(7)
    grain = rnd.normal(0, 6, rgb.shape[:2])[..., None]
    out = np.clip(filled.astype(float) + grain * (hole[..., None] > 0), 0, 255).astype(np.uint8)
    return out


def poly_mask(pts):
    m = Image.new("L", (C, C), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    return np.array(m) > 0


def do_parts(ids):
    from rigspec import RIG
    views = []
    tints = [(255, 80, 80), (80, 255, 120), (90, 160, 255), (255, 220, 60), (255, 100, 255), (80, 255, 255),
             (255, 150, 60), (170, 120, 255), (200, 255, 90), (255, 255, 255)]
    for sid in ids:
        d = os.path.join(OUT, sid)
        bare = np.array(Image.open(os.path.join(d, "bare.png")).convert("RGBA"))
        info = json.load(open(os.path.join(d, "bare.json")))
        _, lab = islands(bare, 0)
        alpha = bare[..., 3].copy()
        rgb = bare[..., :3].astype(int)
        lum = rgb.mean(-1); sat = rgb.max(-1) - rgb.min(-1)
        free = alpha > 0
        base_rgb = bare[..., :3].copy()
        base_keep = alpha.copy()
        out = []                                  # (name, rgba, z, pivot, parent)
        for old in os.listdir(d):
            if old.endswith(".png") and old != "bare.png":
                os.remove(os.path.join(d, old))

        def isle(pt):
            x, y = pt
            if lab[y, x] == 0:                    # the point may sit in a hole of a thin line: the nearest island
                ys, xs = np.nonzero(lab[max(0, y - 14):y + 15, max(0, x - 14):x + 15])
                assert len(xs), (sid, "no island near", pt)
                k = np.argmin((xs - 14) ** 2 + (ys - 14) ** 2)
                return lab == lab[max(0, y - 14) + ys[k], max(0, x - 14) + xs[k]]
            return lab == lab[y, x]

        def take(name, m, L, pivot=None):
            nonlocal free, base_rgb, base_keep
            if "isles" in L or "each" in L:           # an island takes its own soft fringe with it
                m = m | ((cv2.dilate(m.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & (lab == 0))
            m = m & (alpha > 0) & free
            if L.get("key") == "nopurple":
                purple = (sat > 70) & (rgb[..., 2] > rgb[..., 1] + 30) & (rgb[..., 0] > rgb[..., 1])
                light = m & ~purple & (lum > 105)
                near = cv2.dilate(light.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
                keyed = m & ~purple & (light | (near & (lum <= 105)))
                keyed = cv2.morphologyEx(keyed.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
                rows = np.arange(C)[:, None] >= L.get("key_y", 0)       # the key only below this line (the pole, not the blade)
                m = np.where(rows, keyed, m)
                m &= (alpha > 0) & free
            part = np.zeros_like(bare)
            part[..., :3] = bare[..., :3]
            soft = cv2.GaussianBlur((m * 255).astype(np.uint8), (0, 0), .7)
            part[..., 3] = np.minimum(alpha, np.maximum(soft, (m * 255).astype(np.uint8)))
            part[part[..., 3] == 0, :3] = 0
            free &= ~m
            fill = L.get("fill", "none" if ("isles" in L or "each" in L) else "inpaint")
            hole = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            if fill == "none":
                base_keep[m] = 0
            else:
                stay = (base_keep > 0) & ~hole
                if isinstance(fill, (tuple, list)):
                    base_rgb[hole] = fill
                    rnd = np.random.default_rng(5)
                    g = rnd.normal(0, 5, hole.sum())[:, None]
                    base_rgb[hole] = np.clip(base_rgb[hole].astype(float) + g, 0, 255).astype(np.uint8)
                else:
                    big = cv2.dilate(m.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0     # past the part's own ink edge
                    stay = (base_keep > 0) & ~big
                    base_rgb = fill_hole(base_rgb, stay.astype(np.uint8), big.astype(np.uint8))
                    # painted only where art still stands on both sides of the hole (a pole over a cloak), never
                    # out in the open (a blade against the sky)
                    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71))
                    inside = cv2.morphologyEx(stay.astype(np.uint8), cv2.MORPH_CLOSE, k) > 0
                    base_keep[m & ~inside] = 0
                if L.get("fillpx"):
                    reach = cv2.dilate(stay.astype(np.uint8), np.ones((2 * L["fillpx"] + 1,) * 2, np.uint8)) > 0
                    base_keep[m & ~reach] = 0
            ys, xs = np.nonzero(m)
            c = [int(xs.mean()), int(ys.mean())] if len(xs) else [C // 2, C // 2]
            out.append((name, part, L.get("z", 1), list(pivot or L.get("pivot") or c), L.get("parent", "root"), c))

        for L in RIG[sid]["layers"]:
            if "poly" in L:
                take(L["name"], poly_mask(L["poly"]), L)
            elif "polys" in L:
                m = np.zeros((C, C), bool)
                for q in L["polys"]:
                    m |= poly_mask(q)
                take(L["name"], m, L)
            elif "isles" in L:
                m = np.zeros((C, C), bool)
                for pt in L["isles"]:
                    m |= isle(pt)
                take(L["name"], m, L)
            elif "each" in L:
                for n, pt in enumerate(L["each"]):
                    take(f"{L['name']}{n}", isle(pt), L)
        rest = np.zeros_like(bare)
        rest[..., :3] = base_rgb
        rest[..., 3] = base_keep
        rest[rest[..., 3] == 0, :3] = 0
        out.append(("main", rest, 0, list(RIG[sid]["foot"]), None, list(RIG[sid]["foot"])))
        out.sort(key=lambda o: o[2])
        meta = dict(canvas=C, border_px=info["border_px"], foot=list(RIG[sid]["foot"]), layers=[])
        ov = Image.new("RGBA", (C, C), (60, 60, 66, 255))
        for i, (name, part, z, piv, parent, cen) in enumerate(out):
            Image.fromarray(part).save(os.path.join(d, name + ".png"))
            meta["layers"].append(dict(name=name, z=z, pivot=piv, parent=parent, centre=cen))
            t = tints[i % len(tints)]
            ov.alpha_composite(Image.fromarray(part))
            if name != "main":
                tint = Image.new("RGBA", (C, C), t + (0,))
                tint.putalpha(Image.fromarray((part[..., 3] * .45).astype(np.uint8)))
                ov.alpha_composite(tint)
        dd = ImageDraw.Draw(ov)
        for bi, b in enumerate(RIG[sid]["bones"]):
            t = tints[(bi + 3) % len(tints)]
            if b.get("poly"):
                dd.line([tuple(p) for p in b["poly"]] + [tuple(b["poly"][0])], fill=t + (255,), width=3)
            pts = b.get("chain") or ([b["pivot"]] if b.get("pivot") else [])
            if len(pts) > 1:
                dd.line([tuple(p) for p in pts], fill=(255, 255, 255, 255), width=4)
            for p in pts:
                dd.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], outline=(0, 0, 0, 255), fill=t + (255,))
            if pts:
                dd.text((pts[0][0] + 10, pts[0][1] - 10), b["name"], fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))
        json.dump(meta, open(os.path.join(d, "parts.json"), "w"), indent=1)
        print(sid, [(m["name"], m["z"]) for m in meta["layers"]])
        views.append(ov.convert("RGB").resize((512, 512), Image.LANCZOS))
        under = Image.new("RGBA", (C, C), (60, 60, 66, 255)); under.alpha_composite(Image.fromarray(rest))
        views.append(under.convert("RGB").resize((512, 512), Image.LANCZOS))
    for n in range(0, len(views), 8):
        sheet(views[n:n + 8], os.path.join(QA, f"parts_{n // 8}.jpg"), cols=4)


def do_grid(ids):
    """qa/grid_<A>_<B>.jpg: two symbols a sheet at 1:1 with a labelled grid every 64 px - the only safe way to read
    a point off the art for rigspec.py (a point read off a scaled sheet is off by the sheet's scale)."""
    f = ImageFont.truetype("arial.ttf", 15)

    def view(sid):
        cv = Image.open(os.path.join(OUT, sid, "bare.png")).convert("RGBA")
        bg = Image.new("RGBA", (C, C), (96, 96, 104, 255)); bg.alpha_composite(cv)
        d = ImageDraw.Draw(bg)
        for v in range(0, C + 1, 32):
            col = (255, 60, 60, 170) if v % 128 == 0 else ((255, 60, 60, 90) if v % 64 == 0 else (255, 255, 255, 38))
            d.line([(v, 0), (v, C)], fill=col, width=1); d.line([(0, v), (C, v)], fill=col, width=1)
        for v in range(0, C, 64):
            for w in range(0, C, 256):
                d.text((v + 2, w + 1), str(v), fill=(255, 255, 0, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
                d.text((w + 2, v + 16), str(v), fill=(0, 255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
        d.text((C - 60, C - 24), sid, fill=(255, 255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0, 255))
        return bg.convert("RGB")
    os.makedirs(QA, exist_ok=True)
    for n in range(0, len(ids), 2):
        pair = ids[n:n + 2]
        s = Image.new("RGB", (C * len(pair), C))
        for i, sid in enumerate(pair):
            s.paste(view(sid), (C * i, 0))
        s.save(os.path.join(QA, "grid_" + "_".join(pair) + ".jpg"), quality=85)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    cmd = sys.argv[1]
    ids = sys.argv[2:] or [i for i in ORDER if i != "JP" or cmd == "bare"]
    {"bare": do_bare, "parts": do_parts, "grid": do_grid}[cmd](ids)

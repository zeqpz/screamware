"""SCREAMWARE front-end art kit: the small drawing helpers install_front.py builds the code-drawn pieces from
(xerox paper, halftone, rough ink boxes, torn scraps, pop-up windows, a pixel font). Nothing here calls the image
model. Colours are art/screamware/STYLE.md's.
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

INK = (11, 11, 13)
PAPER = (244, 241, 232)
GREEN = (184, 255, 31)
MAGENTA = (255, 46, 147)
CYAN = (31, 200, 255)
VIOLET = (138, 60, 255)
YELLOW = (255, 227, 18)
RED = (255, 59, 47)
BLUE = (47, 107, 255)
ORANGE = (255, 138, 31)

FONTS = r"C:\Windows\Fonts"
FACE = {"impact": "impact.ttf", "black": "ariblk.ttf", "georgia": "georgiab.ttf", "times": "timesbd.ttf",
        "courier": "courbd.ttf", "consolas": "consolab.ttf", "segoe": "seguibl.ttf", "tahoma": "tahomabd.ttf",
        "trebuc": "trebucbd.ttf", "verdana": "verdanab.ttf", "georgiaz": "georgiaz.ttf", "timesbi": "timesbi.ttf"}


def font(face, size):
    return ImageFont.truetype(os.path.join(FONTS, FACE[face]), int(size))


def grain(size, amount=10, seed=1, mono=True):
    """photocopy grain: a noise layer to add to a picture (int16 array, HxWx1 or HxWx3)"""
    rng = np.random.default_rng(seed)
    h, w = size[1], size[0]
    n = rng.normal(0, amount, (h, w, 1 if mono else 3))
    return n


def add_grain(im, amount=9, seed=1, specks=0):
    """grain over the RGB of an RGB/RGBA picture; specks: toner specks per megapixel"""
    a = np.array(im).astype(np.float32)
    n = grain(im.size, amount, seed)
    a[..., :3] = np.clip(a[..., :3] + n, 0, 255)
    out = Image.fromarray(a.astype(np.uint8), im.mode)
    if specks:
        rng = random.Random(seed)
        d = ImageDraw.Draw(out)
        for _ in range(int(specks * im.size[0] * im.size[1] / 1e6)):
            x, y = rng.randrange(im.size[0]), rng.randrange(im.size[1])
            r = rng.choice([1, 1, 1, 2])
            c = rng.choice([INK, INK, PAPER])
            d.ellipse((x, y, x + r, y + r), fill=c + ((255,) if im.mode == "RGBA" else ()))
    return out


def halftone(size, pitch=10, angle=45, level=None, lo=0.0, hi=1.0, direction="v", seed=0, jitter=.04):
    """A Ben-Day dot screen as an L mask (255 = ink dot). level: None -> a ramp from lo to hi across `direction`
    ("v" top->bottom, "h" left->right, "r" centre->edge), or a float for a flat tone, or an HxW array 0..1."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    if level is None:
        if direction == "v":
            t = yy / max(1, h - 1)
        elif direction == "h":
            t = xx / max(1, w - 1)
        else:
            t = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / 1.2
        lev = lo + (hi - lo) * np.clip(t, 0, 1)
    elif isinstance(level, (int, float)):
        lev = np.full((h, w), float(level), np.float32)
    else:
        lev = level.astype(np.float32)
    a = math.radians(angle)
    u = (xx * math.cos(a) + yy * math.sin(a)) / pitch
    v = (-xx * math.sin(a) + yy * math.cos(a)) / pitch
    du, dv = u - np.round(u), v - np.round(v)
    d = np.hypot(du, dv)                       # 0 at a dot's centre, .707 at a cell corner
    rad = np.sqrt(np.clip(lev, 0, 1) / math.pi) * 1.25   # dot radius for that coverage (cells of side 1)
    if jitter:
        rng = np.random.default_rng(seed)
        rad = rad * (1 + rng.normal(0, jitter, (h, w)).astype(np.float32))
    m = np.clip((rad - d) * pitch * 1.4 + .5, 0, 1)
    return Image.fromarray((m * 255).astype(np.uint8), "L")


def rough(mask, amount=1.6, seed=0, blur=1.1):
    """an ink edge: wobble an L mask's outline (displace by blurred noise) so it reads brushed, not vector"""
    w, h = mask.size
    rng = np.random.default_rng(seed)
    n = Image.fromarray((rng.random((h // 6 + 2, w // 6 + 2)) * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC)
    n = n.filter(ImageFilter.GaussianBlur(2))
    m = np.array(mask.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32)
    m = m + (np.array(n).astype(np.float32) - 128) * amount * .55
    out = Image.fromarray((np.clip((m - 128) * 6 + 128, 0, 255)).astype(np.uint8), "L")
    out = ImageChops.darker(out, mask.filter(ImageFilter.MaxFilter(9)))       # it wobbles; it never throws islands
    return ImageChops.lighter(out, mask.filter(ImageFilter.MinFilter(9)))     # ... nor eats holes in the middle


def torn_poly(w, h, seed=0, inset=.04, step=16, jag=.035, tilt=.05):
    """a torn scrap's outline inside a w x h box: a quad with tilted sides and ragged edges"""
    rng = random.Random(seed)
    ix, iy = w * inset, h * inset
    c = [(ix + rng.uniform(0, w * tilt), iy + rng.uniform(0, h * tilt)),
         (w - ix - rng.uniform(0, w * tilt), iy + rng.uniform(0, h * tilt)),
         (w - ix - rng.uniform(0, w * tilt), h - iy - rng.uniform(0, h * tilt)),
         (ix + rng.uniform(0, w * tilt), h - iy - rng.uniform(0, h * tilt))]
    pts = []
    for i in range(4):
        (x0, y0), (x1, y1) = c[i], c[(i + 1) % 4]
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / step))
        nx, ny = (y1 - y0), -(x1 - x0)
        ln = math.hypot(nx, ny) or 1
        nx, ny = nx / ln, ny / ln
        ragged = rng.random() < .75        # a scissor-cut side now and then
        for k in range(n):
            t = k / n
            j = rng.uniform(-1, 1) * jag * min(w, h) * (1 if ragged else .12)
            pts.append((x0 + (x1 - x0) * t + nx * j, y0 + (y1 - y0) * t + ny * j))
    return pts


def poly_mask(size, pts, ss=3):
    w, h = size
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return m.resize((w, h), Image.LANCZOS)


def paste_col(dst, colour, mask, offset=(0, 0)):
    """paint a flat colour through an L mask onto an RGBA picture"""
    layer = Image.new("RGBA", mask.size, tuple(colour) + (255,))
    layer.putalpha(mask)
    dst.alpha_composite(layer, offset)


def dilate(mask, r):
    return mask.filter(ImageFilter.MaxFilter(int(r) * 2 + 1)) if r >= 1 else mask


def text_mask(txt, fnt, pad=0, shear=0.0, stroke=0):
    """an L mask of one line of text, cropped tight (+pad); shear: italic slant (x += shear * y)"""
    l, t, r, b = fnt.getbbox(txt, stroke_width=stroke)
    w, h = r - l + 8, b - t + 8
    m = Image.new("L", (w + int(abs(shear) * h) + 8, h), 0)
    ImageDraw.Draw(m).text((4 - l + (int(abs(shear) * h) if shear > 0 else 0), 4 - t), txt, font=fnt, fill=255, stroke_width=stroke, stroke_fill=255)
    if shear:
        m = m.transform(m.size, Image.AFFINE, (1, shear, -shear * h if shear > 0 else 0, 0, 1, 0), Image.BICUBIC)
    box = m.getbbox()
    m = m.crop(box) if box else m
    if pad:
        out = Image.new("L", (m.width + 2 * pad, m.height + 2 * pad), 0)
        out.paste(m, (pad, pad))
        m = out
    return m


# ---- a 5x7 pixel font (title bars, pop-up buttons): drawn here so no font file ships ----
PIX = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01111 10000 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    ".": "00000 00000 00000 00000 00000 01100 01100", "!": "00100 00100 00100 00100 00100 00000 00100",
    "?": "01110 10001 00001 00010 00100 00000 00100", "-": "00000 00000 00000 11111 00000 00000 00000",
    "_": "00000 00000 00000 00000 00000 00000 11111", ":": "00000 01100 01100 00000 01100 01100 00000",
    "+": "00000 00100 00100 11111 00100 00100 00000", "/": "00001 00001 00010 00100 01000 10000 10000",
    "%": "11001 11010 00010 00100 01000 01011 10011", "X2": "", " ": "00000 00000 00000 00000 00000 00000 00000",
}


def pixel_text(txt, px, colour=INK, gap=1):
    """one line in the 5x7 pixel font, each pixel `px` screen px; returns an RGBA picture cropped to the text"""
    cols = sum(5 + gap for _ in txt) - gap
    im = Image.new("RGBA", (max(1, cols * px), 7 * px), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 0
    for ch in txt.upper():
        rows = PIX.get(ch, PIX["?"]).split()
        for ry, row in enumerate(rows):
            for cx, bit in enumerate(row):
                if bit == "1":
                    d.rectangle((x + cx * px, ry * px, x + (cx + 1) * px - 1, (ry + 1) * px - 1), fill=tuple(colour) + (255,))
        x += (5 + gap) * px
    return im


def starburst(size, spikes=18, inner=.62, seed=0, jitter=.22, squash=1.0):
    """a comic explosion outline (points) centred in size"""
    rng = random.Random(seed)
    w, h = size
    cx, cy = w / 2, h / 2
    pts = []
    for i in range(spikes * 2):
        a = math.pi * 2 * i / (spikes * 2) + rng.uniform(-.04, .04)
        r = 1.0 if i % 2 == 0 else inner
        r *= 1 + rng.uniform(-jitter, jitter) * (1 if i % 2 == 0 else .5)
        pts.append((cx + math.cos(a) * r * w * .48, cy + math.sin(a) * r * h * .48 * squash))
    return pts


def save_webp(im, path, q=90, alpha_q=100, method=6, lossless=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if lossless:
        im.save(path, "WEBP", lossless=True, method=method)
    else:
        im.save(path, "WEBP", quality=q, alpha_quality=alpha_q, method=method)
    return os.path.getsize(path)


def recolour_spot(rgb, src_hue, dst, width=38, dark=1.0, paper=(1, 1, 1)):
    """Move one printed spot colour to another, leaving ink and paper alone: pixels whose hue is within `width`
    degrees of src_hue (and saturated enough to be the spot, not the cream paper) take dst's hue and saturation at
    their own brightness. dark: the whole plate darkened by this; paper: a tint multiplied into the rest."""
    a = rgb.astype(np.float32) / 255
    mx, mn = a.max(-1), a.min(-1)
    c = mx - mn
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    hue = np.zeros_like(mx)
    m = c > 1e-5
    rm = m & (mx == r); gm = m & (mx == g) & ~rm; bm = m & ~rm & ~gm
    hue[rm] = ((g - b)[rm] / c[rm]) % 6
    hue[gm] = (b - r)[gm] / c[gm] + 2
    hue[bm] = (r - g)[bm] / c[bm] + 4
    hue *= 60
    sat = np.where(mx > 1e-5, c / np.maximum(mx, 1e-5), 0)
    dh = np.abs(((hue - src_hue + 180) % 360) - 180)
    k = np.clip((width - dh) / (width * .35), 0, 1) * np.clip((sat - .2) / .25, 0, 1)
    d = np.array(dst, np.float32) / 255
    d = d / d.max()
    # the spot at this pixel's brightness; how strongly it is the spot (its saturation against the source's)
    tgt = mx[..., None] * (1 - (1 - d[None, None, :]) * np.clip(sat / .85, 0, 1)[..., None])
    out = a * (1 - k[..., None]) * np.array(paper, np.float32)[None, None, :] + tgt * k[..., None]
    return (np.clip(out * dark, 0, 1) * 255).astype(np.uint8), k

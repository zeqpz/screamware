"""SCREAMWARE lobby art for engine.io: a BACKGROUND and a FOREGROUND, the way the studio's Media Editor builds a tile
(owner, 2026-11-30: every Stake poster is a foreground + a background, eye-grabbing, bright colours, dopamine).

    python tools/screamware/poster.py            -> media/bg_16x9.png (3840x2160), media/bg_3x4.png (3072x4096),
                                                    media/fg_screamer.png (transparent), media/cover_16x9.png|.jpg,
                                                    media/cover_3x4.png|.jpg (the two put together, to judge them)

No image model (the OpenRouter account was empty): everything is the game's own art.
  * FOREGROUND, one main character: the Screamer, mid-scream, rendered from his Blender rig with his layers upscaled
    x4 (tools/screamware/up4.py; art/screamware/poster/fg_raw_f10.png), with the game's white sticker border.
  * BACKGROUND, no text, bright to every edge: a comic sunburst in hot magenta and pink, a jagged yellow burst where
    the hero stands, halftone dots, lightning, pop-up windows, pixel confetti, sparkles - and the game's stickers
    thrown out of the burst (art/screamware/poster/stickers, upscaled from art/screamware/cut).
"""
import math, os, random, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(ROOT, "art", "screamware", "poster")
MEDIA = os.path.join(ROOT, "media")
MAG, PINK, HOT, YEL, LEM, GRN, CY, INK, PAPER, VIO, ORG = ("#FF2E93", "#FF6FB5", "#FF4FA3", "#FFE312", "#FFF7A6", "#B8FF1F",
                                                            "#1FC8FF", "#0B0B0D", "#FFFDF2", "#8A3CFF", "#FF8A1F")
SS = 2          # vector shapes are drawn this many times too big, then scaled down (smooth edges)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def star(cx, cy, r_out, r_in, n, rnd, jag=.14, rot=0.0):
    pts = []
    for i in range(n * 2):
        r = (r_out if i % 2 == 0 else r_in) * (1 + rnd.uniform(-jag, jag))
        a = rot + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def bolt_pts(cx, cy, s, ang):
    base = [(-.18, -1), (.42, -.12), (.08, -.08), (.36, 1), (-.46, .04), (-.06, 0)]
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s) for x, y in base]


def spark_pts(cx, cy, r, rot=0.0):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * .2
        a = rot + i * math.pi / 4
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def halftone(img, focus, col, r0, r1, pitch, max_r=.62):
    """Ben-Day dots that grow with the distance from the focus (r0: none, r1: full), drawn exactly (soft edge)."""
    W, H = img.size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # a grid turned 30 degrees, like print
    a = math.radians(30)
    u = xx * math.cos(a) + yy * math.sin(a)
    v = -xx * math.sin(a) + yy * math.cos(a)
    du = (u / pitch - np.floor(u / pitch) - .5) * pitch
    dv = (v / pitch - np.floor(v / pitch) - .5) * pitch
    d = np.sqrt(du * du + dv * dv)
    dist = np.sqrt((xx - focus[0]) ** 2 + (yy - focus[1]) ** 2)
    t = np.clip((dist - r0) / max(1.0, r1 - r0), 0, 1)
    rad = t * pitch * max_r
    al = np.clip(rad - d + .7, 0, 1) * (rad > .6)
    arr = np.asarray(img).astype(np.float32)
    c = np.array(rgb(col), np.float32)
    arr = arr * (1 - al[..., None]) + c * al[..., None]
    return Image.fromarray(arr.astype(np.uint8))


def window_layer(w, h, bar, rnd):
    """A little retro pop-up window, in ink: title bar in `bar`, three buttons, a warning triangle, two blank lines."""
    s = SS
    L = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    lw = max(6, w // 40) * s
    d.rectangle([0, 0, w * s - 1, h * s - 1], fill=PAPER, outline=INK, width=lw)
    bh = int(h * .22) * s
    d.rectangle([lw // 2, lw // 2, w * s - lw // 2, bh], fill=bar, outline=INK, width=lw)
    for k in range(3):
        x1 = w * s - lw - k * int(bh * .78) - int(bh * .12)
        d.rectangle([x1 - int(bh * .6), lw + int(bh * .12), x1, bh - int(bh * .2)], fill=PAPER, outline=INK, width=max(3, lw // 2))
    cx, cy, r = int(w * s * .27), int(h * s * .62), int(h * s * .24)
    d.polygon([(cx, cy - r), (cx + r, cy + r * .8), (cx - r, cy + r * .8)], fill=YEL, outline=INK)
    d.line([(cx, cy - r), (cx + r, cy + r * .8), (cx - r, cy + r * .8), (cx, cy - r)], fill=INK, width=lw, joint="curve")
    d.rectangle([cx - lw // 2, cy - r * .35, cx + lw // 2, cy + r * .3], fill=INK)
    d.rectangle([cx - lw // 2, cy + r * .45, cx + lw // 2, cy + r * .62], fill=INK)
    for k in range(2):
        y = int(h * s * (.5 + .2 * k))
        d.rectangle([int(w * s * .5), y, int(w * s * (.9 - .15 * k)), y + lw], fill=INK)
    return L.resize((w, h), Image.LANCZOS)


# No wording on lobby art (owner rule; Engine puts the title on the tile itself): the letters some stickers carry
# (ALL on the gold key, FS / XFS on the monitors) are painted out. box = where they are, in fractions of the sticker.
NO_TEXT = {"r2_feat_sheet_3": ((.28, .16, .985, .74), False), "r2_hi_sheet_4": ((.44, .66, .70, .82), False),
           "r2_feat_sheet_0": ((.36, .64, .84, .92), True)}


def sticker(name):
    im = Image.open(os.path.join(P, "stickers", name + ".png")).convert("RGBA")
    if name not in NO_TEXT:
        return im
    (x0, y0, x1, y1), light = NO_TEXT[name]
    arr = np.asarray(im).copy()
    W, H = im.size
    bx = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
    sub = arr[bx[1]:bx[3], bx[0]:bx[2], :3]
    lum = sub.astype(np.float32).mean(-1)
    m = ((lum > 185) if light else (lum < 72)).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        edge = x <= 1 or y <= 1 or x + w >= m.shape[1] - 1 or y + h >= m.shape[0] - 1      # part of an outline: not a letter
        if not edge and area > (W * H) * 2e-5 and h > H * .03:
            keep[lab == i] = 1
    keep = cv2.dilate(keep, np.ones((max(3, W // 150),) * 2, np.uint8))
    filled = cv2.inpaint(np.ascontiguousarray(sub), keep * 255, max(4, W // 160), cv2.INPAINT_TELEA)
    rnd = np.random.default_rng(3)
    grain = rnd.normal(0, 5, sub.shape[:2])[..., None] * keep[..., None]
    arr[bx[1]:bx[3], bx[0]:bx[2], :3] = np.clip(filled.astype(np.float32) + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def paste_rot(dst, layer, cx, cy, ang, shadow=(26, 30), sh_alpha=110):
    """A layer turned and dropped on the picture with a hard comic shadow."""
    L = layer.rotate(ang, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - L.size[0] / 2), int(cy - L.size[1] / 2)
    if shadow:
        sh = Image.new("RGBA", L.size, rgb(INK) + (0,))
        sh.putalpha(L.getchannel("A").point(lambda v: v * sh_alpha // 255))
        dst.alpha_composite(sh, (max(0, x + shadow[0]), max(0, y + shadow[1])), (max(0, -(x + shadow[0])), max(0, -(y + shadow[1]))))
    sx, sy = max(0, -x), max(0, -y)
    if sx < L.size[0] and sy < L.size[1]:
        dst.alpha_composite(L, (max(0, x), max(0, y)), (sx, sy))


def background(W, H, focus, things, seed, calm_bottom=0.0):
    """things: [(sticker file, x, y, size, angle)] in fractions of W / H / the short side."""
    rnd = random.Random(seed)
    fx, fy = focus[0] * W, focus[1] * H
    S = min(W, H)
    far = math.hypot(W, H) * 1.2
    v = Image.new("RGB", (W * SS, H * SS), MAG)
    d = ImageDraw.Draw(v)
    F = (fx * SS, fy * SS)
    # the sunburst: rays of two pinks, a few in yellow, uneven like a comic's
    n = 34
    a0 = rnd.uniform(0, math.pi)
    edges = sorted(a0 + (i + rnd.uniform(-.28, .28)) * math.tau / n for i in range(n))
    for i in range(n):
        a, b = edges[i], edges[(i + 1) % n] + (math.tau if i == n - 1 else 0)
        col = PINK if i % 2 else MAG
        if i % 7 == 3:
            col = "#FF9CCB"
        d.polygon([F, (F[0] + far * SS * math.cos(a), F[1] + far * SS * math.sin(a)), (F[0] + far * SS * math.cos(b), F[1] + far * SS * math.sin(b))], fill=col)
    # the bursts where the hero stands: ink, yellow, lemon, white
    R = S * .47 * SS
    rb = random.Random(seed + 5)
    d.polygon(star(F[0] + R * .035, F[1] + R * .05, R * 1.10, R * .80, 19, random.Random(seed + 1), .10), fill=INK)
    d.polygon(star(F[0], F[1], R * 1.04, R * .76, 19, random.Random(seed + 1), .10), fill=YEL)
    d.polygon(star(F[0], F[1], R * .80, R * .56, 17, random.Random(seed + 2), .12, .2), fill=LEM)
    d.polygon(star(F[0], F[1], R * .52, R * .36, 15, random.Random(seed + 3), .12, .5), fill="#FFFFFF")
    # speed lines flying out past the burst
    for k in range(64):
        a = rb.uniform(0, math.tau)
        r1, r2 = R * rb.uniform(1.12, 1.5), R * rb.uniform(1.6, 2.6)
        wdt = rb.uniform(.004, .012)
        col = rb.choice((PAPER, PAPER, YEL, CY))
        d.polygon([(F[0] + r1 * math.cos(a), F[1] + r1 * math.sin(a)),
                   (F[0] + r2 * math.cos(a - wdt), F[1] + r2 * math.sin(a - wdt)),
                   (F[0] + r2 * math.cos(a + wdt), F[1] + r2 * math.sin(a + wdt))], fill=col)
    bg = v.resize((W, H), Image.LANCZOS)
    # print dots: lemon on the pinks out toward the edges, magenta on the yellow burst's rim
    bg = halftone(bg, (fx, fy), LEM, S * .62, far * .62, S * .020, .46)
    bg = bg.convert("RGBA")
    # lightning, sparkles, pixel confetti, pop-up windows: drawn big, on a layer of their own
    lay = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ring = lambda lo, hi: (lambda a, r: (fx + r * math.cos(a), fy + r * math.sin(a) * (H / W if W > H else 1)))(rb.uniform(0, math.tau), S * rb.uniform(lo, hi))
    inside = lambda x, y, m=.03: W * m < x < W * (1 - m) and H * m < y < H * (1 - m - calm_bottom)
    made = 0
    while made < 9:                                                   # bolts
        x, y = ring(.50, 1.05)
        if not inside(x, y, .05):
            continue
        s, ang = S * rb.uniform(.07, .12), rb.uniform(-.6, .6) + math.atan2(y - fy, x - fx) - math.pi / 2
        ld.polygon(bolt_pts(x * SS + s * .12 * SS, y * SS + s * .14 * SS, s * 1.16 * SS, ang), fill=INK)
        ld.polygon(bolt_pts(x * SS, y * SS, s * 1.16 * SS, ang), fill=INK)
        ld.polygon(bolt_pts(x * SS, y * SS, s * SS, ang), fill=rb.choice((YEL, YEL, GRN, CY)))
        made += 1
    made = 0
    while made < 150:                                                 # confetti: square pixels
        x, y = ring(.42, 1.25)
        if not inside(x, y, 0):
            continue
        s = S * rb.uniform(.006, .017)
        col = rb.choice((PAPER, YEL, CY, GRN, INK, PAPER))
        ld.rectangle([(x - s) * SS, (y - s) * SS, (x + s) * SS, (y + s) * SS], fill=col, outline=INK if col != INK else None, width=max(2, int(S * .0018 * SS)))
        made += 1
    made = 0
    while made < 26:                                                  # sparkles
        x, y = ring(.40, 1.15)
        if not inside(x, y, .02):
            continue
        r = S * rb.uniform(.018, .05)
        ld.polygon(spark_pts(x * SS, y * SS, r * 1.28 * SS, rb.uniform(0, .5)), fill=INK)
        ld.polygon(spark_pts(x * SS, y * SS, r * SS, 0), fill="#FFFFFF")
        made += 1
    bg.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    for k, (wx, wy, ws, ang, bar) in enumerate(things.get("windows", [])):
        wl = window_layer(int(S * ws), int(S * ws * .66), bar, rb)
        paste_rot(bg, wl, wx * W, wy * H, ang, (int(S * .012), int(S * .014)))
    # the game's stickers, thrown out of the burst
    for name, x, y, size, ang in things["stickers"]:
        im = sticker(name)
        k = S * size / max(im.size)
        im = im.resize((max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k))), Image.LANCZOS)
        paste_rot(bg, im, x * W, y * H, ang, (int(S * .014), int(S * .018)), 120)
    out = bg.convert("RGB")
    # punch: a touch more saturation and contrast
    hsv = cv2.cvtColor(np.asarray(out), cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.06, 0, 255)
    return Image.fromarray(cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB))


def foreground(frame="fg_raw_f10.png", border=.034, key=.007, shadow=.022):
    """The Screamer as a die-cut sticker: white border, ink keyline, and a hard ink shadow under him."""
    art = np.asarray(Image.open(os.path.join(P, frame)).convert("RGBA")).astype(np.float32) / 255
    a = art[..., 3]
    ys, xs = np.nonzero(a > .05)
    pad = int(max(art.shape[:2]) * .09)
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(art.shape[0], ys.max() + pad), max(0, xs.min() - pad), min(art.shape[1], xs.max() + pad)
    art = art[y0:y1, x0:x1]; a = art[..., 3]
    S = max(art.shape[:2])
    solid = (a > .3).astype(np.uint8)
    dist = cv2.distanceTransform(1 - solid, cv2.DIST_L2, 5)
    bw, kw = border * S, key * S
    white = np.clip(bw + .5 - dist, 0, 1)
    keyl = np.clip(bw + kw + .5 - dist, 0, 1)
    out = np.zeros_like(art)
    out[..., :3] = np.array(rgb(INK)) / 255; out[..., 3] = keyl
    for layer_rgb, al in ((np.array(rgb("#FFFFFF")) / 255, white), (None, None)):
        if layer_rgb is None:
            src_rgb, sa = art[..., :3], a
        else:
            src_rgb, sa = np.broadcast_to(layer_rgb, art[..., :3].shape), al
        oa = sa + out[..., 3] * (1 - sa)
        out[..., :3] = (src_rgb * sa[..., None] + out[..., :3] * (out[..., 3] * (1 - sa))[..., None]) / np.maximum(oa, 1e-6)[..., None]
        out[..., 3] = oa
    st = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    off = int(shadow * S)
    canvas = Image.new("RGBA", (st.size[0] + off, st.size[1] + off), (0, 0, 0, 0))
    sh = Image.new("RGBA", st.size, rgb(INK) + (0,)); sh.putalpha(st.getchannel("A"))
    canvas.alpha_composite(sh, (off, off))
    canvas.alpha_composite(st, (0, 0))
    bb = canvas.getbbox()
    return canvas.crop(bb)


def cover(bg, fg, focus, height):
    """The two put together, the hero `height` of the picture's height, centred on the focus."""
    out = bg.convert("RGBA")
    k = bg.size[1] * height / fg.size[1]
    f = fg.resize((round(fg.size[0] * k), round(fg.size[1] * k)), Image.LANCZOS)
    out.alpha_composite(f, (round(focus[0] * bg.size[0] - f.size[0] / 2), round(focus[1] * bg.size[1] - f.size[1] / 2)))
    return out.convert("RGB")


WIDE = dict(
    stickers=[
        ("r2_feat_sheet_3", .115, .30, .34, 16),      # the gold ALL key
        ("r2_hi_sheet_5", .135, .76, .36, -14),       # glitch bomb
        ("r2_hi_sheet_1", .875, .27, .34, -12),       # brain in a jar
        ("r2_hi_sheet_3", .865, .76, .36, 12),        # chatter teeth
        ("r2_hi_sheet_4", .285, .13, .25, -9),        # FS scream screen
        ("r2_feat_sheet_0", .715, .12, .24, 10),      # XFS death screen
        ("r2_lo_sheet_2", .265, .90, .20, 10),        # pixel skull
        ("r2_lo_sheet_1", .735, .90, .20, -10),       # heart-eyed ghost
        ("r2_chip_sheet_0", .035, .52, .17, -20),     # data chips
        ("r2_chip_sheet_1", .965, .52, .17, 20),
        ("r2_lo_sheet_0", .43, .045, .13, 14),        # floppy
        ("r2_lo_sheet_4", .57, .955, .13, -14),       # hourglass
    ],
    windows=[(.045, .11, .17, 12, CY), (.955, .93, .17, -10, GRN), (.955, .09, .14, -16, YEL), (.04, .93, .15, 9, CY)],
)
TALL = dict(
    stickers=[
        ("r2_feat_sheet_3", .17, .115, .34, 14),      # the gold ALL key
        ("r2_hi_sheet_1", .83, .115, .33, -12),       # brain in a jar
        ("r2_hi_sheet_4", .50, .050, .24, -4),        # FS scream screen
        ("r2_lo_sheet_2", .115, .345, .21, -10),      # pixel skull
        ("r2_feat_sheet_0", .885, .350, .23, 12),     # XFS death screen
        ("r2_hi_sheet_5", .165, .600, .34, -14),      # glitch bomb (kept off the edge: no dark edges)
        ("r2_hi_sheet_3", .850, .605, .35, 12),       # chatter teeth
        ("r2_lo_sheet_1", .280, .740, .20, 10),       # heart-eyed ghost
        ("r2_chip_sheet_0", .720, .745, .18, -16),    # data chips
        ("r2_chip_sheet_1", .500, .775, .16, 6),
    ],
    windows=[(.33, .235, .19, -12, CY), (.69, .24, .18, 11, GRN), (.07, .805, .17, 12, YEL), (.94, .81, .17, -12, CY)],
)

if __name__ == "__main__":
    os.makedirs(MEDIA, exist_ok=True)
    look = Image.new("RGB", (1500, 500), (255, 46, 147))
    for i, nm in enumerate(NO_TEXT):
        t = sticker(nm); t.thumbnail((480, 480)); look.paste(t, (10 + i * 500, 10), t)
    look.save(os.path.join(P, "_notext_look.jpg"), quality=88)
    fg = foreground()
    fg.save(os.path.join(MEDIA, "fg_screamer.png"))
    print("fg", fg.size)
    for name, (W, H), focus, things, height, calm in (("16x9", (3840, 2160), (.5, .53), WIDE, .93, 0.0),
                                                     ("3x4", (3072, 4096), (.5, .42), TALL, .60, .16)):
        bg = background(W, H, focus, things, 7, calm)
        bg.save(os.path.join(MEDIA, f"bg_{name}.png"))
        c = cover(bg, fg, focus, height)
        c.save(os.path.join(MEDIA, f"cover_{name}.png"))
        c.save(os.path.join(MEDIA, f"cover_{name}.jpg"), quality=90)
        g = np.asarray(bg.convert("L")).astype(float)
        e = int(min(W, H) * .02)
        print(name, bg.size, "edge brightness (0-255): top %.0f bottom %.0f left %.0f right %.0f, whole %.0f" %
              (g[:e].mean(), g[-e:].mean(), g[:, :e].mean(), g[:, -e:].mean(), g.mean()))
        c.resize((W // 4, H // 4), Image.LANCZOS).save(os.path.join(P, f"_cover_{name}_look.jpg"), quality=88)
        # how it reads in a lobby: the cover as a thumbnail, and the background on its own
        c.resize((320, round(320 * H / W)), Image.LANCZOS).save(os.path.join(P, f"_thumb_{name}.png"))
        bg.resize((W // 6, H // 6), Image.LANCZOS).save(os.path.join(P, f"_bg_{name}_look.jpg"), quality=86)

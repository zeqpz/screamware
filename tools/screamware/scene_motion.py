"""SCREAMWARE: the data and cut-outs behind the moving scenery of frontend/scenelife.js (2026-12-01, owner: "make the
background more dynamic and less static"; the Engine reviewer's bar names "a fully static background").

    python tools/screamware/scene_motion.py            build frontend/assets/scene/life2.json + motion_<scene>.webp + sky_city.webp
    python tools/screamware/scene_motion.py debug OUT  also draw every point / curve / box over each plate into OUT (to check them)

Everything that moves is placed on the plate's own drawing, so its coordinates were read off 1:1 crops of the plates
with a labelled pixel grid (never off a scaled-down picture) and are kept here, in plate px (3840 x 2160 - the bonus
plates are 2560 x 1440 and are read in the same 3840 units). Some are FOUND rather than typed: the city's sky (what may
be drawn behind the billboard, the poles and the roofs), the far city / bridge lights, the lair's rack LEDs, the
starbursts' and bolts' spot-colour shapes.

The cut-outs (atlas motion_<scene>.webp, half the plate's size - the scene canvas is never drawn above 1920 across):
  city   bill / bill_r / bill_gb   the billboard's own pixels, and its red and its green+blue channels (the RGB split)
  wall   eye_clean / eye_iris      the giant eye with its iris painted out, and the iris (it looks around over it)
         tv_clean / tv_iris        the same for the eye on the second CRT
         burst*, bolt (+ _ring)    the spot-colour shapes of the starbursts and the bolt, and an outline of each
  lair   lamp<n> / lamp<n>_clean   each hanging lamp (shade + cable) and the wall behind it painted in (it swings)
         pool                      the bright dots of the big lamp's light (it stutters)
No image model: every pixel here is the plate's own, or a mask of it.
"""
import json, math, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zinekit as Z

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FE = os.path.join(ROOT, "frontend", "assets")
SC = os.path.join(FE, "scene")
PW, PH = 3840, 2160
HS = .5                      # cut-outs at half the plate
Image.MAX_IMAGE_PIXELS = None

PLATES = {"normal": "bonus_wall.webp", "nitro": "scene/plate_nitro.webp", "zombie": "scene/plate_zombie.webp",
          "fillup": "scene/plate_fillup.webp", "midnight": "scene/plate_midnight.webp"}
SMALL = {k: v.replace(".webp", "_m.webp") for k, v in PLATES.items()}       # 1600 x 900 twins: the whole-scene tear
GEO_OF = {"normal": "city", "nitro": "city", "zombie": "wall", "fillup": "wall", "midnight": "lair"}
# scene -> spot colour, its hue (for finding it in the plate), a second colour for interference
SPOT = {"normal": ("#B8FF1F", 79, "#FF2E93"), "nitro": ("#8A3CFF", 264, "#FFFFFF"), "zombie": ("#1FC8FF", 195, "#FF2E93"),
        "fillup": ("#FFE312", 53, "#FF3B2F"), "midnight": ("#FF2E93", 331, "#1FC8FF")}


def quad_ctrl(s, m, e):
    """a quadratic curve through s, m (at t = .5), e -> [sx, sy, cx, cy, ex, ey]"""
    return [s[0], s[1], 2 * m[0] - (s[0] + e[0]) / 2, 2 * m[1] - (s[1] + e[1]) / 2, e[0], e[1]]


# ------------------------------------------------------------------ the city (base game, MELTDOWN)
CITY = {
    "moon": [2864, 264, 262],
    # clouds drift in two depths across the top band; MELTDOWN's storm is faster, lower and darker
    "clouds": {"far": {"n": 5, "y": [40, 330], "v": [12, 22], "s": [.55, .85]},
               "near": {"n": 4, "y": [10, 300], "v": [30, 46], "s": [.95, 1.35]}},
    # two searchlights from behind the roofs: origin, sweep (deg, 0 = right, -90 = up), length, half-width, period
    "beams": [{"o": [3330, 1460], "a": [-152, -97], "len": 2500, "w": 7.5, "per": 17},
              {"o": [980, 1740], "a": [-128, -56], "len": 2700, "w": 6.5, "per": 23}],
    # a drone / police chopper crosses the sky now and then, and may hang by the moon to scan
    "flyer": {"y": [96, 210], "every": [10, 18], "hover": [2420, 2760]},
    "rain_glyphs": {"x": [140, 3700], "y": [0, 1500]},
    # the billboard's face (a quad in perspective, TL TR BR BL) and the box its pixels are cut from
    "bill": {"quad": [[3122, 412], [3782, 120], [3796, 610], [3122, 852]], "box": [3100, 90, 3810, 870]},
    # its three floodlights: the lit mouth (x, y, rx, ry, tilt deg) and the way the light falls (deg)
    "floods": [{"m": [3062, 322, 34, 16, -24], "a": 74}, {"m": [3255, 217, 44, 20, -24], "a": 76},
               {"m": [3452, 122, 44, 20, -24], "a": 79}],
    # CCTV cameras: lens (x, y, r) and the tally LED on the housing
    "cams": [{"lens": [668, 272, 40], "led": [622, 205]}, {"lens": [2850, 866, 13], "led": [2880, 842]},
             {"lens": [2788, 1135, 13], "led": [2818, 1110]}, {"lens": [2851, 1432, 13], "led": [2881, 1408]},
             {"lens": [1445, 1685, 8], "led": [1462, 1672]}, {"lens": [1698, 1828, 7], "led": [1712, 1816]},
             {"lens": [1176, 1517, 8], "led": [1192, 1503]}],
    # power lines off the right-hand pole (start, middle, end -> a quadratic): a spark runs along one now and then
    "wires": [quad_ctrl((3068, 946), (3220, 984), (3380, 960)), quad_ctrl((3068, 988), (3180, 1030), (3290, 1022)),
              quad_ctrl((3045, 1148), (3140, 1290), (3200, 1272)), quad_ctrl((3060, 1305), (3140, 1365), (3200, 1320))],
    "lamps": [[1585, 1788, 44], [1780, 1862, 30], [1903, 1912, 22], [2035, 1895, 22]],
    "smoke": [[3150, 1668]],
}
# the floodlight that hangs in front of the moon (kept out of the sky)
CITY_LAMP1 = [(3004, 336), (3030, 268), (3084, 244), (3128, 262), (3150, 290), (3212, 322), (3214, 372), (3160, 376),
              (3110, 356), (3064, 362), (3016, 356)]
CITY_FIND = {"lights": [(1760, 1560, 2420, 1790), (2420, 1590, 3000, 1720)]}

# ------------------------------------------------------------------ the poster wall (OUTBREAK, DATA DUMP)
WALL = {
    # eyes that blink and look round: iris centre + radius, the eye opening as two quadratics from corner L to R
    # (upper / lower control points), how far the iris may look (x, y), the lid's colour ("paper" | "spot")
    "eyes": [{"c": [3495, 980], "r": 156, "L": [3170, 1010], "R": [3840, 960], "up": [3505, 687], "lo": [3505, 1299],
              "look": [44, 14], "lid": "paper", "part": "eye", "every": [2.6, 6.5]},
             {"c": [308, 1160], "r": 41, "L": [152, 1166], "R": [444, 1150], "up": [300, 1012], "lo": [300, 1268],
              "look": [13, 4], "lid": "spot", "part": "tv", "every": [3.5, 8], "grow": 4}],
    # the hypno CRT: its screen (a quad) and the spiral's centre
    "spiral": {"poly": [[174, 1408], [484, 1400], [478, 1688], [180, 1692]], "c": [350, 1540], "arms": 8},
    # the pop-up windows a cursor clicks round: target point, the box that flashes when clicked, the title bar
    "cursor": {"stops": [{"p": [3753, 1352], "box": [3716, 1327, 72, 56], "bar": [3360, 1350, 430, 52]},
                         {"p": [3688, 1606], "box": [3612, 1577, 148, 64], "bar": [3360, 1350, 430, 52]},
                         {"p": [3325, 1206], "box": [3292, 1182, 66, 52], "bar": [2962, 1190, 420, 46]},
                         {"p": [3068, 1442], "box": [2996, 1410, 144, 64], "bar": [2962, 1190, 420, 46]},
                         {"p": [3485, 1608], "box": [3412, 1596, 148, 62], "bar": [3360, 1350, 430, 52]}],
               "home": [3560, 1500]},
    "bursts": [[540, 0, 770, 610], [560, 810, 930, 1150], [1330, 1630, 2120, 2090]],
    "bolt": [2030, 530, 2510, 1170],
    "dish": {"feed": [862, 1500], "dir": -48, "beacons": [[618, 1600], [986, 1640], [1022, 1660]]},
    "sweat": [[560, 118, 1], [236, 150, -1]],
    "reaper_eyes": [[3222, 318], [3310, 316]],
    "blade": quad_ctrl((2930, 104), (3230, 46), (3560, 92)),
    "goggles": [[3100, 1710, 58, 46], [3258, 1674, 50, 36]],
    "jar": [1330, 90, 1740, 470],
    # a torn corner that lifts in the draught: the corner, and the two edges running away from it (unit-ish vectors)
    "flaps": [{"c": [3383, 1712], "e1": [1, -.09], "e2": [-.02, -1], "len": 230}],
}

# ------------------------------------------------------------------ the lair (ZERO DAY)
LAIR = {
    # hanging lamps: pivot (where the cable hangs from), the shade's mouth (x, y, rx, ry), the dome's height above
    # the mouth, the neck (x, top, half-width), swing (deg) and period (s)
    "lamps": [{"pivot": [3186, 60], "m": [3200, 370, 148, 44], "dome": 168, "neck": [3180, 146, 26], "amp": 3.4, "per": 5.4},
              {"pivot": [2580, 280], "m": [2576, 521, 132, 27], "dome": 140, "neck": [2580, 372, 22], "amp": 3.6, "per": 4.7},
              {"pivot": [2925, 768], "m": [2935, 978, 100, 18], "dome": 80, "neck": [2926, 888, 16], "amp": 4.2, "per": 4.1}],
    "big_lamp": {"m": [1000, 360, 178, 32], "pool": [810, 380, 1200, 920]},
    "steam": [[545, 1552]],
    "sweat": [[3474, 432, -1], [3478, 896, -1]],      # the screaming posters right of the racks
    "bursts": [[600, 640, 940, 1120], [1130, 1530, 2020, 1970]],
    "bolt": [1880, 160, 2300, 1010],
}
LAIR_FIND = {"leds": [(2640, 560, 3395, 1850)]}


# ------------------------------------------------------------------ helpers
def half(name):
    im = Image.open(os.path.join(FE, PLATES[name])).convert("RGB")
    return im.resize((int(PW * HS), int(PH * HS)), Image.LANCZOS)


def spot_k(img, hue):
    _, k = Z.recolour_spot(np.array(img), hue, (255, 255, 255), width=40)
    return k


def hb(box):
    """a plate box -> integer half-plate box (x0, y0, x1, y1)"""
    return [int(math.floor(box[0] * HS)), int(math.floor(box[1] * HS)), int(math.ceil(box[2] * HS)), int(math.ceil(box[3] * HS))]


class Part:
    """a cut-out and the half-plate px it was cut at"""
    def __init__(self, im, x0, y0):
        self.im, self.x0, self.y0 = im, x0, y0


def rgba(rgb, alpha):
    a = np.dstack([np.asarray(rgb, np.uint8), (np.clip(alpha, 0, 1) * 255).astype(np.uint8)])
    return Image.fromarray(a, "RGBA")


def mask_img(k):
    """a 0..1 mask -> white with that alpha"""
    return rgba(np.full(k.shape + (3,), 255, np.uint8), k)


def ring_of(k, w=5):
    m = k > .4
    d = ndimage.binary_dilation(m, iterations=w)
    e = ndimage.binary_erosion(m, iterations=1)
    return ndimage.gaussian_filter((d & ~e).astype(np.float32), .7)


def sky_mask(img):
    """the city's sky, at half the plate: dark, joined to the open sky over the board; plus the dark pockets behind the
    wires, the printed clouds and the moon (holes in it) - but never the billboard's lamps in front of the moon"""
    a = np.asarray(img.convert("L"), np.float32)
    H, W = a.shape
    dark = a < 52
    dark = ndimage.binary_opening(dark, structure=np.ones((5, 5)))      # break hatching's thin dark lines
    lab, n = ndimage.label(dark)
    sky = lab == lab[int(600 * HS), int(1920 * HS)]
    # dark pockets cut off by the wires (big, not touching the sides or the bottom, above the far roofline)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None or sl[1].start == 0 or sl[1].stop >= W or sl[0].stop >= H:
            continue
        comp = lab[sl] == i + 1
        # (only between the left-hand houses and the right-hand pole: the dark windows are not sky)
        if comp.sum() > 2500 and (sl[0].start + sl[0].stop) / 2 < 1650 * HS and sl[1].start >= 500 * HS and sl[1].stop <= 3000 * HS:
            sky[sl] |= comp
    # printed clouds in the top band: what is not sky there and does not reach the picture's sides
    top = int(620 * HS)
    rest = ~sky
    rest[top:] = False
    rest = ndimage.binary_opening(rest, structure=np.ones((3, 3)))
    lab2, _ = ndimage.label(rest)
    for i, sl in enumerate(ndimage.find_objects(lab2)):
        if sl is None or sl[1].start == 0 or sl[1].stop >= W or sl[0].stop >= top:
            continue
        sky[sl] |= lab2[sl] == i + 1
    sky = ndimage.binary_closing(sky, structure=np.ones((3, 3)))
    # the moon, but not the floodlight that hangs in front of it
    yy, xx = np.mgrid[0:H, 0:W]
    mx, my, mr = CITY["moon"]
    sky |= np.hypot(xx - mx * HS, yy - my * HS) < mr * HS
    lamp = Image.new("L", (W, H), 0)
    ImageDraw.Draw(lamp).polygon([(x * HS, y * HS) for x, y in CITY_LAMP1], fill=255)
    sky &= ~(np.asarray(lamp) > 0)
    sky[int(1800 * HS):] = False                                        # nothing below the far city's roofline
    return ndimage.gaussian_filter(sky.astype(np.float32), .8)


def find_blobs(k, boxes, amin, amax, thr=.5, lum=None, ring_max=None, aspect=None):
    """small spot-colour blobs inside the boxes -> [[x, y, w, h]] in plate px. lum + ring_max: only blobs on a dark
    ground (an LED on a rack front, not a speck of a pink cable or poster); aspect: the longest side over the shortest"""
    out = []
    m = k > thr
    lab, n = ndimage.label(m)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        comp = lab[sl] == i + 1
        area = int(comp.sum())
        if not (amin <= area <= amax):
            continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if aspect and max(x1 - x0, y1 - y0) > aspect * max(1, min(x1 - x0, y1 - y0)):
            continue
        cx, cy = (x0 + x1) / 2 / HS, (y0 + y1) / 2 / HS
        if not any(b[0] <= cx <= b[2] and b[1] <= cy <= b[3] for b in boxes):
            continue
        if ring_max is not None:
            Y0, Y1, X0, X1 = max(0, y0 - 3), y1 + 3, max(0, x0 - 3), x1 + 3
            around = lum[Y0:Y1, X0:X1].copy()
            inner = m[Y0:Y1, X0:X1]
            if around[~inner].mean() > ring_max:
                continue
        out.append([round(cx), round(cy), round((x1 - x0) / HS), round((y1 - y0) / HS)])
    return out


def lamp_mask(L, size):
    """the hanging lamp's silhouette (cable, neck, dome, mouth) in half-plate px, full-size canvas"""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    s = HS
    mx, my, rx, ry = L["m"]
    nx, ntop, nw = L["neck"]
    px, py = L["pivot"]
    d.line([(px * s, py * s), (nx * s, ntop * s)], fill=255, width=max(3, int(16 * s)))
    d.rectangle([(nx - nw) * s, ntop * s, (nx + nw) * s, (my - L["dome"] + 12) * s], fill=255)
    d.pieslice([(mx - rx - 4) * s, (my - L["dome"] - 4) * s, (mx + rx + 4) * s, (my + L["dome"] + 4) * s], 180, 360, fill=255)
    d.ellipse([(mx - rx - 5) * s, (my - ry - 5) * s, (mx + rx + 5) * s, (my + ry + 5) * s], fill=255)
    return np.asarray(m, np.float32) / 255


# ------------------------------------------------------------------ build
def rescreen_disk(a, cx, cy, R, box, pitch=5.0):
    """the eye's white where its iris was: the tone round the disk carried in (a blurred, painted-in luminance) and
    printed again as Ben-Day dots on the colour of the lightest pixels round it - so the iris can move off it"""
    x0, y0, x1, y1 = box
    lum = np.asarray(Image.fromarray(a).convert("L"), np.float32)
    blur = ndimage.gaussian_filter(lum, 2.5)
    # each row across the disk: from the white at its left edge to the white at its right (an eye's white is shaded
    # top to bottom by the lids, so a row is nearly one tone)
    tone = blur.copy()
    for y in range(int(cy - R) - 1, int(cy + R) + 2):
        dy = y + .5 - cy
        if not (0 <= y < lum.shape[0]) or abs(dy) > R:
            continue
        half_w = math.sqrt(R * R - dy * dy)
        xl, xr = max(0, int(cx - half_w) - 2), min(lum.shape[1] - 1, int(math.ceil(cx + half_w)) + 2)
        vl, vr = blur[y, xl], blur[y, xr]
        tone[y, xl:xr + 1] = vl + (vr - vl) * np.arange(xr - xl + 1) / max(1, xr - xl)
    yy, xx = np.mgrid[0:lum.shape[0], 0:lum.shape[1]]
    ring = (np.hypot(xx - cx, yy - cy) > R + 1) & (np.hypot(xx - cx, yy - cy) < R + 14)
    px = a[ring]
    lr = lum[ring]
    base = np.median(px[lr >= np.percentile(lr, 70)], axis=0)
    paper_l = float(np.percentile(lr, 85))
    ss = 3
    W, H = x1 - x0, y1 - y0
    im = Image.new("RGB", (W * ss, H * ss), tuple(int(v) for v in base))
    d = ImageDraw.Draw(im)
    c45 = math.sqrt(.5)
    span = int((W + H) / pitch) + 4
    for u in range(-span, span):
        for v in range(-span, span):
            gx, gy = (u - v) * c45 * pitch, (u + v) * c45 * pitch
            if not (-pitch <= gx <= W + pitch and -pitch <= gy <= H + pitch):
                continue
            sx, sy = int(np.clip(gx + x0, 0, lum.shape[1] - 1)), int(np.clip(gy + y0, 0, lum.shape[0] - 1))
            cov = np.clip((paper_l - tone[sy, sx]) / max(30.0, paper_l - 11), 0, .9)
            r = pitch * math.sqrt(cov / math.pi)
            if r < .25:
                continue
            d.ellipse([(gx - r) * ss, (gy - r) * ss, (gx + r) * ss, (gy + r) * ss], fill=(11, 11, 13))
    return np.asarray(im.resize((W, H), Image.LANCZOS))


def spot_shapes(parts, k, G):
    """the starbursts' and the bolt's spot-colour shapes, an outline of each, and the point each pulses from"""
    piv = []
    for i, box in enumerate(G["bursts"] + [G["bolt"]]):
        name = f"burst{i}" if i < len(G["bursts"]) else "bolt"
        x0, y0, x1, y1 = hb(box)
        kk = k[y0:y1, x0:x1]
        parts[name] = Part(mask_img(kk), x0, y0)
        parts[name + "_ring"] = Part(mask_img(ring_of(kk, 6 if name == "bolt" else 5)), x0, y0)
        cy, cx = ndimage.center_of_mass(kk > .5)
        piv.append([round((x0 + cx) / HS), round((y0 + cy) / HS)])
    G["_piv"] = piv


def build_parts(scene, img):
    """the cut-outs of one plate -> {name: RGBA picture}"""
    geo, hue = GEO_OF[scene], SPOT[scene][1]
    a = np.asarray(img)
    parts = {}
    if geo == "city":
        x0, y0, x1, y1 = hb(CITY["bill"]["box"])
        cut = a[y0:y1, x0:x1]
        one = np.ones(cut.shape[:2], np.float32)
        parts["bill"] = Part(rgba(cut, one), x0, y0)
        r = cut.copy(); r[..., 1:] = 0
        gb = cut.copy(); gb[..., 0] = 0
        parts["bill_r"] = Part(rgba(r, one), x0, y0)
        parts["bill_gb"] = Part(rgba(gb, one), x0, y0)
    elif geo == "wall":
        k = spot_k(img, hue)
        for e in WALL["eyes"]:
            cx, cy, R = e["c"][0] * HS, e["c"][1] * HS, e["r"] * HS
            pad = e.get("grow", 8) * HS * 2 + 3
            x0, y0 = int(cx - R - pad), int(cy - R - pad)
            x1, y1 = int(math.ceil(cx + R + pad)), int(math.ceil(cy + R + pad))
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dist = np.hypot(xx + .5 - cx, yy + .5 - cy)
            # the iris with its ink ring, soft-edged; the clean patch: the same disk painted in from round it
            iris_a = np.clip(R + 1.2 - dist, 0, 1)
            parts[e["part"] + "_iris"] = Part(rgba(a[y0:y1, x0:x1], iris_a), x0, y0)
            clean = rescreen_disk(a, cx, cy, R + e.get("grow", 8) * HS * 2, (x0, y0, x1, y1))
            clean_a = np.clip(R + e.get("grow", 8) * HS * 2 + 1 - dist, 0, 1)
            parts[e["part"] + "_clean"] = Part(rgba(clean, clean_a), x0, y0)
        spot_shapes(parts, k, WALL)
    else:
        k = spot_k(img, hue)
        bgr = cv2.cvtColor(a, cv2.COLOR_RGB2BGR)
        for i, L in enumerate(LAIR["lamps"]):
            m = lamp_mask(L, img.size)
            ys, xs = np.nonzero(m > 0)
            pad = 8
            x0, y0, x1, y1 = xs.min() - pad, ys.min() - pad, xs.max() + pad + 1, ys.max() + pad + 1
            L["_box"] = [round(x0 / HS), round(y0 / HS), round((x1 - x0) / HS), round((y1 - y0) / HS)]
            parts[f"lamp{i}"] = Part(rgba(a[y0:y1, x0:x1], ndimage.gaussian_filter(m, .6)[y0:y1, x0:x1]), x0, y0)
            hole = (ndimage.binary_dilation(m > .2, iterations=4) * 255).astype(np.uint8)
            ip = cv2.cvtColor(cv2.inpaint(bgr, hole, 9, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
            ca = ndimage.gaussian_filter(ndimage.binary_dilation(m > .2, iterations=5).astype(np.float32), 1.2)
            parts[f"lamp{i}_clean"] = Part(rgba(ip[y0:y1, x0:x1], ca[y0:y1, x0:x1]), x0, y0)
        x0, y0, x1, y1 = hb(LAIR["big_lamp"]["pool"])
        lum = np.asarray(img.convert("L"), np.float32)[y0:y1, x0:x1] / 255
        parts["pool"] = Part(mask_img(np.clip((lum - .55) / .25, 0, 1)), x0, y0)
        spot_shapes(parts, k, LAIR)
    return parts


def pack(parts, width=1100):
    names = sorted(parts, key=lambda n: (-parts[n].im.size[1], n))
    x = y = rowh = 0
    place = {}
    for n in names:
        w, h = parts[n].im.size
        if x + w > width:
            x, y, rowh = 0, y + rowh + 2, 0
        place[n] = [x, y, w, h, round(parts[n].x0 / HS), round(parts[n].y0 / HS)]
        x += w + 2
        rowh = max(rowh, h)
    atlas = Image.new("RGBA", (width, y + rowh), (0, 0, 0, 0))
    for n, (px, py, w, h, _, _) in place.items():
        atlas.paste(parts[n].im, (px, py))
    return atlas, place


def main(debug=None):
    out = {"v": 1, "hs": HS, "size": [PW, PH], "scenes": {}, "geos": {}, "parts": {}}
    geo_data = {"city": json.loads(json.dumps(CITY)), "wall": WALL, "lair": LAIR}
    halves = {}
    for scene in PLATES:
        img = half(scene)
        halves[scene] = img
        parts = build_parts(scene, img)
        atlas, place = pack(parts)
        geo = GEO_OF[scene]
        if geo in out["parts"] and out["parts"][geo] != place:
            raise SystemExit(f"{scene}: its atlas is laid out unlike the other {geo} plate's")
        out["parts"][geo] = place
        p = os.path.join(SC, f"motion_{scene}.webp")
        size = Z.save_webp(atlas, p, q=82, alpha_q=90)
        spot, _, alt = SPOT[scene]
        out["scenes"][scene] = {"geo": geo, "atlas": f"motion_{scene}.webp", "spot": spot, "alt": alt,
                                "small": "../" + SMALL[scene] if not SMALL[scene].startswith("scene/") else SMALL[scene][6:],
                                "storm": scene == "nitro"}
        print(f"  motion_{scene} {atlas.size[0]}x{atlas.size[1]} {len(parts)} parts {size // 1024} KB")
    # found things
    city = geo_data["city"]
    k = spot_k(halves["normal"], 79)
    city["lights"] = find_blobs(k, CITY_FIND["lights"], 1, 40, .45)[:90]
    sky = sky_mask(halves["normal"])
    sm = Image.fromarray((sky * 255).astype(np.uint8), "L").resize((960, 540), Image.LANCZOS)
    Z.save_webp(mask_img(np.asarray(sm, np.float32) / 255), os.path.join(SC, "sky_city.webp"), q=60, alpha_q=70)
    city["sky"] = "sky_city.webp"
    lair = geo_data["lair"]
    k = spot_k(halves["midnight"], 331)
    lum = np.asarray(halves["midnight"].convert("L"), np.float32) / 255
    leds = find_blobs(k, LAIR_FIND["leds"], 3, 40, .5, lum=lum, ring_max=.33, aspect=2.6)
    step = max(1, math.ceil(len(leds) / 360))
    lair["leds"] = leds[::step]
    for L in lair["lamps"]:
        L["box"] = L.pop("_box")
    for g in ("wall", "lair"):
        geo_data[g]["pivots"] = geo_data[g].pop("_piv")
    # every bonus plate is read in 3840 units: the wall's boxes, as plate rects
    for g in ("wall", "lair"):
        d = geo_data[g]
        d["bursts"] = [[b[0], b[1], b[2] - b[0], b[3] - b[1]] for b in d["bursts"]]
        b = d["bolt"]; d["bolt"] = [b[0], b[1], b[2] - b[0], b[3] - b[1]]
    out["geos"] = geo_data
    json.dump(out, open(os.path.join(SC, "life2.json"), "w"), separators=(",", ":"))
    print(f"  life2.json: {len(city['lights'])} far lights, {len(lair['leds'])} rack LEDs, {os.path.getsize(os.path.join(SC, 'life2.json')) // 1024} KB")
    if debug:
        draw_debug(debug, halves, geo_data, sky)


# ------------------------------------------------------------------ the check: every coordinate over its plate
def draw_debug(out, halves, G, sky):
    os.makedirs(out, exist_ok=True)
    s = HS

    def P(p):
        return (p[0] * s, p[1] * s)

    def quad(d, q, col):
        pts = [P(q[i * 2:i * 2 + 2]) if len(q) == 6 else None for i in range(3)]
        sx, sy, cx, cy, ex, ey = [v * s for v in q]
        line = [((1 - t) ** 2 * sx + 2 * (1 - t) * t * cx + t * t * ex, (1 - t) ** 2 * sy + 2 * (1 - t) * t * cy + t * t * ey) for t in np.linspace(0, 1, 30)]
        d.line(line, fill=col, width=2)

    def circ(d, x, y, r, col, w=2):
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], outline=col, width=w)

    for scene in ("normal", "zombie", "midnight"):
        im = halves[scene].copy().convert("RGB")
        d = ImageDraw.Draw(im)
        R, C, Y = (255, 0, 0), (0, 255, 255), (255, 255, 0)
        if scene == "normal":
            g = G["city"]
            sk = Image.fromarray((sky * 150).astype(np.uint8), "L")
            tint = Image.new("RGB", im.size, (0, 90, 255))
            im = Image.composite(tint, im, sk)
            d = ImageDraw.Draw(im)
            circ(d, *g["moon"], Y)
            d.polygon([P(p) for p in g["bill"]["quad"]], outline=R, width=3)
            for f in g["floods"]:
                circ(d, f["m"][0], f["m"][1], f["m"][2], C)
            for c in g["cams"]:
                circ(d, *c["lens"], C); circ(d, c["led"][0], c["led"][1], 6, R, 3)
            for w in g["wires"]:
                quad(d, w, R)
            for l in g["lamps"]:
                circ(d, *l, Y)
            for l in g["lights"]:
                circ(d, l[0], l[1], 6, R, 1)
            for sm in g["smoke"]:
                circ(d, sm[0], sm[1], 14, C, 3)
            for b in g["beams"]:
                o = b["o"]
                for a in b["a"]:
                    e = (o[0] + math.cos(math.radians(a)) * b["len"], o[1] + math.sin(math.radians(a)) * b["len"])
                    d.line([P(o), P(e)], fill=Y, width=2)
        elif scene == "zombie":
            g = G["wall"]
            for e in g["eyes"]:
                circ(d, e["c"][0], e["c"][1], e["r"], R)
                quad(d, e["L"] + e["up"] + e["R"], Y)
                quad(d, e["L"] + e["lo"] + e["R"], Y)
            d.polygon([P(p) for p in g["spiral"]["poly"]], outline=R, width=3)
            circ(d, *g["spiral"]["c"], 10, R)
            for st in g["cursor"]["stops"]:
                circ(d, st["p"][0], st["p"][1], 8, R, 3)
                b = st["box"]; d.rectangle([P(b[:2]), P((b[0] + b[2], b[1] + b[3]))], outline=C, width=2)
                b = st["bar"]; d.rectangle([P(b[:2]), P((b[0] + b[2], b[1] + b[3]))], outline=Y, width=2)
            for b in g["bursts"] + [g["bolt"]]:
                d.rectangle([P(b[:2]), P((b[0] + b[2], b[1] + b[3]))], outline=R, width=2)
            circ(d, *g["dish"]["feed"], 12, R, 3)
            for bc in g["dish"]["beacons"]:
                circ(d, bc[0], bc[1], 8, Y, 3)
            for sw in g["sweat"]:
                circ(d, sw[0], sw[1], 10, C, 3)
            for re in g["reaper_eyes"]:
                circ(d, re[0], re[1], 9, R, 3)
            quad(d, g["blade"], R)
            for gg in g["goggles"]:
                d.ellipse([(gg[0] - gg[2]) * s, (gg[1] - gg[3]) * s, (gg[0] + gg[2]) * s, (gg[1] + gg[3]) * s], outline=R, width=2)
            j = g["jar"]; d.rectangle([P(j[:2]), P(j[2:])], outline=C, width=2)
            for f in g["flaps"]:
                c = f["c"]
                d.line([P(c), P((c[0] + f["e1"][0] * f["len"], c[1] + f["e1"][1] * f["len"]))], fill=R, width=3)
                d.line([P(c), P((c[0] + f["e2"][0] * f["len"], c[1] + f["e2"][1] * f["len"]))], fill=R, width=3)
        else:
            g = G["lair"]
            for L in g["lamps"]:
                m = L["m"]
                d.ellipse([(m[0] - m[2]) * s, (m[1] - m[3]) * s, (m[0] + m[2]) * s, (m[1] + m[3]) * s], outline=R, width=2)
                circ(d, L["pivot"][0], L["pivot"][1], 8, Y, 3)
                b = L["box"]; d.rectangle([P(b[:2]), P((b[0] + b[2], b[1] + b[3]))], outline=C, width=2)
            for l in g["leds"]:
                circ(d, l[0], l[1], 5, Y, 1)
            for st in g["steam"]:
                circ(d, st[0], st[1], 10, C, 3)
            for b in g["bursts"] + [g["bolt"]]:
                d.rectangle([P(b[:2]), P((b[0] + b[2], b[1] + b[3]))], outline=R, width=2)
            bl = g["big_lamp"]["m"]
            d.ellipse([(bl[0] - bl[2]) * s, (bl[1] - bl[3]) * s, (bl[0] + bl[2]) * s, (bl[1] + bl[3]) * s], outline=R, width=2)
        im.save(os.path.join(out, f"geo_{scene}.png"))
    print("  debug ->", out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "debug":
        main(sys.argv[2])
    else:
        main()

"""SCREAMWARE: the board effects' few pictures (frontend/boardfx.js), made in code - no image model, no art bill.

    python tools/screamware/fx_sprites.py

  frontend/assets/fx/noise.webp   TV static, 128 x 128, tiling: chunky 2 px grains of grey and white with a few
                                  chroma specks (cyan / magenta) and two dropped scan lines. .bfx-static cycles it over
                                  the reels still to land when two scatters are down (both tiers: it is one small
                                  picture moved by transform, in steps).
  frontend/assets/fx/sun.webp     the big-win sunburst, 512 x 512, white on transparent: 20 rays of Ben-Day dots that
                                  swell outward and thin away at the rim. Used as a MASK (.bfx-sun, desktop only), so
                                  one picture takes every tier's spot colour.
"""
import math, os, random

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "frontend", "assets", "fx")


def noise(path, size=128, grain=2, seed=7):
    rnd = random.Random(seed)
    n = size // grain
    small = Image.new("RGBA", (n, n))
    px = small.load()
    drop = {rnd.randrange(n) for _ in range(2)}                       # rows where the signal drops out
    for y in range(n):
        for x in range(n):
            v = rnd.random()
            if y in drop:
                px[x, y] = (255, 255, 255, 230 if rnd.random() < .7 else 0)
            elif v < .12:
                px[x, y] = (255, 255, 255, 255)
            elif v < .44:
                g = rnd.randint(120, 210)
                px[x, y] = (g, g, g, 205)
            elif v < .455:
                px[x, y] = (31, 200, 255, 230) if rnd.random() < .5 else (255, 46, 147, 230)
            else:
                g = rnd.randint(20, 70)
                px[x, y] = (g, g, g, 120)
    small.resize((size, size), Image.NEAREST).save(path, "WEBP", lossless=True, quality=100, method=6)


def sun(path, size=512, rays=20, step=11):
    """white dots on transparent; a dot's radius follows the ray it sits in and how far out it is"""
    S = size * 2                                                       # drawn at 2x, then halved: smooth dots
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    c = S / 2
    st = step * 2
    for gy in range(-S // st - 1, S // st + 2):
        for gx in range(-S // st - 1, S // st + 2):
            x = gx * st + (st / 2 if gy % 2 else 0)
            y = gy * st * .866
            r = math.hypot(x, y) / c                                   # 0 centre .. 1 rim
            if r < .14 or r > 1:
                continue
            a = (math.atan2(y, x) / (2 * math.pi) * rays) % 1          # where across its ray (0..1)
            inray = max(0., 1 - abs(a - .5) / .34)                     # a ray is a soft wedge, half the turn
            if inray <= 0:
                continue
            grow = min(1, (r - .14) / .42)                              # swelling out from the middle
            fade = min(1, (1 - r) / .3)                                 # and thinning away at the rim
            rad = st * .5 * inray ** .7 * grow * fade
            if rad < 1.2:
                continue
            d.ellipse((c + x - rad, c + y - rad, c + x + rad, c + y + rad), fill=255)
    a = im.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    out.putalpha(a)
    out.save(path, "WEBP", quality=88, method=6)


def main():
    os.makedirs(OUT, exist_ok=True)
    noise(os.path.join(OUT, "noise.webp"))
    sun(os.path.join(OUT, "sun.webp"))
    for f in ("noise.webp", "sun.webp"):
        p = os.path.join(OUT, f)
        print(f, os.path.getsize(p), "bytes", Image.open(p).size)


if __name__ == "__main__":
    main()

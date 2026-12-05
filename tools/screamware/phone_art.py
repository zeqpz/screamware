"""SCREAMWARE: the phone copies of the Bonus panel's pictures (frontend/assets/m/menu/), drawn only on a phone
(window.MOBILE; front_phone.py points the panel's cards at them). Engine's iPhone 12, 2026-12-05.

    python tools/screamware/phone_art.py

Each copy is at least 10% over the most device px a phone draws it at - measured by tools/screamware/qa/
phone_art_sizes.py on an iPhone 12 (390 x 664 under Safari's toolbar, and landscape) and a 440 x 956 iPhone, all at
3x (2026-12-05):
  chance / nitro (wide cards, cover)       drawn up to 710 x 408 of 960 x 540   -> .82  (787 x 443)
  fillup / premium / midnight (tall cards) drawn up to 375 x 479 of 640 x 960   -> .65  (416 x 624)
  logo_* (on a card: contain in 64-70 px)  drawn up to .31 of their size        -> .36  (324 px wide)
The logos' copies are for the cards only: the bonus intro, the mode splash and DATA DUMP's summary draw the full ones.
Decoded on the panel: 18.5 MB -> ~5.5 MB.
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "frontend", "assets", "menu")
DST = os.path.join(ROOT, "frontend", "assets", "m", "menu")
SCALE = {"chance": .82, "nitro": .82, "fillup": .65, "premium": .65, "midnight": .65,
         "logo_chance": .36, "logo_nitro": .36, "logo_fillup": .36, "logo_premium_zombie": .36, "logo_midnight": .36}

os.makedirs(DST, exist_ok=True)
before = after = 0
for name, k in SCALE.items():
    im = Image.open(os.path.join(SRC, name + ".webp"))
    im.load()
    w, h = round(im.width * k), round(im.height * k)
    out = im.resize((w, h), Image.LANCZOS)
    out.save(os.path.join(DST, name + ".webp"), "WEBP", quality=90, method=6)
    before += im.width * im.height * 4
    after += w * h * 4
    print(f"  {name:22s} {im.width}x{im.height} -> {w}x{h}")
print(f"decoded: {before / 1e6:.1f} MB -> {after / 1e6:.1f} MB")

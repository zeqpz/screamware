"""Cut a generated sticker sheet into its stickers.

  python tools/screamware/cut_stickers.py art/screamware/raw/r2_hi_sheet.png [more sheets...]

Each sticker = one connected blob of alpha > 128 bigger than 0.5% of the sheet. Blobs are numbered in reading order
(rows by centre, then left to right) and written to art/screamware/cut/<sheet>_<n>.png, cropped with a small margin,
alpha snapped (the model's alpha is ~250 inside, 0 outside) and the RGB under transparent pixels cleared.
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "art", "screamware", "cut")


def cut(path, pad=8):
    im = np.array(Image.open(path).convert("RGBA"))
    a = im[..., 3]
    mask = a > 128
    mask = ndimage.binary_fill_holes(mask)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = [i + 1 for i, s in enumerate(sizes) if s > mask.size * 0.005]
    boxes = []
    for k in keep:
        ys, xs = np.where(lab == k)
        boxes.append((k, xs.min(), ys.min(), xs.max(), ys.max()))
    # reading order: group by row (centre y within 25% of the sheet height), then x
    H = im.shape[0]
    boxes.sort(key=lambda b: (round(((b[2] + b[4]) / 2) / (H * .5)), b[1]))
    name = os.path.splitext(os.path.basename(path))[0]
    os.makedirs(OUT, exist_ok=True)
    outs = []
    for i, (k, x0, y0, x1, y1) in enumerate(boxes):
        x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
        x1, y1 = min(im.shape[1] - 1, x1 + pad), min(H - 1, y1 + pad)
        sub = im[y0:y1 + 1, x0:x1 + 1].copy()
        m = (lab[y0:y1 + 1, x0:x1 + 1] == k)
        al = np.where(m, np.clip(sub[..., 3].astype(int) * 255 // 250, 0, 255), 0).astype(np.uint8)
        # soften the outer edge by one pixel so it is not jagged when scaled down
        soft = ndimage.uniform_filter(m.astype(float), 3)
        al = np.where(m, al, 0)
        al = np.maximum(al, (soft * 255 * (soft < 1) * 0.0).astype(np.uint8))
        sub[..., 3] = al
        sub[al == 0, :3] = 0
        p = os.path.join(OUT, f"{name}_{i}.png")
        Image.fromarray(sub).save(p)
        outs.append((p, sub.shape[1], sub.shape[0]))
    return outs


if __name__ == "__main__":
    for s in sys.argv[1:]:
        for p, w, h in cut(s):
            print(os.path.relpath(p, ROOT), w, h)

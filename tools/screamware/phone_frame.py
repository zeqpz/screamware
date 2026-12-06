"""SCREAMWARE: the board's frame cut into pieces for the phone tier (frontend/assets/m/frame/), Engine's iPhone 12,
2026-12-06 ("the game still crashes after a few spins ... usually due to the device running out of memory").

    python tools/screamware/phone_frame.py

On a phone the frame (frame_sq / frame_wide, one <img> the size of the board) sits over the board's WebGL canvas, so
WebKit gives it a composited layer of its own - backed at its LAYOUT box x DPR^2 x 4, which under #app's
transform: scale(~.35) is the unscaled board: ~43 MB for a picture whose middle (the reels' opening) is clear.
Power Outage (review 3) fixed the same thing with its frame as four bars. Here: the four bands round the opening, plus
every painted bit that hangs into the opening (alpha > INNER_A, as its own small piece), each an <img> of its own box.

Every piece is a crop of the frame at full size; frame.json gives each one's box as fractions of the frame, which
front_phone.py turns into the pieces' CSS (they fill the board's box as the frame did: width/height 100%).
Checked here: the pieces put back together are the frame, pixel for pixel, apart from alpha <= INNER_A specks.
Saved at quality 98 (the frame itself is a lossy WebP; lossless pieces were 2.7x its bytes, q98 1.3x).
"""
import json, os
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "frontend", "assets")
DST = os.path.join(SRC, "m", "frame")
INNER_A = 8     # inside the opening, specks this faint or fainter are left out
PAD = 2         # px kept round each inner piece's painted bits
GAP = 48        # inner pieces this close are one piece (fewer elements; the space between costs little)


def bbox(a, x0, y0, x1, y1, thr=0):
    """the box of a's pixels above thr within [x0, x1) x [y0, y1), in frame px; None if there are none"""
    sub = a[y0:y1, x0:x1] > thr
    if not sub.any():
        return None
    ys, xs = np.nonzero(sub)
    return [x0 + int(xs.min()), y0 + int(ys.min()), x0 + int(xs.max()) + 1, y0 + int(ys.max()) + 1]


def cut(name):
    im = Image.open(os.path.join(SRC, name + ".webp")).convert("RGBA")
    W, H = im.size
    a = np.asarray(im)[:, :, 3]
    op = json.load(open(os.path.join(SRC, name + ".json")))["opening"]
    ox0, oy0, ox1, oy1 = round(op[0] * W), round(op[1] * H), round(op[2] * W), round(op[3] * H)
    boxes = {
        "top": bbox(a, 0, 0, W, oy0),
        "bottom": bbox(a, 0, oy1, W, H),
        "left": bbox(a, 0, oy0, ox0, oy1),
        "right": bbox(a, ox1, oy0, W, oy1),
    }
    # the painted bits inside the opening: one piece per connected blob (8-connected), its box padded a little
    lab, n = ndimage.label(a[oy0:oy1, ox0:ox1] > INNER_A, structure=np.ones((3, 3)))
    inner = []
    for sl in ndimage.find_objects(lab):
        y, x = sl
        inner.append([max(ox0, ox0 + x.start - PAD), max(oy0, oy0 + y.start - PAD),
                      min(ox1, ox0 + x.stop + PAD), min(oy1, oy0 + y.stop + PAD)])
    # blobs within GAP px of each other are one piece
    merged = True
    while merged:
        merged = False
        for i in range(len(inner)):
            for j in range(i + 1, len(inner)):
                p, q = inner[i], inner[j]
                if p[0] <= q[2] + GAP and q[0] <= p[2] + GAP and p[1] <= q[3] + GAP and q[1] <= p[3] + GAP:
                    inner[i] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]
                    del inner[j]
                    merged = True
                    break
            if merged:
                break
    inner.sort(key=lambda b: (b[1], b[0]))
    for k, b in enumerate(inner):
        boxes[f"in{k + 1}"] = b
    boxes = {k: b for k, b in boxes.items() if b}

    # put back together: what the pieces leave out must be (near) clear
    back = np.zeros_like(a)
    for b in boxes.values():
        back[b[1]:b[3], b[0]:b[2]] = a[b[1]:b[3], b[0]:b[2]]
    missed = int(np.abs(a.astype(int) - back.astype(int)).max())
    assert missed <= INNER_A, f"{name}: the pieces miss alpha {missed}"

    os.makedirs(DST, exist_ok=True)
    out, area = {}, 0
    for k, b in boxes.items():
        crop = im.crop(tuple(b))
        crop.save(os.path.join(DST, f"{name}_{k}.webp"), "WEBP", quality=98, method=6)   # (alpha lossless)
        out[k] = [round(b[0] / W, 6), round(b[1] / H, 6), round((b[2] - b[0]) / W, 6), round((b[3] - b[1]) / H, 6)]
        area += (b[2] - b[0]) * (b[3] - b[1])
        print(f"  {name}_{k:7s} {b}  {b[2] - b[0]}x{b[3] - b[1]}")
    print(f"{name}: {len(boxes)} pieces, {area / (W * H):.1%} of the frame's area, worst alpha left out {missed}")
    return {"size": [W, H], "pieces": out}


if __name__ == "__main__":
    spec = {n: cut(n) for n in ("frame_sq", "frame_wide")}
    with open(os.path.join(DST, "frame.json"), "w") as f:
        json.dump(spec, f, indent=1)
    print("->", os.path.relpath(os.path.join(DST, "frame.json"), ROOT))

"""Compares phone_frame_ab.js's shots: the board with the frame's pieces against the board with the whole frame put back.

    python tools/screamware/qa/phone_frame_ab.py DIR [port land port_wk land_wk]

For each shape: the largest and mean difference per pixel (0-255), raw and after a 1 and 2 px blur (the frame is a fine
halftone: drawn from pieces, its dots land a fraction of a pixel apart, which a raw diff counts but an eye does not),
and DIR/ab_<shape>_diff.png (the raw difference x4). 2026-12-06, Chrome: blur 2 mean ~2; WebKit: blur 2 mean 1.4.
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

d = sys.argv[1] if len(sys.argv) > 1 else "."
shapes = sys.argv[2:] or ["port", "land", "port_wk", "land_wk"]
for s in shapes:
    pa, pb = os.path.join(d, f"ab_{s}_pieces.png"), os.path.join(d, f"ab_{s}_full.png")
    if not (os.path.exists(pa) and os.path.exists(pb)):
        print(f"{s:8s} (no shots)")
        continue
    A, B = Image.open(pa).convert("RGB"), Image.open(pb).convert("RGB")
    row = []
    for r in (0, 1.0, 2.0):
        a = np.asarray(A.filter(ImageFilter.GaussianBlur(r)) if r else A).astype(int)
        b = np.asarray(B.filter(ImageFilter.GaussianBlur(r)) if r else B).astype(int)
        df = np.abs(a - b).max(axis=2)
        row.append(f"blur {r:.0f}: max {df.max():3d} mean {df.mean():5.2f} >24 {(df > 24).mean() * 100:5.2f}%")
        if not r:
            Image.fromarray(np.clip(df * 4, 0, 255).astype("uint8")).save(os.path.join(d, f"ab_{s}_diff.png"))
    print(f"{s:8s} " + " | ".join(row))

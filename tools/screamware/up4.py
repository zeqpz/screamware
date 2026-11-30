"""Upscale RGBA art x4 with Real-ESRGAN (anime model: clean ink, flat fills) for the lobby poster.

    python tools/screamware/up4.py OUT_DIR file.png [file.png ...] [--keep N]     N = longest side to keep (default: x4)

The colour is bled out under the transparent pixels first (no dark fringe is dragged in), the alpha goes up by
Lanczos, and the result is cached by name in OUT_DIR. Needs realesrgan-ncnn-vulkan at ../.tools/realesrgan/ beside
the game's folder (or set REALESRGAN to the .exe).
"""
import os, subprocess, sys, tempfile
import numpy as np
import cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXE = os.environ.get("REALESRGAN") or os.path.join(os.path.dirname(ROOT), ".tools", "realesrgan", "realesrgan-ncnn-vulkan.exe")


def bleed(rgba):
    """Colour under the transparent pixels = the nearest opaque colour."""
    a = rgba[..., 3] > 16
    if a.all():
        return rgba[..., :3]
    _, idx = cv2.distanceTransformWithLabels((~a).astype(np.uint8), cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(a)
    lut = np.zeros((idx.max() + 1, 2), np.int32)
    lut[idx[ys, xs]] = np.stack([ys, xs], 1)
    src = lut[idx]
    return rgba[src[..., 0], src[..., 1], :3]


def up4(path, out, keep=None):
    im = np.array(Image.open(path).convert("RGBA"))
    with tempfile.TemporaryDirectory() as td:
        a, b = os.path.join(td, "in.png"), os.path.join(td, "out.png")
        Image.fromarray(bleed(im)).save(a)
        subprocess.run([EXE, "-i", a, "-o", b, "-n", "realesrgan-x4plus-anime", "-s", "4"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=os.path.dirname(EXE))
        rgb = Image.open(b).convert("RGB")
    al = Image.fromarray(im[..., 3]).resize(rgb.size, Image.LANCZOS)
    big = Image.merge("RGBA", (*rgb.split(), al))
    if keep and max(big.size) > keep:
        k = keep / max(big.size)
        big = big.resize((round(big.size[0] * k), round(big.size[1] * k)), Image.LANCZOS)
    big.save(out)
    return big.size


if __name__ == "__main__":
    argv = sys.argv[1:]
    keep = None
    if "--keep" in argv:
        i = argv.index("--keep"); keep = int(argv[i + 1]); del argv[i:i + 2]
    out_dir = argv.pop(0)
    os.makedirs(out_dir, exist_ok=True)
    for p in argv:
        o = os.path.join(out_dir, os.path.basename(p))
        if os.path.exists(o):
            print("have", o); continue
        print(os.path.basename(p), up4(p, o, keep), flush=True)

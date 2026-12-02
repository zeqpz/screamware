"""Contact sheets of QA shots: python tools/screamware/qa_sheet.py OUT.png COLS SCALE shot.png [shot.png ...] [--crop x0,y0,x1,y1]
Each shot is cropped (optional, in its own px), scaled and laid in a grid with its file name under it."""
import os, sys
from PIL import Image, ImageDraw


def main():
    args = sys.argv[1:]
    crop = None
    if "--crop" in args:
        i = args.index("--crop"); crop = tuple(int(v) for v in args[i + 1].split(",")); del args[i:i + 2]
    out, cols, scale, files = args[0], int(args[1]), float(args[2]), args[3:]
    ims = []
    for f in files:
        im = Image.open(f).convert("RGB")
        if crop:
            im = im.crop(crop)
        ims.append((os.path.basename(f), im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))))))
    w = max(i.width for _, i in ims); h = max(i.height for _, i in ims) + 16
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows), (24, 24, 26))
    d = ImageDraw.Draw(sheet)
    for n, (name, im) in enumerate(ims):
        x, y = n % cols * w, n // cols * h
        sheet.paste(im, (x, y))
        d.text((x + 4, y + im.height + 2), name, fill=(220, 220, 200))
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()

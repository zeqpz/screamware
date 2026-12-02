"""SCREAMWARE symbols: Blender renders -> finished frames -> the game's sheets.

  python tools/screamware/pack_sym.py [IDS...]            frames + sheets + flat icons + manifest
  python tools/screamware/pack_sym.py --frames [IDS...]   only the finished frames and the QA sheets
  then  python tools/highpeaks/align_clips.py && python tools/highpeaks/centre_symbols.py

art/screamware/renders/<ID>/<clip>/{art,fxb,fxf}/NNNN.png (tools/screamware/blender/stickrig.py) become
art/screamware/final/<ID>/<clip>/NNNN.png:

  * the ART pass gets its sticker border back, frame by frame: a white band 0.30 units wide and a thin black keyline
    round whatever the rig's silhouette is on that frame - so the border hugs a jaw as it drops and a drop of sweat
    as it flies, like a sticker that is alive;
  * the effects behind (fxb) go under it, the effects in front (fxf) over it - they keep no border.

Then frontend/assets/sym/d<density>/<ID>_<clip>.webp at every density the manifest lists (the idle every other frame at
half the rate, as High Peaks packed it), the manifest entries, frontend/assets/flat/<ID>.webp (the rest pose, 400 px),
and QA: art/screamware/qa/sym/<ID>_<clip>.jpg contact sheets, a check that land ends / hit starts and ends / burn
starts on the rest pose, and that nothing touches its clip's box.
"""
import io, json, math, os, sys
import numpy as np
import cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REN = os.path.join(ROOT, 'art', 'screamware', 'renders')
FIN = os.path.join(ROOT, 'art', 'screamware', 'final')
QA = os.path.join(ROOT, 'art', 'screamware', 'qa', 'sym')
SYM = os.path.join(ROOT, 'frontend', 'assets', 'sym')
FLAT = os.path.join(ROOT, 'frontend', 'assets', 'flat')
CLIPS = ('land', 'idle', 'hit', 'burn')
BORDER, KEYLINE = .30, .055          # icon units
PAPER = np.array([250, 249, 246], np.float32)
INK = np.array([11, 11, 13], np.float32)


def put(path, data, tries=8):
    """Write a file the local server or the browser may be reading right now (Windows refuses that for a moment)."""
    import time
    for k in range(tries):
        try:
            with open(path, 'wb') as f:
                f.write(data)
            return
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(.6)


def load(p):
    return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255.0


def over(dst, src):
    """Straight-alpha src over dst (both float RGBA 0-1)."""
    sa, da = src[..., 3:4], dst[..., 3:4]
    oa = sa + da * (1 - sa)
    rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    return np.concatenate([rgb, oa], -1)


def sticker(art, px):
    """The art with its white border and keyline."""
    a = art[..., 3]
    if a.max() < .05:
        return art
    solid = (a > .3).astype(np.uint8)
    dist = cv2.distanceTransform(1 - solid, cv2.DIST_L2, 5)
    bw, kw = BORDER * px, KEYLINE * px
    white = np.clip(bw + .5 - dist, 0, 1)
    keyl = np.clip(bw + kw + .5 - dist, 0, 1)
    out = np.zeros_like(art)
    out[..., :3] = INK / 255.0
    out[..., 3] = keyl
    w = np.zeros_like(art); w[..., :3] = PAPER / 255.0; w[..., 3] = white
    out = over(out, w)
    return over(out, art)


def echoes(frames, spot, clip):
    """Motion echoes (2026-12-01): on a frame where the sticker TRAVELS fast (its silhouette's centre moved more than
    ECHO_MIN of its width since the frame before), that earlier frame is laid UNDER it as a flat silhouette in the
    symbol's spot colour, like an off-register comic print of a fast move. A frame that only stretches in place gets
    none (an echo there read as a halo). Never on the first or last frame (the rest poses stay clean)."""
    if clip not in ('hit', 'land'):
        return frames
    sp = np.array([int(spot[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0
    A = [f[..., 3] for f in frames]

    def centre(a):
        ys, xs = np.nonzero(a > .5)
        return (xs.mean(), ys.mean(), xs.max() - xs.min() + 1) if len(xs) else (0, 0, 1)
    C_ = [centre(a) for a in A]
    out = list(frames)
    n = len(frames)
    for t in range(2, n - 1):
        (x1, y1, w1), (x0, y0, _) = C_[t], C_[t - 1]
        moved = math.hypot(x1 - x0, y1 - y0) / max(1.0, w1)
        if moved < ECHO_MIN:
            continue
        k = min(1.0, (moved - ECHO_MIN) / ECHO_MIN)
        g = np.zeros_like(out[t])
        g[..., :3] = sp
        g[..., 3] = np.clip(A[t - 1], 0, 1) * .5 * k
        out[t] = over(g, out[t])
    return out


ECHO_MIN = .035


def finish(sid, clip):
    d = os.path.join(REN, sid, clip)
    meta = json.load(open(os.path.join(d, 'clip.json')))
    out = os.path.join(FIN, sid, clip)
    os.makedirs(out, exist_ok=True)
    for old in os.listdir(out):
        os.remove(os.path.join(out, old))
    frames, raw = [], []
    for f in range(meta['frames']):
        name = '%04d.png' % f
        fr = sticker(load(os.path.join(d, 'art', name)), meta['px'])
        raw.append(fr)
    raw = echoes(raw, meta.get('spot', '#FFFFFF'), clip)
    for f in range(meta['frames']):
        name = '%04d.png' % f
        fr = raw[f]
        if 'fxb' in meta['passes']:
            fr = over(load(os.path.join(d, 'fxb', name)), fr)
        if 'fxf' in meta['passes']:
            fr = over(fr, load(os.path.join(d, 'fxf', name)))
        im = Image.fromarray((np.clip(fr, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
        im.save(os.path.join(out, name))
        frames.append(im)
    json.dump({'frames': meta['frames'], 'fps': meta['fps'], 'box': meta['box'], 'px': meta['px']}, open(os.path.join(out, 'clip.json'), 'w'))
    return frames, meta


def contact(sid, clip, frames, cols=8, cell=200):
    os.makedirs(QA, exist_ok=True)
    rows = math.ceil(len(frames) / cols)
    s = Image.new('RGB', (cols * cell, rows * cell), (58, 58, 66))
    for i, im in enumerate(frames):
        t = im.resize((cell, cell), Image.LANCZOS)
        bg = Image.new('RGBA', (cell, cell), (58, 58, 66, 255) if (i // cols + i) % 2 else (74, 74, 84, 255))
        bg.alpha_composite(t)
        s.paste(bg.convert('RGB'), ((i % cols) * cell, (i // cols) * cell))
    s.save(os.path.join(QA, f'{sid}_{clip}.jpg'), quality=86)


def diff(a, b):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    if a.shape != b.shape:                                     # a 12-unit box against a 13-unit one: compare the middles
        big, small = (a, b) if a.shape[0] > b.shape[0] else (b, a)
        o = (big.shape[0] - small.shape[0]) // 2
        big = big[o:o + small.shape[0], o:o + small.shape[1]]
        a, b = big, small
    pa = a[..., :3] * a[..., 3:4] / 255; pb = b[..., :3] * b[..., 3:4] / 255
    return float(np.abs(pa - pb).max())


def edge_touch(frames):
    worst = 0
    for im in frames:
        a = np.asarray(im)[..., 3]
        worst = max(worst, int(a[0].max()), int(a[-1].max()), int(a[:, 0].max()), int(a[:, -1].max()))
    return worst


def main():
    argv = [a for a in sys.argv[1:] if not a.startswith('--')]
    only_frames = '--frames' in sys.argv
    ids = argv or sorted(d for d in os.listdir(REN) if os.path.isdir(os.path.join(REN, d)))
    man = json.load(open(os.path.join(SYM, 'manifest.json')))
    for sid in ids:
        fr = {}
        for clip in CLIPS:
            if not os.path.exists(os.path.join(REN, sid, clip, 'clip.json')):
                continue
            fr[clip], meta = finish(sid, clip)
            contact(sid, clip, fr[clip])
        if len(fr) < 4:
            print(sid, 'clips:', list(fr), '(not all rendered: frames only)')
            continue
        rest = fr['idle'][0]
        rep = dict(land_end=round(diff(fr['land'][-1], rest), 2), idle_loop=round(diff(fr['idle'][-1], rest), 2),
                   hit_start=round(diff(fr['hit'][0], rest), 2), hit_end=round(diff(fr['hit'][-1], rest), 2),
                   burn_start=round(diff(fr['burn'][0], rest), 2), burn_last_alpha=int(np.asarray(fr['burn'][-1])[..., 3].max()),
                   edge={c: edge_touch(fr[c]) for c in CLIPS})
        print(sid, json.dumps(rep), flush=True)
        if only_frames:
            continue
        e = {'icon': [10.0, 10.0], 'clips': {}, 'sheets': {}}
        use = {}
        for clip in CLIPS:
            meta = json.load(open(os.path.join(FIN, sid, clip, 'clip.json')))
            fs, fps = fr[clip], meta['fps']
            # (2026-12-01: the idle is packed at its full 30 fps - Engine's reviewers mark a low-framerate idle down)
            use[clip] = fs
            e['clips'][clip] = {'frames': len(fs), 'fps': fps, 'loop': clip == 'idle', 'box': meta['box']}
        for dens in man['densities']:
            dk = 'd%d' % round(dens * 10)
            os.makedirs(os.path.join(SYM, dk), exist_ok=True)
            e['sheets'][dk] = {}
            for clip in CLIPS:
                size = round(e['clips'][clip]['box'][2] * 10 * dens)
                n = len(use[clip])
                cols = max(1, min(n, 4096 // size))
                sheet = Image.new('RGBA', (cols * size, math.ceil(n / cols) * size))
                for i, im in enumerate(use[clip]):
                    sheet.alpha_composite(im.resize((size, size), Image.LANCZOS), ((i % cols) * size, (i // cols) * size))
                buf = io.BytesIO()
                sheet.save(buf, 'WEBP', quality=88, method=6, alpha_quality=95)
                put(os.path.join(SYM, dk, f'{sid}_{clip}.webp'), buf.getvalue())
                e['sheets'][dk][clip] = {'w': size, 'h': size, 'cols': cols, 'bytes': len(buf.getvalue())}
        e['centre'] = [0.0, 0.0]
        man['symbols'][sid] = e
        # the still icon: the rest pose, its 10-unit icon square out of the 12-unit box
        box = e['clips']['idle']['box'][2]
        w = rest.size[0]
        o = round(w * (box - 10.4) / 2 / box)
        rest.crop((o, o, w - o, w - o)).resize((400, 400), Image.LANCZOS).save(os.path.join(FLAT, sid + '.webp'), 'WEBP', quality=92, method=6)
    if not only_frames:
        json.dump(man, open(os.path.join(SYM, 'manifest.json'), 'w'), separators=(',', ':'))
        print('manifest written')


if __name__ == '__main__':
    main()

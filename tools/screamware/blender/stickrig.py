"""SCREAMWARE symbol rigs, built and animated in Blender (owner, 2026-11-30: "make all animations in blender mcp, split
up / skeletonize everything and make high quality animations that make icons feel alive").

Every symbol is a cut-up sticker on a skeleton:
  * its LAYERS (art/screamware/parts/<ID>/<layer>.png, cut by tools/screamware/split.py from rigspec.RIG) are meshes
    cut to their alpha, stacked in depth: what slides over what (a scythe under a hand, a lid on a jar, sweat drops,
    speed lines, pixel hearts on a ghost);
  * one ARMATURE: a root at its foot, one bone per layer, and inside the main layer a bone for every part that moves
    on its own (jaw, brow, hands, brain lobes, eyeballs on spring chains, a fuse ...). Each bone owns a region of the
    mesh - weight 1 inside its polygon, eased out over a feather - so skin stretches where parts meet instead of
    tearing (rigspec.py has the regions);
  * SPRING bones (hair, eye stalks, fuse, smoke, cloth) are simulated: a damped spring on the bone's angle, driven by
    the acceleration of whatever it hangs from, baked to keys (springs());
  * clips are acted per symbol in anims.py (pose functions of the frame), keyed on every frame.

Clips (30 fps; frame counts and boxes are High Peaks': the page times rounds by them):
  land 12 f   the sticker slaps on: squash, rebound, loose parts whip        box 12 units
  idle 32 f   alive at rest (packed as 16 f at 15 fps, loops)                 box 12
  hit  28 f   the win: each symbol's own act                                 box 13
  burn 20 f   the exit: it glitches, tears into rows, and bursts into pixels  box 13

Three render passes per clip so the white sticker border can be put back on the art alone
(tools/screamware/pack_sym.py): art (the rig), fxb (effects behind it), fxf (effects in front).

Live Blender (MCP):
    import sys, importlib; sys.path.insert(0, r'<repo>/tools/screamware/blender'); import stickrig; importlib.reload(stickrig)
    stickrig.build('H1', 'hit')            # look at it: scrub the timeline
    stickrig.render_symbol('H1')           # all four clips -> art/screamware/renders/H1/<clip>/<pass>/NNNN.png
"""
import importlib, json, math, os, random, sys, zlib

import bpy, bmesh
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(TOOLS))
for p in (TOOLS, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import rigspec
PARTS = os.path.join(ROOT, 'art', 'screamware', 'parts')
OUT = os.path.join(ROOT, 'art', 'screamware', 'renders')
RIGS = os.path.join(ROOT, 'art', 'screamware', 'rigs')
C, MARGIN = 1024, 56
ART = 9.3                               # the bare art's longer side, icon units (+ the border = a 10-unit icon)
K = ART / (C - 2 * MARGIN)              # units per canvas px
PX, FPS, SAMPLES = 30, 30, 16
CLIPS = {'land': (12, 12), 'idle': (32, 12), 'hit': (28, 13), 'burn': (20, 13)}
PASSES = ('art', 'fxb', 'fxf')


def U(p, y=0.0):
    return Vector(((p[0] - C / 2) * K, y, (C / 2 - p[1]) * K))


def hexc(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (a,)


# ---------------------------------------------------------------- scene
def scene():
    sc = bpy.data.scenes.get('SWSym') or bpy.data.scenes.new('SWSym')
    if bpy.context.window:
        bpy.context.window.scene = sc
    if bpy.context.object and bpy.context.object.mode != 'OBJECT':
        try:
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception:
            pass
    for o in list(sc.collection.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(sc.collection.children):
        sc.collection.children.unlink(c)
        bpy.data.collections.remove(c)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions, bpy.data.materials, bpy.data.cameras):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)
    r = sc.render
    r.engine = 'BLENDER_EEVEE'
    r.film_transparent = True
    r.fps = FPS
    r.filter_size = 1.0
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    r.image_settings.compression = 30
    r.resolution_percentage = 100
    try:
        sc.eevee.taa_render_samples = SAMPLES
    except Exception:
        pass
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.view_settings.look = 'None'
    except Exception:
        pass
    sc.view_settings.exposure = 0
    sc.view_settings.gamma = 1
    cam_d = bpy.data.cameras.new('SymCam')
    cam_d.type = 'ORTHO'
    cam = bpy.data.objects.new('SymCam', cam_d)
    sc.collection.objects.link(cam)
    cam.location = (0, -50, 0)             # the picture stands in the XZ plane; the camera looks along +Y
    cam.rotation_euler = (math.radians(90), 0, 0)
    sc.camera = cam
    colls = {}
    for name in PASSES:
        c = bpy.data.collections.new('SW_' + name)
        sc.collection.children.link(c)
        colls[name] = c
    return sc, colls


def art_material(img, pixel=False):
    """The layer's picture, flat. Object colour: R mixes it to white (the flash), A is its alpha."""
    m = bpy.data.materials.new('Art')
    m.use_nodes = True
    m.surface_render_method = 'BLENDED'
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    tex = N('ShaderNodeTexImage'); tex.image = img; tex.extension = 'CLIP'
    tex.interpolation = 'Cubic'
    info = N('ShaderNodeObjectInfo')
    sep = N('ShaderNodeSeparateColor')
    mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['B'].default_value = (1, 1, 1, 1)
    em = N('ShaderNodeEmission')
    mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    tr = N('ShaderNodeBsdfTransparent')
    ms = N('ShaderNodeMixShader')
    out = N('ShaderNodeOutputMaterial')
    L = nt.links.new
    L(info.outputs['Color'], sep.inputs['Color'])
    L(sep.outputs['Red'], mix.inputs['Factor'])
    L(tex.outputs['Color'], mix.inputs['A'])
    L(mix.outputs['Result'], em.inputs['Color'])
    L(tex.outputs['Alpha'], mul.inputs[0]); L(info.outputs['Alpha'], mul.inputs[1])
    L(mul.outputs[0], ms.inputs['Fac']); L(tr.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2])
    L(ms.outputs[0], out.inputs['Surface'])
    return m


def sil_material(img):
    """The picture's SHAPE in the object's own colour (the glitch ghosts, the white flash)."""
    m = bpy.data.materials.new('Sil')
    m.use_nodes = True
    m.surface_render_method = 'BLENDED'
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    tex = N('ShaderNodeTexImage'); tex.image = img; tex.extension = 'CLIP'
    info = N('ShaderNodeObjectInfo')
    em = N('ShaderNodeEmission')
    mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    tr = N('ShaderNodeBsdfTransparent'); ms = N('ShaderNodeMixShader'); out = N('ShaderNodeOutputMaterial')
    L = nt.links.new
    L(info.outputs['Color'], em.inputs['Color'])
    L(tex.outputs['Alpha'], mul.inputs[0]); L(info.outputs['Alpha'], mul.inputs[1])
    L(mul.outputs[0], ms.inputs['Fac']); L(tr.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2])
    L(ms.outputs[0], out.inputs['Surface'])
    return m


def flat_material():
    m = bpy.data.materials.get('SWFlat')
    if m:
        return m
    m = bpy.data.materials.new('SWFlat')
    m.use_nodes = True
    m.surface_render_method = 'BLENDED'
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    info = N('ShaderNodeObjectInfo'); em = N('ShaderNodeEmission'); tr = N('ShaderNodeBsdfTransparent')
    ms = N('ShaderNodeMixShader'); out = N('ShaderNodeOutputMaterial')
    L = nt.links.new
    L(info.outputs['Color'], em.inputs['Color'])
    L(info.outputs['Alpha'], ms.inputs['Fac']); L(tr.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2])
    L(ms.outputs[0], out.inputs['Surface'])
    return m


# ---------------------------------------------------------------- a layer: a mesh cut to its alpha
def load_image(path):
    img = bpy.data.images.load(path, check_existing=False)
    img.alpha_mode = 'STRAIGHT'
    return img


def alpha_of(img):
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    return px[3::4].reshape(h, w)[::-1]          # row 0 = the picture's top


def layer_mesh(sc, coll, name, img, depth, mat):
    a = alpha_of(img)
    ys, xs = np.nonzero(a > .03)
    if not len(xs):
        return None, None
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    step = float(min(20, max(7, max(x1 - x0, y1 - y0) / 10)))
    nx, ny = int(math.ceil((x1 - x0) / step)) + 2, int(math.ceil((y1 - y0) / step)) + 2
    gx0, gy0 = x0 - step, y0 - step
    occ = np.zeros((ny, nx), bool)
    for j in range(ny):
        ya, yb = int(max(0, gy0 + j * step)), int(min(C, gy0 + (j + 1) * step))
        for i in range(nx):
            xa, xb = int(max(0, gx0 + i * step)), int(min(C, gx0 + (i + 1) * step))
            if yb > ya and xb > xa and a[ya:yb, xa:xb].max() > .03:
                occ[j, i] = True
    grown = occ.copy()
    grown[1:, :] |= occ[:-1, :]; grown[:-1, :] |= occ[1:, :]; grown[:, 1:] |= occ[:, :-1]; grown[:, :-1] |= occ[:, 1:]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    verts, pts = {}, []

    def vert(i, j):
        if (i, j) not in verts:
            X, Y = gx0 + i * step, gy0 + j * step
            v = bm.verts.new(U((X, Y)))
            verts[(i, j)] = (v, (X / C, 1 - Y / C))
            pts.append((X, Y))
        return verts[(i, j)]
    for j in range(ny):
        for i in range(nx):
            if not grown[j, i]:
                continue
            cs = [vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)]
            f = bm.faces.new([c[0] for c in cs][::-1])
            for lp, c in zip(f.loops, cs[::-1]):
                lp[uvl].uv = c[1]
    bm.verts.index_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = (0, depth, 0)
    ob.data.materials.append(mat)
    ob.color = (0, 0, 0, 1)
    return ob, np.array(pts, float)


# ---------------------------------------------------------------- weights from regions
def in_poly(P, poly):
    x, y = P[:, 0], P[:, 1]
    inside = np.zeros(len(P), bool)
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        cond = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-9) + x1)
        inside ^= cond
    return inside


def seg_dist(P, a, b):
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(1e-9, ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1), t


def region(P, poly, feather):
    ins = in_poly(P, poly)
    d = np.full(len(P), 1e9)
    for i in range(len(poly)):
        d = np.minimum(d, seg_dist(P, poly[i], poly[(i + 1) % len(poly)])[0])
    t = np.clip(1 - d / max(1e-6, feather), 0, 1)
    return np.where(ins, 1.0, t * t * (3 - 2 * t))


def chain_split(P, chain):
    """How a chain's region is shared between its bones: by where a point lies along the chain, blended at joints."""
    nb = len(chain) - 1
    best = np.full(len(P), 1e9); seg = np.zeros(len(P), int); frac = np.zeros(len(P))
    for i in range(nb):
        d, t = seg_dist(P, chain[i], chain[i + 1])
        m = d < best
        best[m], seg[m], frac[m] = d[m], i, t[m]
    W = np.zeros((nb, len(P)))
    for v in range(len(P)):
        i, u = seg[v], frac[v]
        W[i, v] = 1
        if u < .3 and i > 0:
            k = (.3 - u) / .6
            W[i - 1, v], W[i, v] = k, 1 - k
        elif u > .7 and i < nb - 1:
            k = (u - .7) / .6
            W[i + 1, v], W[i, v] = k, 1 - k
    return W


def main_weights(P, bones):
    W = {'root': np.ones(len(P))}
    for b in bones:
        if not b.get('poly'):
            continue
        w = region(P, b['poly'], b['feather'])
        for k in W:
            W[k] = W[k] * (1 - w)
        if b.get('chain'):
            S = chain_split(P, b['chain'])
            for i in range(len(S)):
                W['%s%d' % (b['name'], i)] = w * S[i]
        else:
            W[b['name']] = w
    return W


# ---------------------------------------------------------------- the rig
class Rig:
    pass


def build_rig(sid, sc, colls):
    spec = rigspec.RIG[sid]
    meta = json.load(open(os.path.join(PARTS, sid, 'parts.json')))
    R = Rig()
    R.sid, R.spec, R.sc, R.colls, R.meta = sid, spec, sc, colls, meta
    R.spot = spec.get('spot', '#FFFFFF')
    R.layers = {}
    R.fx = []
    # the armature
    ad = bpy.data.armatures.new('Rig')
    arm = bpy.data.objects.new('Rig', ad)
    colls['art'].objects.link(arm)
    for o in sc.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = ad.edit_bones
    up = Vector((0, 0, .9))
    root = eb.new('root'); root.head = U(spec['foot']); root.tail = root.head + up
    R.springs = []
    R.rest = {}                                         # bone -> its head, canvas px
    R.rest['root'] = spec['foot']
    pend = []
    for b in spec['bones']:
        if b.get('chain'):
            ch = b['chain']
            for i in range(len(ch) - 1):
                e = eb.new('%s%d' % (b['name'], i)); e.head, e.tail = U(ch[i]), U(ch[i + 1])
                R.rest[e.name] = ch[i]
                if i:
                    e.parent = eb['%s%d' % (b['name'], i - 1)]
                else:
                    pend.append((e.name, b['parent']))
                if b.get('spring'):
                    R.springs.append((e.name, b['spring']))
        else:
            e = eb.new(b['name']); e.head = U(b['pivot']); e.tail = e.head + up
            R.rest[e.name] = b['pivot']
            pend.append((e.name, b['parent']))
            if b.get('spring'):
                R.springs.append((e.name, b['spring']))
    for L in meta['layers']:
        if L['name'] == 'main':
            continue
        e = eb.new(L['name']); e.head = U(L['pivot']); e.tail = e.head + up
        R.rest[e.name] = L['pivot']
        pend.append((e.name, L['parent'] or 'root'))
    for d in spec.get('dots', []):
        pass
    for name, par in pend:
        eb[name].parent = eb[par] if par in eb else eb['root']
    for b in eb:
        b.use_connect = False
        b.align_roll(Vector((0, -1, 0)))                # local Z at the camera: rotation_euler.z turns it in the picture
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    R.arm = arm
    R.bones = [pb.name for pb in arm.pose.bones]
    # the layers
    pixel = sid.startswith('L')
    for L in meta['layers']:
        img = load_image(os.path.join(PARTS, sid, L['name'] + '.png'))
        ob, P = layer_mesh(sc, colls['art'], L['name'], img, -0.1 * L['z'], art_material(img, pixel))
        if ob is None:
            continue
        if L['name'] == 'main':
            W = main_weights(P, spec['bones'])
            for name, w in W.items():
                idx = np.nonzero(w > .002)[0]
                if not len(idx):
                    continue
                vg = ob.vertex_groups.new(name=name)
                for i in idx:
                    vg.add([int(i)], float(w[i]), 'REPLACE')
        else:
            vg = ob.vertex_groups.new(name=L['name'])
            vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        mod = ob.modifiers.new('Rig', 'ARMATURE')
        mod.object = arm
        R.layers[L['name']] = ob
    for d in spec.get('dots', []):                      # a lamp on a bone: a flat disc, lit by its alpha
        ob = poly_obj(sc, colls['art'], d['name'], disc_pts(d['r'] * K, 14), -0.45)
        ob.location = U(d['at'], -0.45)
        ob.color = hexc(d['col'], 0)
        vg = ob.vertex_groups.new(name=d['parent'])
        vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        # the disc's vertices are in its own space: bake its place into the mesh so the armature can carry it
        for v in ob.data.vertices:
            v.co = v.co + Vector((ob.location.x, 0, ob.location.z))
        ob.location = (0, -0.45, 0)
        mod = ob.modifiers.new('Rig', 'ARMATURE'); mod.object = arm
        R.layers[d['name']] = ob
    R.bare = load_image(os.path.join(PARTS, sid, 'bare.png'))
    return R


# ---------------------------------------------------------------- keys
def key(pb, f, rot=0., sx=1., sy=1., x=0., y=0., s=None):
    if s is not None:
        sx = sy = s
    pb.rotation_euler = (0, 0, math.radians(rot))
    pb.scale = (sx, sy, 1)
    pb.location = (x * K, y * K, 0)
    pb.keyframe_insert('rotation_euler', frame=f)
    pb.keyframe_insert('scale', frame=f)
    pb.keyframe_insert('location', frame=f)


def key_alpha(ob, f, a, white=None):
    c = list(ob.color)
    ob.color = (c[0] if white is None else white, c[1], c[2], a)
    ob.keyframe_insert('color', frame=f)


def springs(R, n, loop):
    """Bake the simulated bones: each is a damped spring on its angle about the pose it was keyed to, kicked by the
    acceleration of its own head (so it lags what carries it and overshoots when that stops)."""
    sc, arm = R.sc, R.arm
    dt, sub = 1.0 / FPS, 6
    for name, (kk, cc, inertia) in R.springs:
        pb = arm.pose.bones[name]
        L = max(.3, (pb.bone.tail_local - pb.bone.head_local).length)
        heads, tg, base = [], [], []
        for f in range(n):
            sc.frame_set(f)
            M = arm.matrix_world @ pb.matrix
            d = M.to_3x3() @ Vector((0, 1, 0))
            heads.append(M.translation.copy())
            tg.append(math.atan2(-d.x, d.z))
            base.append(pb.rotation_euler.z)
        for i in range(1, n):                            # unwrap
            while tg[i] - tg[i - 1] > math.pi: tg[i] -= 2 * math.pi
            while tg[i] - tg[i - 1] < -math.pi: tg[i] += 2 * math.pi
        th, om = tg[0], 0.0
        off = [0.0] * n
        for cyc in range(3 if loop else 1):
            for f in range(n):
                p0 = heads[(f - 1) % n] if loop else heads[max(0, f - 1)]
                p2 = heads[(f + 1) % n] if loop else heads[min(n - 1, f + 1)]
                acc = (p2 - 2 * heads[f] + p0) / (dt * dt)
                for s in range(sub):
                    perp = Vector((-math.cos(th), 0, -math.sin(th)))
                    al = -kk * (th - tg[f]) - cc * om - inertia * acc.dot(perp) / L
                    om += al * dt / sub
                    th += om * dt / sub
                off[f] = max(-.5, min(.5, th - tg[f]))
        if not loop:
            for f in range(n):
                if f >= n - 4:
                    off[f] *= (n - 1 - f) / 4.0
            off[0] = 0.0
        for f in range(n):
            pb.rotation_euler = (0, 0, base[f] + off[f])
            pb.keyframe_insert('rotation_euler', frame=f)


def fit(R, n, limit):
    """Keep the sticker inside its clip's box: on a frame where a swing, a stretch or a hop would carry it past
    `limit` (units from the middle) the whole rig is eased back by that much - and if it is simply too big on that
    frame (a square turning on its corner) it is drawn a little smaller. Done on the ROOT bone (an armature modifier
    ignores where the armature object stands). Measured on the deformed meshes; returns the biggest shift."""
    sc, arm = R.sc, R.arm
    root = arm.pose.bones['root']

    def boxes():
        out = []
        for f in range(n):
            sc.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            x0 = z0 = 1e9; x1 = z1 = -1e9
            for name, ob in R.layers.items():
                if ob.color[3] < .05:
                    continue
                oe = ob.evaluated_get(dg)
                me = oe.to_mesh()
                co = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get('co', co)
                oe.to_mesh_clear()
                co = co.reshape(-1, 3)
                x0, x1 = min(x0, float(co[:, 0].min())), max(x1, float(co[:, 0].max()))
                z0, z1 = min(z0, float(co[:, 2].min())), max(z1, float(co[:, 2].max()))
            out.append((x0, x1, z0, z1, tuple(root.location), tuple(root.scale)))
        return out

    def soften(vals, worst):
        m = [worst(vals[max(0, i - 2):i + 3]) for i in range(n)]
        k = (1, 2, 3, 2, 1)
        out = []
        for i in range(n):
            acc = sum(k[j] * m[min(n - 1, max(0, i + j - 2))] for j in range(5)) / 9
            out.append(worst([acc, vals[i]]))
        return out
    far = lambda v: max(v, key=abs)
    B = boxes()
    ss = soften([min(1.0, 2 * limit / max(1e-6, b[1] - b[0]), 2 * limit / max(1e-6, b[3] - b[2])) for b in B], min)
    if min(ss) < .999:
        for f in range(n):
            k = 1.0 if f in (0, n - 1) else ss[f]
            root.scale = (B[f][5][0] * k, B[f][5][1] * k, 1)
            root.keyframe_insert('scale', frame=f)
        B = boxes()
    need = []
    for x0, x1, z0, z1, loc, scl in B:
        dx = limit - x1 if x1 > limit else (-limit - x0 if x0 < -limit else 0.0)
        dz = limit - z1 if z1 > limit else (-limit - z0 if z0 < -limit else 0.0)
        need.append((dx, dz))
    dxs, dzs = soften([q[0] for q in need], far), soften([q[1] for q in need], far)
    for f in range(n):
        if f in (0, n - 1):
            continue
        root.location = (B[f][4][0] + dxs[f], B[f][4][1] + dzs[f], 0)
        root.keyframe_insert('location', frame=f)
    return round(max(max(abs(a), abs(b)) for a, b in zip(dxs, dzs)), 2)


# ---------------------------------------------------------------- effect pieces (flat shapes, keyed whole)
def disc_pts(r, n=14):
    return [(r * math.cos(i * 2 * math.pi / n), r * math.sin(i * 2 * math.pi / n)) for i in range(n)]


def star_pts(r_out, r_in, n, rnd=None, jag=.0):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        if rnd and jag:
            r *= 1 + rnd.uniform(-jag, jag)
        a = i * math.pi / n + math.pi / 2
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def poly_obj(sc, coll, name, pts, depth):
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0, z)) for x, z in pts]
    c = bm.verts.new((0, 0, 0))
    for i in range(len(vs)):
        bm.faces.new([c, vs[i], vs[(i + 1) % len(vs)]][::-1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.data.materials.append(flat_material())
    ob.location = (0, depth, 0)
    return ob


def key_fx(ob, f, at, depth, rot=0., s=1., sx=None, sy=None, col=None):
    p = U(at, depth)
    ob.location = p
    ob.rotation_euler = (0, math.radians(rot), 0)
    ob.scale = (s if sx is None else sx, 1, s if sy is None else sy)
    ob.keyframe_insert('location', frame=f); ob.keyframe_insert('rotation_euler', frame=f); ob.keyframe_insert('scale', frame=f)
    if col is not None:
        ob.color = col
        ob.keyframe_insert('color', frame=f)


def fx_piece(R, kind, n, f0, life, at, size, col, behind=False, vel=(0, 0), g=0., spin=0., pop=True, ink=False, rnd=None,
             step=False, big=True):
    """One flat shape that lives from f0 for `life` frames: a comic 'star' burst, a 'pix' square, a 'bar', a 'bolt'.
    at / vel / g in canvas px (px a frame, px a frame^2, y down)."""
    rnd = rnd or random.Random(1)
    coll = R.colls['fxb' if behind else 'fxf']
    depth = (.6 if behind else -.6) + rnd.uniform(-.05, .05)
    r = size * K
    half = getattr(R, 'box', 13) / 2.0
    c0 = U(at)
    if kind == 'star' and behind and big:                # a burst behind the sticker: as big as the clip's box lets it be,
        at = (C / 2, C / 2)                              # from the middle of the box, so its points show all round
        r = min(max(r, 5.4), (half - .1) / (1.1 if ink else 1.0))
    elif kind == 'star':
        r = min(r, (half - .12 - max(abs(c0.x), abs(c0.z))) / 1.2)
    if kind == 'star':
        pts = [(x * (1 - .13 * rnd.random()), z * (1 - .13 * rnd.random())) for x, z in star_pts(r, r * .6, 13)]
    elif kind == 'pix':
        pts = [(-r, -r), (r, -r), (r, r), (-r, r)]
    elif kind == 'bar':
        pts = [(-r * 3.2, -r * .45), (r * 3.2, -r * .45), (r * 3.2, r * .45), (-r * 3.2, r * .45)]
    elif kind == 'bolt':
        pts = [(-.15 * r, r), (.35 * r, .15 * r), (.05 * r, .1 * r), (.3 * r, -r), (-.4 * r, -.05 * r), (-.05 * r, 0)]
    elif kind == 'dash':
        pts = [(-r * .16, -r), (r * .16, -r), (r * .05, r), (-r * .05, r)]
    else:
        pts = disc_pts(r)
    obs = []
    if ink:
        k_ink = 1.1 if kind == 'star' else 1.16
        o2 = poly_obj(R.sc, coll, 'fxink', [(x * k_ink, z * k_ink) for x, z in pts], depth + .02)
        obs.append((o2, hexc('#0B0B0D')))
    o = poly_obj(R.sc, coll, 'fx' + kind, pts, depth)
    obs.append((o, hexc(col)))
    R.fx.extend(x[0] for x in obs)
    rot0 = rnd.uniform(-20, 20) if kind in ('star', 'bolt') else 0
    for ob, c in obs:
        for f in range(n):
            u = (f - f0) / max(1, life)
            if f < f0 or u >= 1:
                key_fx(ob, f, at, ob.location.y, s=0.0, col=c[:3] + (0,))
                continue
            t = f - f0
            x = at[0] + vel[0] * t
            y = at[1] + vel[1] * t + .5 * g * t * t
            if pop and kind == 'star':
                s = (.5 + .5 * min(1, u / .18)) if u < .18 else 1.0 if u < .5 else 1 - ((u - .5) / .5) ** 2
            elif pop:
                s = (.35 + 1.0 * min(1, u / .22)) if u < .22 else (1.35 - .35 * min(1, (u - .22) / .2)) if u < .42 else 1 - ((u - .42) / .58) ** 2
            else:
                s = 1 - u ** 2
            if step:
                s = math.ceil(s * 4) / 4
            q = U((x, y))
            if kind != 'star' and max(abs(q.x), abs(q.z)) > half - r * 1.5 - .05:     # gone before the box's edge cuts it
                s = 0.0
            key_fx(ob, f, (x, y), ob.location.y, rot=rot0 + spin * t, s=max(0, s), col=c[:3] + (1,))
    return o


# ---------------------------------------------------------------- the exit, the same for every sticker
def clip_burn(R, n):
    """It glitches (a colour-split shiver), tears into rows, flashes white and bursts into pixels of itself."""
    sc, colls = R.sc, R.colls
    rnd = random.Random(zlib.crc32(R.sid.encode()))
    root = R.arm.pose.bones['root']
    BREAK, TEAR = 6, 3
    jit = [0, 10, -14, 0, 0, 0]
    for f in range(n):
        key(root, f, x=jit[f] if f < len(jit) else 0, sx=1 + (.04 if f in (1, 2) else 0), sy=1 - (.03 if f in (1, 2) else 0))
        for b in R.bones:
            if b != 'root':
                key(R.arm.pose.bones[b], f)
    for name, ob in R.layers.items():
        base = 0.0 if name in R.hidden else 1.0
        for f in range(n):
            key_alpha(ob, f, base if f < TEAR else 0.0)
    # ghosts: the picture's shape in two inks, pulled apart for two frames
    sil = sil_material(R.bare)
    for col, dx in (('#1FC8FF', -26), ('#FF2E93', 26)):
        g, _ = layer_mesh(sc, colls['art'], 'ghost', R.bare, .12, sil)
        for f in range(n):
            a = 1.0 if f in (1, 2) else 0.0
            g.color = hexc(col, a); g.keyframe_insert('color', frame=f)
            g.location = (dx * K * (1 if f == 1 else -1.4), .12, 0); g.keyframe_insert('location', frame=f)
    # the white sticker under the torn picture, then the flash
    fl, _ = layer_mesh(sc, colls['art'], 'flash', R.bare, .08, sil)
    for f in range(n):
        a = 1.0 if TEAR <= f <= BREAK + 1 else 0.0
        s = 1.0 if f < BREAK else (1.07 if f == BREAK else .8)
        fl.color = (1, 1, 1, a); fl.keyframe_insert('color', frame=f)
        fl.scale = (s, 1, s); fl.keyframe_insert('scale', frame=f)
    # the picture in blocks
    a = alpha_of(R.bare)
    ys, xs = np.nonzero(a > .05)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    NB = 7
    bw, bh = (x1 - x0) / NB, (y1 - y0) / NB
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    mat = art_material(R.bare)
    for j in range(NB):
        row_dx = rnd.choice((-1, 1)) * rnd.uniform(18, 46)
        for i in range(NB):
            xa, ya = x0 + i * bw, y0 + j * bh
            if a[int(ya):int(ya + bh), int(xa):int(xa + bw)].mean() < .08:
                continue
            bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
            mx, my = xa + bw / 2, ya + bh / 2
            cs = [(xa, ya + bh), (xa + bw, ya + bh), (xa + bw, ya), (xa, ya)]
            vs = [bm.verts.new(((X - mx) * K, 0, (my - Y) * K)) for X, Y in cs]
            fc = bm.faces.new(vs[::-1])
            for lp, (X, Y) in zip(fc.loops, cs[::-1]):
                lp[uvl].uv = (X / C, 1 - Y / C)
            me = bpy.data.meshes.new('blk'); bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new('blk', me)
            colls['fxf'].objects.link(ob)
            ob.data.materials.append(mat)
            ang = math.atan2(my - cy, mx - cx) + rnd.uniform(-.5, .5)
            sp = rnd.uniform(16, 40)
            vx, vy = math.cos(ang) * sp, math.sin(ang) * sp - rnd.uniform(6, 20)
            die = rnd.uniform(7, 12.5)
            q = rnd.choice((0, 90, 180, 270))
            for f in range(n):
                if f < TEAR:
                    al, px_, py_, s, rot = 0.0, mx, my, 1.0, 0
                elif f < BREAK:
                    al, px_, py_, s, rot = 1.0, mx + row_dx * (1 if f == TEAR else -.6 if f == TEAR + 1 else .25), my, 1.0, 0
                else:
                    t = f - BREAK
                    al = 1.0
                    px_ = mx + vx * t
                    py_ = my + vy * t + .5 * 3.4 * t * t
                    s = max(0.0, math.ceil((1 - t / die) * 4) / 4)
                    rot = q if t > die * .45 else 0
                if f >= n - 1:
                    s = 0.0
                qq = U((px_, py_))
                if max(abs(qq.x), abs(qq.z)) > 6.5 - max(bw, bh) * K * .75:
                    s = 0.0
                ob.location = U((px_, py_), -.3 - .001 * (j * NB + i)); ob.keyframe_insert('location', frame=f)
                ob.scale = (s, 1, s); ob.keyframe_insert('scale', frame=f)
                ob.rotation_euler = (0, math.radians(rot), 0); ob.keyframe_insert('rotation_euler', frame=f)
                ob.color = (0, 0, 0, al); ob.keyframe_insert('color', frame=f)
    # loose pixels in its spot colour and in white
    for k in range(16):
        ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(22, 52)
        fx_piece(R, 'pix', n, BREAK + rnd.choice((0, 0, 1, 2)), rnd.randint(7, 11), (cx + math.cos(ang) * 60, cy + math.sin(ang) * 60),
                 rnd.uniform(11, 22), rnd.choice((R.spot, R.spot, '#FFFFFF', '#0B0B0D')), vel=(math.cos(ang) * sp, math.sin(ang) * sp - 10),
                 g=3.0, pop=False, rnd=rnd, step=True)
    fx_piece(R, 'star', n, BREAK, 4, (cx, cy), 400, R.spot, behind=True, rnd=rnd, big=False)


# ---------------------------------------------------------------- build + render
def build(sid, clip):
    import anims
    importlib.reload(rigspec); importlib.reload(anims)
    n, box = CLIPS[clip]
    old = bpy.context.preferences.edit.keyframe_new_interpolation_type
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    try:
        sc, colls = scene()
        R = build_rig(sid, sc, colls)
        R.n, R.clip, R.box = n, clip, box
        R.hidden = set(anims.HIDDEN.get(sid, ()))            # layers that only show while acting (speed lines)
        if clip == 'burn':
            clip_burn(R, n)
        else:
            anims.play(R, clip, n, key, key_alpha, fx_piece)
            springs(R, n, False)        # the idle is played once now and then, from rest back to rest
            R.fit = fit(R, n, box / 2 - .47)
    finally:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = old
    sc.camera.data.ortho_scale = box
    sc.render.resolution_x = sc.render.resolution_y = int(box * PX)
    sc.frame_start, sc.frame_end = 0, n - 1
    sc.frame_set(0)
    return R


def render_clip(sid, clip, save=False):
    R = build(sid, clip)
    sc, colls = R.sc, R.colls
    n, box = CLIPS[clip]
    done = []
    for p in PASSES:
        out = os.path.join(OUT, sid, clip, p)
        os.makedirs(out, exist_ok=True)
        for old in os.listdir(out):
            if old.endswith('.png'):
                os.remove(os.path.join(out, old))
        if p != 'art' and not len(colls[p].objects):
            continue
        for q in PASSES:
            colls[q].hide_render = q != p
        sc.render.filepath = os.path.join(out, '')
        bpy.ops.render.render(animation=True)
        done.append(p)
    for q in PASSES:
        colls[q].hide_render = False
    json.dump({'frames': n, 'fps': FPS, 'box': [-box / 2, -box / 2, box, box], 'px': PX, 'passes': done,
               'spot': R.spot, 'unit_px': K}, open(os.path.join(OUT, sid, clip, 'clip.json'), 'w'))
    if save:
        os.makedirs(RIGS, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RIGS, sid + '_' + clip + '.blend'), copy=True)
    return dict(sid=sid, clip=clip, frames=n, passes=done, bones=len(R.bones), springs=len(R.springs), layers=len(R.layers), fx=len(R.fx),
                fit=getattr(R, 'fit', 0))


def render_symbol(sid, clips=None, save=True):
    out = []
    for clip in (clips or CLIPS):
        out.append(render_clip(sid, clip, save=save and clip == 'hit'))
    return out


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    clips = None
    if '--clips' in argv:
        i = argv.index('--clips'); clips = argv[i + 1].split(','); del argv[i:i + 2]
    for s in (argv or rigspec.ORDER):
        print(render_symbol(s, clips), flush=True)

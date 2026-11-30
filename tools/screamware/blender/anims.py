"""SCREAMWARE symbol acting: what every bone does on every frame of land / idle / hit (stickrig.py keys it, simulates
the spring bones on top and renders). The exit (burn) is the same glitch-and-shatter for all: stickrig.clip_burn.

A clip is a function act(f, n, P, A, R):
  P  poses: add(P, bone, rot=deg, x=px, y=px (up), sx=, sy=, s=)   - offsets add, scales multiply
  A  layer alphas: A[layer] = 0..1 (layers in HIDDEN are 0 unless set)
Distances are canvas px (the art is ~912 px tall or wide); the idle is a 32-frame loop and must start on rest.
"""
import math, random, zlib

TAU = 2 * math.pi
HIDDEN = {'H4': ('lines',), 'ST': ('lineB0', 'lineB1', 'lineB2'), 'L4': ('led',)}


def sn(f, period, ph=0.0): return math.sin(TAU * (f / period + ph)) - math.sin(TAU * ph)      # 0 on frame 0, whatever its phase
def cs(f, period): return .5 - .5 * math.cos(TAU * f / period)                                  # 0 -> 1 -> 0, at rest on frame 0
def sm(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def env(f, a, b, c, d): return sm((f - a) / max(1e-6, b - a)) * (1 - sm((f - c) / max(1e-6, d - c)))
def bump(f, f0, dur):
    u = (f - f0) / dur
    return math.sin(math.pi * u) if 0 <= u <= 1 else 0.


def kf(f, keys):
    """Smooth through (frame, value) keys."""
    if f <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if f <= b:
            return va + (vb - va) * sm((f - a) / max(1e-6, b - a))
    return keys[-1][1]


def buzz(f, f0, f1, amp):
    """A shake: flips every frame, swelling in fast and dying away."""
    if f < f0 or f > f1: return 0.
    u = (f - f0) / max(1, f1 - f0)
    return amp * (1 if (f - f0) % 2 == 0 else -1) * min(1, u * 5) * (1 - u) ** .7


def hsh(*k):
    return (zlib.crc32(repr(k).encode()) % 20001) / 10000.0 - 1.0


def add(P, bone, rot=0., x=0., y=0., sx=1., sy=1., s=None):
    p = P.setdefault(bone, dict(rot=0., x=0., y=0., sx=1., sy=1.))
    if s is not None: sx = sy = s
    p['rot'] += rot; p['x'] += x; p['y'] += y; p['sx'] *= sx; p['sy'] *= sy


def named(R, prefix):
    return [L for L in R.meta['layers'] if L['name'].startswith(prefix) and L['name'] != 'main']


# ------------------------------------------------------------------------------------------------ shared moves
def base_land(f, n, P):
    add(P, 'root', sx=kf(f, [(0, 1.17), (2, .91), (4, 1.05), (6, .985), (8, 1.)]), sy=kf(f, [(0, .80), (2, 1.08), (4, .96), (6, 1.012), (8, 1.)]))


def base_idle(f, n, P, amt=1.0):
    add(P, 'root', sx=1 - .007 * amt * sn(f, 32), sy=1 + .014 * amt * sn(f, 32))


def hop(f, P, f0=4, up=70, crouch=.88, land=None):
    """Crouch, jump, land with a squash, settle - on the root."""
    land = land or f0 + 9
    add(P, 'root', y=up * bump(f, f0, land - f0),
        sx=kf(f, [(0, 1), (f0 - 1, 1 / crouch ** .5), (f0 + 2, .93), (land - 1, .97), (land + 1, 1.12), (land + 4, .97), (land + 7, 1)]),
        sy=kf(f, [(0, 1), (f0 - 1, crouch), (f0 + 2, 1.12), (land - 1, 1.04), (land + 1, .86), (land + 4, 1.04), (land + 7, 1)]))


# ------------------------------------------------------------------------------------------------ H1 the Screamer
def h1_idle(f, n, P, A, R):
    base_idle(f, n, P)
    s1, s2 = sn(f, 32), sn(f, 16)
    add(P, 'head', rot=1.3 * s1 + .5 * hsh('h1', f // 2) * env(f, 18, 20, 26, 28), y=3 * s2)
    add(P, 'jaw', y=-11 * cs(f, 16), sy=1 + .04 * cs(f, 16))
    add(P, 'brow', sy=1 + .05 * max(0, s1), y=4 * max(0, s1))
    add(P, 'handL', y=6 * s1, rot=2 * s1)
    add(P, 'handR', y=-6 * s1, rot=-2 * s1)
    for i, L in enumerate(named(R, 'drop')):          # one after another a drop runs down, drips off, and beads again
        t0 = 2 + i * 2.5
        u = (f - t0) / 11.0
        if 0 <= u <= 1:
            add(P, L['name'], y=-52 * u * u, sy=1 + .3 * u)
            A[L['name']] = 1 - sm((u - .6) / .4)
        elif u > 1:
            A[L['name']] = sm((f - t0 - 11) / 4.0)
            add(P, L['name'], s=.6 + .4 * sm((f - t0 - 11) / 4.0))


def h1_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'jaw', y=-18 * bump(f, 0, 6))
    add(P, 'handL', y=-14 * bump(f, 0, 7)); add(P, 'handR', y=-14 * bump(f, 1, 7))


def h1_hit(f, n, P, A, R):
    scream = env(f, 5, 8, 19, 25)
    wind = env(f, 0, 3, 5, 7)
    add(P, 'root', sy=1 - .06 * wind + .05 * scream, sx=1 + .04 * wind - .02 * scream)
    add(P, 'head', y=-12 * wind + 20 * scream, rot=-4 * scream + buzz(f, 8, 20, 2.2), x=buzz(f, 8, 20, 7), sy=1 + .07 * scream)
    add(P, 'jaw', y=10 * wind - 62 * scream, sy=1 - .18 * wind + .46 * scream, sx=1 + .1 * scream)
    add(P, 'brow', s=1 + .3 * scream, y=12 * scream)
    add(P, 'handL', y=-30 * scream, rot=7 * scream, x=-6 * scream)
    add(P, 'handR', y=-30 * scream, rot=-7 * scream, x=6 * scream)
    for i, L in enumerate(named(R, 'drop')):          # the sweat flies off him
        dx, dy = L['centre'][0] - 560, L['centre'][1] - 420
        d = math.hypot(dx, dy) or 1
        go = sm((f - 6 - i % 3) / 6)
        back = sm((f - 20) / 6)
        k = 95 * go * (1 - back)
        add(P, L['name'], x=dx / d * k, y=-dy / d * k, s=1 + .5 * go * (1 - back))
        A[L['name']] = 1 - .0 * go


def h1_fx(R, n, fx, rnd):
    fx(R, 'star', n, 6, 12, (560, 430), 520, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'star', n, 7, 9, (560, 430), 380, '#FFFFFF', behind=True, rnd=rnd)
    for k in range(10):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(24, 42)
        fx(R, 'pix', n, 7 + k % 3, 9, (560 + math.cos(a) * 260, 430 + math.sin(a) * 260), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=2.5, pop=False, rnd=rnd, step=True)


# ------------------------------------------------------------------------------------------------ H2 the Brain in a Jar
def h2_idle(f, n, P, A, R):
    base_idle(f, n, P, .6)
    s1, s2 = sn(f, 32), sn(f, 16)
    add(P, 'brain', y=9 * s1, rot=2.2 * sn(f, 32, .2))
    add(P, 'lobeL', s=1 + .035 * s2)
    add(P, 'lobeR', s=1 - .035 * s2)
    add(P, 'liquid', rot=1.6 * sn(f, 32, .25), y=3 * s2)
    add(P, 'lid', rot=2.2 * hsh('lid', f) * env(f, 20, 21, 24, 26), y=5 * bump(f, 20, 5))


def h2_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'brain', y=-26 * bump(f, 0, 5) + 14 * bump(f, 5, 5))
    add(P, 'lid', y=22 * bump(f, 1, 6), rot=5 * bump(f, 1, 6))
    add(P, 'liquid', rot=5 * sn(f, 8) * (1 - f / (n - 1)))


def h2_hit(f, n, P, A, R):
    pop = bump(f, 5, 11)
    zap = env(f, 6, 8, 18, 22)
    add(P, 'root', sy=kf(f, [(0, 1), (4, .92), (7, 1.06), (11, .98), (14, 1)]), sx=kf(f, [(0, 1), (4, 1.07), (7, .96), (11, 1.01), (14, 1)]),
        x=buzz(f, 7, 19, 6))
    add(P, 'lid', y=96 * pop, rot=16 * sn(f, 14, .1) * pop)
    add(P, 'brain', y=30 * zap, s=1 + .16 * zap, rot=4 * sn(f, 5) * zap)
    add(P, 'lobeL', s=1 + .12 * zap * (1 if f % 4 < 2 else -.4))
    add(P, 'lobeR', s=1 + .12 * zap * (-.4 if f % 4 < 2 else 1))
    add(P, 'liquid', rot=6 * sn(f, 7) * zap, y=10 * zap)


def h2_fx(R, n, fx, rnd):
    fx(R, 'star', n, 6, 12, (512, 560), 540, R.spot, behind=True, ink=True, rnd=rnd)
    for k in range(7):
        at = (rnd.choice((371, 641)) + rnd.uniform(-60, 60), 505 + rnd.uniform(-70, 50))
        fx(R, 'bolt', n, 7 + k * 2, 4, at, rnd.uniform(60, 95), rnd.choice(('#FFFFFF', '#FFE312')), ink=True, rnd=rnd)
    for k in range(9):
        fx(R, 'pix', n, 6 + k % 3, 9, (512 + rnd.uniform(-220, 220), 215), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(rnd.uniform(-16, 16), -rnd.uniform(26, 46)), g=4.5, pop=False, rnd=rnd, step=True)


# ------------------------------------------------------------------------------------------------ H3 the Reaper
def h3_idle(f, n, P, A, R):
    base_idle(f, n, P, .7)
    s1 = sn(f, 32)
    add(P, 'hood', rot=1.6 * s1)
    add(P, 'skull', rot=-2.2 * sn(f, 32, .08))
    add(P, 'jaw', y=-(5 + 5 * sn(f, 8)) * env(f, 8, 10, 22, 24))      # a dry chuckle
    add(P, 'scythe', rot=2.6 * sn(f, 32, .12))
    add(P, 'cloakL', rot=2.4 * sn(f, 32, .3))


def h3_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'scythe', rot=-9 * bump(f, 0, 6) + 4 * bump(f, 6, 5))
    add(P, 'jaw', y=-14 * bump(f, 0, 6))
    add(P, 'hood', rot=3 * bump(f, 1, 7))


def h3_hit(f, n, P, A, R):
    swing = kf(f, [(0, 0), (5, 13), (8, -27), (11, -20), (17, 5), (22, -2), (26, 0)])
    add(P, 'scythe', rot=swing)
    add(P, 'root', sx=kf(f, [(0, 1), (5, .96), (8, 1.05), (14, 1)]), sy=kf(f, [(0, 1), (5, 1.04), (8, .95), (14, 1)]),
        rot=kf(f, [(0, 0), (5, 2.5), (8, -4), (15, 0)]))
    laugh = env(f, 8, 10, 21, 25)
    add(P, 'hood', rot=3 * sn(f, 6) * laugh, y=8 * abs(sn(f, 6)) * laugh)
    add(P, 'skull', rot=-5 * laugh + 3 * sn(f, 6) * laugh, y=6 * laugh)
    add(P, 'jaw', y=-(20 + 12 * sn(f, 4)) * laugh)
    add(P, 'cloakL', rot=6 * sn(f, 9) * laugh)


def h3_fx(R, n, fx, rnd):
    fx(R, 'star', n, 8, 11, (470, 470), 520, R.spot, behind=True, ink=True, rnd=rnd)
    for k in range(12):                                # the blade's wake, in pixels
        a = math.radians(200 + k * 9)
        at = (672 + math.cos(a) * 520, 760 + math.sin(a) * 520)
        fx(R, 'pix', n, 7 + k // 4, 6, at, rnd.uniform(14, 26), rnd.choice(('#FFFFFF', R.spot)), vel=(-6, 8), pop=False, rnd=rnd, step=True)


# ------------------------------------------------------------------------------------------------ H4 the Chatter Teeth
def h4_chatter(f, f0, f1, period=3.0, close=11.0):
    if f < f0 or f > f1: return 0.
    return -close * abs(math.sin(math.pi * (f - f0) / period))


def h4_idle(f, n, P, A, R):
    base_idle(f, n, P, .6)
    c = h4_chatter(f, 8, 17)
    add(P, 'upper', rot=c)
    add(P, 'root', y=5 * abs(sn(f, 6)) * env(f, 8, 9, 16, 18))
    look = 13 * sn(f, 32, .1)
    add(P, 'pupilL', x=look, y=4 * sn(f, 16)); add(P, 'pupilR', x=look, y=4 * sn(f, 16))
    add(P, 'key', sy=max(.12, abs(math.cos(TAU * (f - 8) / 16))) if 8 <= f <= 24 else 1.)
    A['lines'] = 1.0 if 9 <= f <= 16 and f % 2 else 0.0


def h4_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'upper', rot=-12 * bump(f, 0, 4) - 5 * bump(f, 5, 4))
    add(P, 'pupilL', y=-10 * bump(f, 0, 6)); add(P, 'pupilR', y=-10 * bump(f, 0, 6))


def h4_hit(f, n, P, A, R):
    hop(f, P, f0=3, up=44, land=11)
    on = env(f, 4, 6, 21, 24)
    add(P, 'upper', rot=13 * on * (1 - .0) + (h4_chatter(f, 7, 22, 2.0, 24.0)) * on)
    add(P, 'key', sy=max(.12, abs(math.cos(TAU * f / 7))) if 4 <= f <= 23 else 1.)
    add(P, 'pupilL', x=14 * sn(f, 5) * on, y=10 * sn(f, 7) * on); add(P, 'pupilR', x=-14 * sn(f, 5) * on, y=10 * sn(f, 6) * on)
    add(P, 'eyeL1', s=1 + .12 * on); add(P, 'eyeR1', s=1 + .12 * on)
    A['lines'] = 1.0 if 6 <= f <= 22 and f % 2 == 0 else 0.0


def h4_fx(R, n, fx, rnd):
    fx(R, 'star', n, 5, 12, (580, 620), 560, R.spot, behind=True, ink=True, rnd=rnd)
    for k in range(8):
        fx(R, 'pix', n, 8 + k * 2 % 9, 7, (860 + rnd.uniform(-30, 40), 640 + rnd.uniform(-60, 60)), rnd.uniform(12, 22),
           rnd.choice(('#FFFFFF', R.spot)), vel=(rnd.uniform(20, 44), rnd.uniform(-22, 10)), g=3, pop=False, rnd=rnd, step=True)


# ------------------------------------------------------------------------------------------------ the pixel lows
def l1_idle(f, n, P, A, R):
    base_idle(f, n, P, .5)
    add(P, 'root', rot=1.4 * sn(f, 32))
    add(P, 'slot', x=-250 * env(f, 4, 10, 18, 24))            # the shutter slides open, the drive reads, it shuts


def l1_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'slot', x=-60 * bump(f, 0, 7))


def l1_hit(f, n, P, A, R):
    hop(f, P, f0=3, up=64, land=13)
    flip = (f - 4) / 10.0
    add(P, 'root', sx=math.cos(TAU * flip) if 0 <= flip <= 1 else 1.)      # a full flip in the air
    add(P, 'slot', x=-250 * (bump(f, 14, 6) + .6 * bump(f, 20, 6)))


def l2_idle(f, n, P, A, R):
    add(P, 'root', y=12 * sn(f, 32), rot=1.5 * sn(f, 32, .25))
    beat = bump(f, 3, 5) + .7 * bump(f, 9, 5)
    add(P, 'heartL', s=1 + .11 * beat); add(P, 'heartR', s=1 + .11 * beat)
    add(P, 'mouth', sy=1 + .12 * sn(f, 16), sx=1 - .05 * sn(f, 16))
    add(P, 'armL', rot=7 * sn(f, 32)); add(P, 'armR', rot=-7 * sn(f, 32))
    add(P, 'hemL', rot=3 * sn(f, 16)); add(P, 'hemR', rot=-3 * sn(f, 16, .2))


def l2_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'armL', rot=-16 * bump(f, 0, 7)); add(P, 'armR', rot=16 * bump(f, 0, 7))
    add(P, 'mouth', sy=1 + .3 * bump(f, 0, 6))


def l2_hit(f, n, P, A, R):
    up = kf(f, [(0, 0), (4, -18), (9, 86), (15, 30), (21, 8), (26, 0)])
    add(P, 'root', y=up, s=kf(f, [(0, 1), (4, .9), (9, 1.08), (16, 1)]), rot=7 * sn(f, 9) * env(f, 9, 11, 20, 25))
    love = env(f, 5, 8, 19, 24)
    add(P, 'heartL', s=1 + .5 * love * (1 + .12 * sn(f, 4))); add(P, 'heartR', s=1 + .5 * love * (1 + .12 * sn(f, 4, .5)))
    add(P, 'mouth', sy=1 + .5 * love, sx=1 + .22 * love)
    add(P, 'armL', rot=-28 * love + 8 * sn(f, 5) * love); add(P, 'armR', rot=28 * love - 8 * sn(f, 5) * love)
    add(P, 'hemL', rot=6 * sn(f, 6) * env(f, 2, 6, 20, 26)); add(P, 'hemR', rot=-6 * sn(f, 6, .3) * env(f, 2, 6, 20, 26))


def l3_idle(f, n, P, A, R):
    base_idle(f, n, P, .5)
    add(P, 'root', rot=2.2 * sn(f, 32))
    add(P, 'jaw', y=-16 * abs(sn(f, 8)) * env(f, 8, 9, 23, 25))


def l3_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'jaw', y=-30 * bump(f, 0, 5) - 12 * bump(f, 5, 4))


def l3_hit(f, n, P, A, R):
    laugh = env(f, 4, 6, 21, 25)
    add(P, 'root', rot=-9 * laugh + 3 * sn(f, 6) * laugh, y=20 * abs(sn(f, 6)) * laugh,
        sy=kf(f, [(0, 1), (3, .92), (6, 1.06), (10, 1)]), sx=kf(f, [(0, 1), (3, 1.06), (6, .97), (10, 1)]))
    add(P, 'jaw', y=-(46 + 30 * sn(f, 4)) * laugh)


def l3_fx(R, n, fx, rnd):
    generic_hit_fx(R, n, fx, rnd)
    for x in (355, 688):                                # its eyes light up
        fx(R, 'pix', n, 6, 15, (x, 492), 50, R.spot, pop=True, rnd=rnd)
        fx(R, 'pix', n, 7, 12, (x, 492), 24, '#FFFFFF', pop=True, rnd=rnd)


def l4_idle(f, n, P, A, R):
    add(P, 'cam', rot=8 * sn(f, 32))                         # it sweeps the street
    A['led'] = 1.0 if 4 <= (f % 16) < 8 else 0.0


def l4_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'cam', rot=-12 * bump(f, 0, 5) + 5 * bump(f, 5, 5))
    A['led'] = 1.0 if f < 4 else 0.0


def l4_hit(f, n, P, A, R):
    add(P, 'cam', rot=kf(f, [(0, 0), (3, 10), (6, -22), (9, -14), (12, -22), (15, -14), (20, 4), (25, 0)]),
        s=kf(f, [(0, 1), (5, 1), (7, 1.14), (17, 1.1), (22, 1)]))
    add(P, 'root', sx=1 + .04 * bump(f, 5, 5), sy=1 - .04 * bump(f, 5, 5))
    A['led'] = 1.0 if 5 <= f <= 22 and f % 2 == 0 else 0.0


def l4_fx(R, n, fx, rnd):
    generic_hit_fx(R, n, fx, rnd)
    for k in range(3):
        fx(R, 'disc', n, 7 + k * 4, 6, (773, 497), 40 + k * 6, '#FF2A1A', pop=True, rnd=rnd)


def l5_idle(f, n, P, A, R):
    base_idle(f, n, P, .5)
    add(P, 'root', rot=2 * sn(f, 32))
    add(P, 'stream', y=-7 * (f % 8))                          # the sand falls


def l5_land(f, n, P, A, R):
    base_land(f, n, P)


def l5_hit(f, n, P, A, R):
    hop(f, P, f0=3, up=58, land=17)
    add(P, 'spin', rot=-360 * sm((f - 4) / 13.0))            # over it goes, all the way round
    A['stream'] = 0.0 if 4 <= f <= 18 else 1.0
    add(P, 'stream', y=-7 * (f % 8) if f < 24 else 0)


# ------------------------------------------------------------------------------------------------ feature symbols
def zp_common(f, n, P, A, R, heat=1.0):
    if f == 0 or f >= n - 1:
        return
    add(P, 'spark', rot=28 * hsh('sp', f) * heat, s=1 + .16 * hsh('ss', f) * heat)
    for i, L in enumerate(named(R, 'ray')):
        A[L['name']] = 1.0 if (f + i) % 3 else 0.25
    for i, L in enumerate(named(R, 'glitch')):
        add(P, L['name'], x=16 * hsh('g', i, f // 3) * heat)


def zp_idle(f, n, P, A, R):
    base_idle(f, n, P)
    add(P, 'fuse0', rot=4 * sn(f, 32)); add(P, 'fuse1', rot=3 * sn(f, 16))
    add(P, 'skull', s=1 + .03 * sn(f, 16))
    zp_common(f, n, P, A, R)


def zp_land(f, n, P, A, R):
    base_land(f, n, P)
    zp_common(f, n, P, A, R)
    add(P, 'fuse0', rot=-12 * bump(f, 0, 6))


def zp_hit(f, n, P, A, R):
    swell = kf(f, [(0, 0), (7, 1), (8, -.5), (11, .25), (15, 0)])
    add(P, 'root', s=1 + .17 * swell, x=buzz(f, 1, 8, 8), rot=buzz(f, 1, 8, 1.6))
    add(P, 'skull', s=1 + .25 * max(0, swell), rot=6 * sn(f, 4) * max(0, swell))
    add(P, 'fuse0', rot=10 * sn(f, 5) * env(f, 0, 2, 12, 20))
    zp_common(f, n, P, A, R, 1 + 1.2 * env(f, 0, 3, 8, 12))
    for i, L in enumerate(named(R, 'glitch')):
        add(P, L['name'], x=90 * bump(f, 7, 9))


def zp_fx(R, n, fx, rnd):
    fx(R, 'star', n, 7, 10, (400, 640), 640, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'star', n, 7, 6, (400, 640), 430, '#FFFFFF', rnd=rnd)
    for k in range(14):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(30, 58)
        fx(R, 'pix', n, 8, rnd.randint(7, 11), (400 + math.cos(a) * 120, 640 + math.sin(a) * 120), rnd.uniform(12, 26),
           rnd.choice((R.spot, '#FFFFFF', '#0B0B0D')), vel=(math.cos(a) * sp, math.sin(a) * sp), g=2.5, pop=False, rnd=rnd, step=True)


def key_idle(f, n, P, A, R):
    base_idle(f, n, P, .5)
    add(P, 'key', y=7 * sn(f, 32), rot=.8 * sn(f, 32, .25))
    add(P, 'cap', y=-3 * sn(f, 32))
    add(P, 'burst', s=1 + .05 * sn(f, 16))
    for i, L in enumerate(named(R, 'lineA')):
        A[L['name']] = 1.0 if sn(f, 32, i * .06) > -.2 else .3
    for i, L in enumerate(named(R, 'spk')):
        add(P, L['name'], rot=14 * sn(f, 32, i * .3), s=1 + .22 * sn(f, 16, i * .33))
    add(P, 'spA', s=1 + .12 * sn(f, 16), rot=6 * sn(f, 32)); add(P, 'spB', s=1 - .12 * sn(f, 16), rot=-6 * sn(f, 32))


def key_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'cap', y=-16 * bump(f, 0, 5))
    for L in named(R, 'lineB'):
        A[L['name']] = 1.0 if f < 5 else 0.0


def key_hit(f, n, P, A, R):
    """Pressed. Hard, twice."""
    press = bump(f, 4, 6) + .7 * bump(f, 13, 5)
    lift = bump(f, 0, 5) + .5 * bump(f, 10, 4)
    add(P, 'key', y=30 * lift - 16 * press, sy=1 - .17 * press, sx=1 + .07 * press)
    add(P, 'cap', y=-30 * press)
    add(P, 'burst', s=1 + .34 * press)
    add(P, 'root', x=buzz(f, 5, 9, 4))
    for L in named(R, 'lineA'):
        A[L['name']] = .2 if press > .3 else 1.0
    for L in named(R, 'lineB'):
        A[L['name']] = 1.0 if press > .3 else 0.0
    for i, L in enumerate(named(R, 'spk')):
        add(P, L['name'], rot=40 * press * (1 if i % 2 else -1), s=1 + .5 * press)
    add(P, 'spA', s=1 + .4 * press, rot=20 * press); add(P, 'spB', s=1 + .4 * press, rot=-20 * press)


def key_fx(R, n, fx, rnd):
    fx(R, 'star', n, 6, 10, (500, 620), 590, R.spot, behind=True, ink=True, rnd=rnd)
    for k in range(12):
        a = rnd.uniform(math.pi, TAU); sp = rnd.uniform(22, 44)
        fx(R, 'pix', n, 6 + (k % 2) * 9, 8, (500 + rnd.uniform(-260, 260), 800), rnd.uniform(12, 24), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=3.5, pop=False, rnd=rnd, step=True)


def gp_wave(f, k, speed=1.0):
    u = (f / 32.0 * 2 * speed - k * .2) % 1.0
    return max(0., math.sin(math.pi * u)) ** 1.5


def gp_idle(f, n, P, A, R):
    base_idle(f, n, P, .5)
    add(P, 'mast', rot=1.3 * sn(f, 32))
    add(P, 'ball', s=1 + .1 * sn(f, 16))
    add(P, 'arrow', y=-10 * abs(sn(f, 16)))
    for i, L in enumerate(named(R, 'bolt')):            # the signal goes out in rings: inner, middle, outer
        w, E = gp_wave(f, i // 2), env(f, 0, 3, 28, 31)
        add(P, L['name'], s=1 + (.18 * w - .1) * E)
        A[L['name']] = 1 - .75 * (1 - w) * E


def gp_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'mast', rot=6 * sn(f, 6) * (1 - f / (n - 1)))
    for i, L in enumerate(named(R, 'bolt')):
        A[L['name']] = .3 if f in (0, 3, 4) else 1.0


def gp_hit(f, n, P, A, R):
    on = env(f, 5, 8, 20, 25)
    add(P, 'root', sy=kf(f, [(0, 1), (4, .9), (8, 1.1), (12, 1.02), (22, 1.02), (26, 1)]), sx=kf(f, [(0, 1), (4, 1.08), (8, .94), (12, 1), (26, 1)]),
        x=buzz(f, 8, 21, 4))
    add(P, 'mast', rot=3 * sn(f, 5) * on)
    add(P, 'ball', s=1 + .5 * on * (1 + .2 * sn(f, 3)))
    add(P, 'arrow', y=-26 * abs(sn(f, 6)) * on, s=1 + .15 * on)
    for i, L in enumerate(named(R, 'bolt')):
        strobe = 1.0 if (f // 2 + i // 2) % 2 == 0 else .15
        add(P, L['name'], s=1 + .45 * on * (.6 + .4 * strobe))
        A[L['name']] = 1 - .7 * (1 - strobe) * min(1, on * 4)


def gp_fx(R, n, fx, rnd):
    fx(R, 'star', n, 7, 12, (512, 300), 600, R.spot, behind=True, ink=True, rnd=rnd)
    for k in range(16):                                  # the upload: data raining down the mast
        x = 512 + rnd.uniform(-150, 150)
        fx(R, 'pix', n, 8 + k % 10, 7, (x, 330 + rnd.uniform(-40, 60)), rnd.uniform(10, 18), rnd.choice((R.spot, '#FFFFFF')),
           vel=(0, rnd.uniform(34, 56)), pop=False, rnd=rnd, step=True)


def chip_idle(f, n, P, A, R):
    base_idle(f, n, P, .5)
    add(P, 'root', rot=1.2 * sn(f, 32))
    add(P, 'core', s=1 + .035 * sn(f, 16))
    add(P, 'skull', rot=7 * sn(f, 32), y=4 * sn(f, 16))
    add(P, 'smoke0', rot=5 * sn(f, 32)); add(P, 'smoke1', rot=4 * sn(f, 32, .15)); add(P, 'smoke2', rot=4 * sn(f, 32, .3))
    for i, L in enumerate(named(R, 'puff')):
        t0 = 2 + i * 7
        u = (f - t0) / 14.0
        if 0 <= u <= 1:
            add(P, L['name'], y=44 * u, x=10 * math.sin(TAU * u), s=1 + .5 * u)
            A[L['name']] = 1 - u
        elif u > 1:
            A[L['name']] = sm((f - t0 - 14) / 5.0)


def chip_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'skull', rot=-14 * bump(f, 0, 6), y=-8 * bump(f, 0, 5))
    add(P, 'core', s=1 + .08 * bump(f, 1, 6))


def chip_hit(f, n, P, A, R):
    hop(f, P, f0=3, up=56, land=11)
    on = env(f, 5, 7, 19, 24)
    add(P, 'core', s=1 + .16 * on * (1 + .25 * sn(f, 4)))
    add(P, 'skull', rot=13 * sn(f, 4) * on, y=12 * abs(sn(f, 4)) * on, s=1 + .2 * on)
    add(P, 'smoke0', rot=9 * sn(f, 7) * on)
    for i, L in enumerate(named(R, 'puff')):
        add(P, L['name'], y=60 * on, s=1 + .6 * on)
        A[L['name']] = 1 - .8 * on


def bs_twitch(f, P, a, b):
    if a <= f <= b:
        add(P, 'screen', x=9 * hsh('tw', f), sx=1 + .02 * hsh('tx', f))


def bs_idle(f, n, P, A, R):
    base_idle(f, n, P, .5)
    s2 = sn(f, 16)
    add(P, 'mouthTop', y=9 * cs(f, 16))
    add(P, 'mouthBot', y=-13 * cs(f, 16))
    add(P, 'tongue', y=5 * sn(f, 32), sx=1 + .04 * s2)
    bs_twitch(f, P, 12, 14)


def bs_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'mouthTop', y=14 * bump(f, 0, 6)); add(P, 'mouthBot', y=-22 * bump(f, 0, 6))
    bs_twitch(f, P, 1, 4)


def bs_hit(f, n, P, A, R):
    shut = env(f, 0, 3, 4, 6)
    scream = env(f, 5, 8, 19, 25)
    add(P, 'root', sy=1 - .07 * shut + .03 * scream, sx=1 + .05 * shut, x=buzz(f, 7, 20, 7), rot=buzz(f, 7, 20, 1.8))
    add(P, 'screen', s=1 + .05 * scream, x=6 * hsh('bs', f) * scream)
    add(P, 'mouthTop', y=-30 * shut + 26 * scream, sx=1 + .06 * scream)
    add(P, 'mouthBot', y=34 * shut - 40 * scream, sx=1 + .06 * scream)
    add(P, 'tongue', y=-12 * scream + 8 * sn(f, 3) * scream, s=1 + .2 * scream)


def bars_fx(R, n, fx, rnd, box, cols, frames):
    x0, y0, x1, y1 = box
    for f0 in frames:
        side = rnd.choice((x0, x1))
        fx(R, 'bar', n, f0, rnd.choice((1, 2, 2, 3)), (side + rnd.uniform(-30, 30), rnd.uniform(y0, y1)), rnd.uniform(14, 26),
           rnd.choice(cols), pop=False, rnd=rnd)


def bs_fx(R, n, fx, rnd):
    fx(R, 'star', n, 6, 12, (560, 430), 640, R.spot, behind=True, ink=True, rnd=rnd)
    bars_fx(R, n, fx, rnd, (300, 200, 880, 640), ('#FF2E93', '#1FC8FF', '#FFFFFF'), [6, 7, 8, 9, 11, 12, 14, 15, 17, 18, 20])
    for k in range(10):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(28, 50)
        fx(R, 'pix', n, 7 + k % 3, 9, (585 + math.cos(a) * 200, 415 + math.sin(a) * 200), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=2, pop=False, rnd=rnd, step=True)


def bs_idle_fx(R, n, fx, rnd):
    bars_fx(R, n, fx, rnd, (300, 200, 880, 640), ('#FF2E93', '#1FC8FF'), [12, 12, 13, 14])


def ds_idle(f, n, P, A, R):
    base_idle(f, n, P, .5)
    add(P, 'skull', rot=2.2 * sn(f, 32), y=4 * sn(f, 16))
    add(P, 'jaw', y=-11 * cs(f, 16))
    if 20 <= f <= 22:
        add(P, 'screen', x=10 * hsh('ds', f))


def ds_land(f, n, P, A, R):
    base_land(f, n, P)
    add(P, 'jaw', y=-22 * bump(f, 0, 6))
    if 1 <= f <= 4:
        add(P, 'screen', x=10 * hsh('dl', f))


def ds_hit(f, n, P, A, R):
    on = env(f, 4, 7, 20, 25)
    add(P, 'root', sy=kf(f, [(0, 1), (3, .93), (7, 1.04), (12, 1)]), sx=kf(f, [(0, 1), (3, 1.05), (7, .98), (12, 1)]), x=buzz(f, 6, 20, 7),
        rot=buzz(f, 6, 20, 1.6))
    add(P, 'screen', x=8 * hsh('dh', f) * on)
    add(P, 'skull', s=1 + .17 * on, y=10 * on, rot=5 * sn(f, 6) * on)
    add(P, 'jaw', y=-(24 + 16 * sn(f, 4)) * on)


def ds_fx(R, n, fx, rnd):
    fx(R, 'star', n, 6, 12, (600, 430), 640, R.spot, behind=True, ink=True, rnd=rnd)
    bars_fx(R, n, fx, rnd, (335, 190, 912, 680), ('#FF2E93', '#FFFFFF', '#0B0B0D'), [5, 6, 7, 8, 9, 10, 12, 13, 15, 16, 18, 19, 21])
    for k in range(10):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(28, 50)
        fx(R, 'pix', n, 7 + k % 3, 9, (620 + math.cos(a) * 200, 430 + math.sin(a) * 200), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=2, pop=False, rnd=rnd, step=True)


def ds_idle_fx(R, n, fx, rnd):
    bars_fx(R, n, fx, rnd, (335, 190, 912, 680), ('#FF2E93', '#FFFFFF'), [20, 20, 21, 22])


# ------------------------------------------------------------------------------------------------ effects by default
def generic_hit_fx(R, n, fx, rnd):
    fx(R, 'star', n, 5, 12, (512, 520), 580, R.spot, behind=True, ink=True, rnd=rnd)
    for k in range(10):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(26, 48)
        fx(R, 'pix', n, 6 + k % 3, 9, (512 + math.cos(a) * 240, 520 + math.sin(a) * 240), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=2.5, pop=False, rnd=rnd, step=True)


def land_fx(R, n, fx, rnd):
    """The slap: a few ink dashes and paper-white pixels kicked out sideways at its foot."""
    fx_, fy = R.spec['foot']
    for side in (-1, 1):
        for k in range(3):
            fx(R, 'pix', n, 0, rnd.randint(5, 8), (512 + side * rnd.uniform(240, 330), 930 + rnd.uniform(-30, 10)), rnd.uniform(10, 18),
               rnd.choice(('#FFFFFF', R.spot, '#0B0B0D')), vel=(side * rnd.uniform(14, 30), -rnd.uniform(4, 18)), g=2.4, pop=False,
               rnd=rnd, step=True)


ACT = {
    'H1': (h1_land, h1_idle, h1_hit), 'H2': (h2_land, h2_idle, h2_hit), 'H3': (h3_land, h3_idle, h3_hit), 'H4': (h4_land, h4_idle, h4_hit),
    'L1': (l1_land, l1_idle, l1_hit), 'L2': (l2_land, l2_idle, l2_hit), 'L3': (l3_land, l3_idle, l3_hit), 'L4': (l4_land, l4_idle, l4_hit),
    'L5': (l5_land, l5_idle, l5_hit),
    'ZP': (zp_land, zp_idle, zp_hit), 'ST': (key_land, key_idle, key_hit), 'GT': (key_land, key_idle, key_hit),
    'GP': (gp_land, gp_idle, gp_hit),
    'FDG': (chip_land, chip_idle, chip_hit), 'FDA': (chip_land, chip_idle, chip_hit), 'FDR': (chip_land, chip_idle, chip_hit),
    'BS': (bs_land, bs_idle, bs_hit), 'DS': (ds_land, ds_idle, ds_hit),
}
HIT_FX = {'H1': h1_fx, 'H2': h2_fx, 'H3': h3_fx, 'H4': h4_fx, 'L3': l3_fx, 'L4': l4_fx, 'ZP': zp_fx, 'ST': key_fx, 'GT': key_fx,
          'GP': gp_fx, 'BS': bs_fx, 'DS': ds_fx}
IDLE_FX = {'BS': bs_idle_fx, 'DS': ds_idle_fx}


def play(R, clip, n, key, key_alpha, fx):
    sid = R.sid
    act = ACT[sid][('land', 'idle', 'hit').index(clip)]
    for f in range(n):
        P, A = {}, {}
        act(f, n, P, A, R)
        for b in R.bones:
            p = P.get(b)
            pb = R.arm.pose.bones[b]
            if p:
                key(pb, f, rot=p['rot'], sx=p['sx'], sy=p['sy'], x=p['x'], y=p['y'])
            else:
                key(pb, f)
        for name, ob in R.layers.items():
            key_alpha(ob, f, A.get(name, 0.0 if name in R.hidden else 1.0))
    rnd = random.Random(zlib.crc32(('%s:%s' % (sid, clip)).encode()))
    if clip == 'hit':
        HIT_FX.get(sid, generic_hit_fx)(R, n, fx, rnd)
    elif clip == 'land':
        land_fx(R, n, fx, rnd)
    elif sid in IDLE_FX:
        IDLE_FX[sid](R, n, fx, rnd)

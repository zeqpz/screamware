"""SCREAMWARE symbol acting, pass 2 (2026-12-01; Engine's review: "Poor animations ... could be improved overall").

What every bone does on every frame of land / idle / hit; stickrig.py keys it, simulates the spring bones on top and
renders it. The exits (burn) are stickrig.clip_burn, in the style EXIT gives each symbol.

What changed from pass 1, against the reviewer's bar (generic land and win motion, a low-framerate idle, stiff tweens):
  * every symbol LANDS its own way (pass 1 shared one squash): the jar's lid clanks, the reaper's scythe rocks, the
    teeth clack, the screens power on like a CRT, the camera swings on its bracket ...
  * every WIN is acted with an animator's spacing - an anticipation, a snap into the action on ease-out curves (not
    smoothsteps), a held, vibrating climax, overshoot and a damped settle - at about twice pass 1's size, with a white
    impact flash on the accent frame and comic FX timed to it: a burst behind, a halftone shock ring, impact lines,
    pixels thrown (pack_sym.py adds motion echoes in the spot colour on the fastest frames)
  * the idles are made to play at the full 30 fps (pack_sym.py no longer halves them) and do something you can see
  * EXIT: four exits instead of one (see stickrig.clip_burn)

A clip is a function act(f, n, P, A, W, R):
  P  poses: add(P, bone, rot=deg, x=px, y=px (up), sx=, sy=, s=)   - offsets add, scales multiply
  A  layer alphas: A[layer] = 0..1 (layers in HIDDEN are 0 unless set)
  W  white flash: W['*'] (all layers) or W[layer] = 0..1
Distances are canvas px (the art is ~912 px tall or wide). land ends on rest, hit starts and ends on rest, idle starts
and ends on rest (it is played once now and then, from rest).
"""
import math, random, zlib

TAU = 2 * math.pi
HIDDEN = {'H4': ('lines',), 'ST': ('lineB0', 'lineB1', 'lineB2'), 'L4': ('led',)}
DOTS = {'L4': ('led',)}
EXIT = {'L1': 'crumble', 'L2': 'crumble', 'L3': 'crumble', 'L5': 'crumble', 'L4': 'zap', 'BS': 'zap', 'DS': 'zap',
        'ST': 'wipe', 'GT': 'wipe', 'ZP': 'boom'}


# ------------------------------------------------------------------------------------------------ curves
def sm(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def eo(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3                       # ease out: snaps, then slows in
def ei(t): t = max(0., min(1., t)); return t ** 3                                 # ease in: gathers speed
def eb(t, k=1.9): t = max(0., min(1., t)) - 1; return 1 + (k + 1) * t ** 3 + k * t ** 2   # out-back: overshoots, comes back
EASE = {'s': sm, 'o': eo, 'i': ei, 'b': eb, 'l': lambda t: max(0., min(1., t))}


def kx(f, keys):
    """Through (frame, value[, ease]) keys; a key's ease shapes the segment that ARRIVES at it (default smooth)."""
    if f <= keys[0][0]: return keys[0][1]
    for k0, k1 in zip(keys, keys[1:]):
        a, va, b, vb = k0[0], k0[1], k1[0], k1[1]
        if f <= b:
            e = EASE[k1[2] if len(k1) > 2 else 's']
            return va + (vb - va) * e((f - a) / max(1e-6, b - a))
    return keys[-1][1]


def sn(f, period, ph=0.0): return math.sin(TAU * (f / period + ph)) - math.sin(TAU * ph)   # 0 on frame 0
def cs(f, period): return .5 - .5 * math.cos(TAU * f / period)                               # 0 -> 1 -> 0 over a period
def env(f, a, b, c, d): return sm((f - a) / max(1e-6, b - a)) * (1 - sm((f - c) / max(1e-6, d - c)))
def bump(f, f0, dur):
    u = (f - f0) / dur
    return math.sin(math.pi * u) if 0 <= u <= 1 else 0.


def wob(f, f0, amp, period=6.0, damp=.32):
    """A damped wobble starting at f0 (0 there), dying away."""
    if f < f0: return 0.
    t = f - f0
    return amp * math.exp(-damp * t) * math.sin(TAU * t / period)


def buzz(f, f0, f1, amp):
    """A shake: flips every frame, swelling in fast and dying away."""
    if f < f0 or f > f1: return 0.
    u = (f - f0) / max(1, f1 - f0)
    return amp * (1 if (f - f0) % 2 == 0 else -1) * min(1, u * 5) * (1 - u) ** .7


def tail(f, n, k=4):
    """1, then down to 0 over the last k frames: whatever is multiplied by it is exactly at rest on the last frame."""
    return 1 - sm((f - (n - 1 - k)) / k)


def hsh(*k):
    return (zlib.crc32(repr(k).encode()) % 20001) / 10000.0 - 1.0


def add(P, bone, rot=0., x=0., y=0., sx=1., sy=1., s=None):
    p = P.setdefault(bone, dict(rot=0., x=0., y=0., sx=1., sy=1.))
    if s is not None: sx = sy = s
    p['rot'] += rot; p['x'] += x; p['y'] += y; p['sx'] *= sx; p['sy'] *= sy


def named(R, prefix):
    return [L for L in R.meta['layers'] if L['name'].startswith(prefix) and L['name'] != 'main']


# ------------------------------------------------------------------------------------------------ shared moves
def slap(f, P, k=1.0):
    """The sticker slapped down on the board: flattened on contact, springing up past its height, settling."""
    add(P, 'root', sx=1 + k * kx(f, [(0, .17), (2, -.08, 'o'), (4, .045), (6, -.015), (8, 0)]),
                   sy=1 + k * kx(f, [(0, -.2), (2, .1, 'o'), (4, -.04), (6, .012), (8, 0)]))


def breathe(f, P, amt=1.0):
    add(P, 'root', sx=1 - .012 * amt * cs(f, 32), sy=1 + .024 * amt * cs(f, 32))


def windup(f, P, f0, f1, deep=.12):
    """Crouch from rest at f0 to its lowest at f1 (the anticipation), on the root."""
    if f < f0: return 0.
    return eo((f - f0) / max(1, f1 - f0)) if f <= f1 else 1.0


def jump(f, P, t0, t1, up, n, squash=.86, land_settle=5):
    """Crouch to t0, leap (ease-out up, ease-in down), land at t1 with a squash, settle - on the root."""
    if t0 <= f <= t1:
        u = (f - t0) / (t1 - t0)
        add(P, 'root', y=up * (1 - (2 * u - 1) ** 2))
    k = 1 - squash
    add(P, 'root',
        sx=kx(f, [(0, 1), (t0 - 2, 1 + k * .8, 'o'), (t0, 1 + k * .5), (t0 + 2, .9, 'o'), (t1 - 1, .97), (t1, 1 + k, 'i'),
                  (t1 + 2, .96, 'o'), (t1 + land_settle, 1.0)]),
        sy=kx(f, [(0, 1), (t0 - 2, squash, 'o'), (t0, squash + .04), (t0 + 2, 1.14, 'o'), (t1 - 1, 1.05), (t1, squash, 'i'),
                  (t1 + 2, 1.05, 'o'), (t1 + land_settle, 1.0)]))


def flash(W, f, at, peak=1.0):
    """The white impact flash on the accent frame, half the next, gone after - at most about half way to white: a
    full white frame read as a blank sticker (pass 2 test)."""
    peak *= .6      # weighted by each colour's own lightness in the material: the ink never greys
    if f == at: W['*'] = max(W.get('*', 0), peak)
    elif f == at + 1: W['*'] = max(W.get('*', 0), peak * .45)
    elif f == at + 2: W['*'] = max(W.get('*', 0), peak * .15)


# ================================================================================================ H1 the Screamer
def h1_land(f, n, P, A, W, R):
    slap(f, P)
    add(P, 'jaw', y=-46 * kx(f, [(0, 0), (2, 1, 'o'), (5, .3), (7, .55), (11, 0)]))       # it lands with a gasp
    add(P, 'head', rot=wob(f, 1, 4.5, 7, .35), y=-10 * bump(f, 0, 4))
    add(P, 'brow', y=14 * bump(f, 1, 7), s=1 + .1 * bump(f, 1, 7))
    add(P, 'handL', y=18 * bump(f, 0, 6), rot=wob(f, 1, -6, 6)); add(P, 'handR', y=18 * bump(f, 1, 6), rot=wob(f, 1, 6, 6))
    for i, L in enumerate(named(R, 'drop')):          # the sweat jumps off his face and lands back on it
        add(P, L['name'], y=26 * bump(f, i % 3, 7), s=1 + .25 * bump(f, i % 3, 7))


def h1_idle(f, n, P, A, W, R):
    breathe(f, P)
    add(P, 'head', rot=3 * sn(f, 32) + 5 * env(f, 12, 14, 18, 21) * (1 if hsh('h1i') > 0 else -1), y=4 * cs(f, 16))
    add(P, 'jaw', y=-22 * (cs(f, 16) if f < 16 else cs(f, 16) * .6), sy=1 + .06 * cs(f, 16))   # whimpers, twice
    add(P, 'brow', y=9 * env(f, 10, 13, 20, 24), s=1 + .08 * env(f, 10, 13, 20, 24))
    add(P, 'handL', y=10 * sn(f, 32), rot=4 * sn(f, 16)); add(P, 'handR', y=-10 * sn(f, 32), rot=-4 * sn(f, 16))
    for i, L in enumerate(named(R, 'drop')):          # one after another a drop runs down, drips off, and beads again
        t0 = 1 + i * 2.6
        u = (f - t0) / 12.0
        if 0 <= u <= 1:
            add(P, L['name'], y=-64 * u * u, sy=1 + .35 * u, sx=1 - .1 * u)
            A[L['name']] = 1 - sm((u - .6) / .4)
        elif u > 1:
            A[L['name']] = sm((f - t0 - 12) / 4.0)
            add(P, L['name'], s=.5 + .5 * sm((f - t0 - 12) / 4.0))


def h1_hit(f, n, P, A, W, R):
    ant = kx(f, [(0, 0), (4, 1, 'o'), (5, .6), (6, 0, 'o')])
    scream = kx(f, [(0, 0), (4, 0), (6, 1, 'o'), (19, 1), (24, 0, 's')])
    T = tail(f, n)
    add(P, 'root', sy=kx(f, [(0, 1), (4, .86, 'o'), (6, 1.16, 'o'), (9, 1.04), (19, 1.04), (22, .95, 'o'), (25, 1.02), (27, 1)]),
        sx=kx(f, [(0, 1), (4, 1.1, 'o'), (6, .9, 'o'), (9, .98), (19, .98), (22, 1.04, 'o'), (25, .99), (27, 1)]))
    add(P, 'head', y=(-22 * ant + 26 * scream) * T, rot=(4 * ant - 5 * scream + buzz(f, 7, 21, 3.2)) * T, x=buzz(f, 7, 21, 11),
        sy=1 + .13 * scream, sx=1 - .05 * scream)
    flap = 1 + .14 * math.sin(f * 2.3) * (f > 7)
    add(P, 'jaw', y=(16 * ant - 92 * scream * flap) * T, sy=1 - .2 * ant + .55 * scream, sx=1 + .14 * scream)
    add(P, 'brow', s=1 + .36 * scream, y=18 * scream - 8 * ant)
    add(P, 'hair', rot=8 * scream * math.sin(f * 1.7) * T)
    add(P, 'handL', y=(-12 * ant - 44 * scream) * T, rot=(10 * scream + buzz(f, 7, 20, 4)) * T, x=-10 * scream)
    add(P, 'handR', y=(-12 * ant - 44 * scream) * T, rot=(-10 * scream - buzz(f, 7, 20, 4)) * T, x=10 * scream)
    flash(W, f, 6)
    for i, L in enumerate(named(R, 'drop')):          # the sweat flies off him, and beads again before the end
        dx, dy = L['centre'][0] - 560, L['centre'][1] - 420
        d = math.hypot(dx, dy) or 1
        go = eo((f - 6 - i % 3) / 7)
        k = 150 * go
        if f < 18:
            add(P, L['name'], x=dx / d * k, y=-dy / d * k - 12 * go * go, s=1 + .55 * go)
            A[L['name']] = 1 - sm((f - 12) / 5)
        else:
            A[L['name']] = sm((f - 20) / 6)
            add(P, L['name'], s=.4 + .6 * sm((f - 20) / 6))


def h1_fx(R, n, fx, rnd):
    fx(R, 'star', n, 6, 16, (560, 430), 520, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'lines', n, 6, 9, (600, 520), 430, '#0B0B0D', behind=True, rnd=rnd, grow=1.35)
    fx(R, 'ring', n, 6, 10, (610, 600), 170, '#FFFFFF', rnd=rnd, grow=2.6)
    fx(R, 'ring', n, 11, 10, (610, 600), 150, R.spot, rnd=rnd, grow=2.8)
    for k in range(7):                                # sound coming out of the mouth
        a = math.radians(-60 + k * 20)
        fx(R, 'dash', n, 7 + (k % 3), 7, (612 + math.sin(a) * 170, 640 + math.cos(a) * 70), 60, '#FFFFFF',
           vel=(math.sin(a) * 30, math.cos(a) * 12), ang=-math.degrees(a) + 90, pop=False, rnd=rnd)
    for k in range(10):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(24, 44)
        fx(R, 'pix', n, 7 + k % 3, 9, (560 + math.cos(a) * 250, 430 + math.sin(a) * 250), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=2.5, pop=False, rnd=rnd, step=True)


# ================================================================================================ H2 the Brain in a Jar
def h2_land(f, n, P, A, W, R):
    slap(f, P, .8)
    add(P, 'lid', y=kx(f, [(0, 0), (2, 34, 'o'), (4, 0, 'i'), (5, 9, 'o'), (6, 0, 'i'), (11, 0)]),
        rot=kx(f, [(0, 0), (2, 8, 'o'), (4, -3), (6, 0), (11, 0)]))
    add(P, 'brain', y=kx(f, [(0, -30), (3, 14, 'o'), (6, -6), (9, 2), (11, 0)]), s=1 + .05 * bump(f, 1, 6))
    add(P, 'liquid', rot=wob(f, 0, 9, 7, .35) * tail(f, n, 3), y=-8 * bump(f, 0, 5))
    add(P, 'label', rot=wob(f, 1, 5, 6, .4) * tail(f, n, 3))


def h2_idle(f, n, P, A, W, R):
    breathe(f, P, .6)
    beat = bump(f, 4, 4) + .7 * bump(f, 9, 4) + bump(f, 20, 4) + .7 * bump(f, 25, 4)     # a heartbeat, twice
    add(P, 'brain', y=12 * sn(f, 32), rot=3 * sn(f, 32, .2), s=1 + .04 * beat)
    add(P, 'lobeL', s=1 + .07 * beat); add(P, 'lobeR', s=1 + .07 * beat)
    add(P, 'liquid', rot=2.5 * sn(f, 32, .25), y=4 * cs(f, 16))
    add(P, 'lid', rot=3 * buzz(f, 14, 20, 1.0), y=7 * bump(f, 14, 6))                    # something knocks from inside
    W['*'] = .05 if f in (15, 17) else 0.0


def h2_hit(f, n, P, A, W, R):
    T = tail(f, n)
    zap = kx(f, [(0, 0), (5, 0), (7, 1, 'o'), (18, 1), (23, 0)])
    add(P, 'root', sy=kx(f, [(0, 1), (4, .85, 'o'), (6, 1.14, 'o'), (9, 1.0), (16, 1.0), (17, .9, 'i'), (19, 1.04, 'o'), (22, 1)]),
        sx=kx(f, [(0, 1), (4, 1.1, 'o'), (6, .92, 'o'), (9, 1.0), (16, 1.0), (17, 1.07, 'i'), (19, .98, 'o'), (22, 1)]),
        x=buzz(f, 7, 18, 7))
    add(P, 'lid', y=kx(f, [(0, 0), (4, -10, 'o'), (7, 175, 'o'), (11, 200, 's'), (16, 0, 'i'), (18, 26, 'o'), (20, 0, 'i'), (27, 0)]),
        rot=kx(f, [(0, 0), (4, 0), (8, -32, 'o'), (12, 24), (16, 0, 'i'), (18, -7), (20, 0), (27, 0)]))
    add(P, 'brain', y=(48 * zap + buzz(f, 7, 18, 9)) * T, s=1 + .22 * zap, rot=(6 * math.sin(f * 1.9) * zap) * T)
    add(P, 'lobeL', s=1 + .17 * zap * (1 if f % 4 < 2 else -.5))
    add(P, 'lobeR', s=1 + .17 * zap * (-.5 if f % 4 < 2 else 1))
    add(P, 'liquid', rot=(10 * math.sin(f * 1.3) * zap + wob(f, 17, 6, 6)) * T, y=14 * zap)
    add(P, 'label', rot=wob(f, 6, 10, 5, .3) * T)
    flash(W, f, 7)
    if f in (10, 13, 16): W['*'] = max(W.get('*', 0), .05)      # the current flickers through it


def h2_fx(R, n, fx, rnd):
    fx(R, 'star', n, 7, 15, (512, 560), 540, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'ring', n, 7, 10, (512, 560), 170, '#FFFFFF', rnd=rnd, grow=2.8)
    fx(R, 'lines', n, 16, 8, (512, 250), 260, '#0B0B0D', rnd=rnd, grow=1.3)       # the lid clanks back on
    for k in range(9):
        at = (rnd.choice((371, 641)) + rnd.uniform(-70, 70), 505 + rnd.uniform(-80, 60))
        fx(R, 'bolt', n, 7 + k * 1.3, 4, at, rnd.uniform(70, 110), rnd.choice(('#FFFFFF', '#FFE312')), ink=True, rnd=rnd)
    for k in range(12):                              # the jar's bubbles shoot out of its neck
        fx(R, 'disc', n, 7 + k % 4, 8, (512 + rnd.uniform(-200, 200), 230), rnd.uniform(10, 20), rnd.choice((R.spot, '#FFFFFF')),
           vel=(rnd.uniform(-16, 16), -rnd.uniform(28, 48)), g=4.0, pop=False, rnd=rnd)


# ================================================================================================ H3 the Reaper
def h3_land(f, n, P, A, W, R):
    slap(f, P, .9)
    add(P, 'scythe', rot=kx(f, [(0, -14), (2, 9, 'o'), (5, -4), (8, 1.5), (11, 0)]))
    add(P, 'hood', rot=wob(f, 0, 5, 7, .35) * tail(f, n, 3), y=-10 * bump(f, 0, 4))
    add(P, 'jaw', y=-28 * bump(f, 1, 4) - 14 * bump(f, 5, 4))                  # a clack of the teeth
    add(P, 'skull', rot=wob(f, 1, 6, 6, .4) * tail(f, n, 3))


def h3_idle(f, n, P, A, W, R):
    breathe(f, P, .7)
    add(P, 'hood', rot=2.6 * sn(f, 32))
    add(P, 'skull', rot=-3.5 * sn(f, 32, .08) + 6 * env(f, 6, 9, 13, 16))      # it cocks its head at you
    add(P, 'jaw', y=-(9 + 9 * math.sin(f * 1.6)) * env(f, 18, 20, 26, 29))     # and chuckles
    add(P, 'scythe', rot=4 * sn(f, 32, .12))
    add(P, 'cloakL', rot=4 * sn(f, 32, .3))


def h3_hit(f, n, P, A, W, R):
    T = tail(f, n, 5)
    swing = kx(f, [(0, 0), (5, 24, 'o'), (6, 24), (8, -46, 'i'), (9, -40, 'o'), (13, -40), (19, 8, 'b'), (23, -2), (27, 0)])
    add(P, 'scythe', rot=swing)
    add(P, 'root', rot=kx(f, [(0, 0), (5, 4, 'o'), (8, -6, 'i'), (11, -3), (16, 1), (21, 0)]),
        sx=kx(f, [(0, 1), (5, .95, 'o'), (8, 1.07, 'i'), (11, 1.0), (27, 1)]), sy=kx(f, [(0, 1), (5, 1.05, 'o'), (8, .93, 'i'), (11, 1.0), (27, 1)]),
        x=buzz(f, 8, 13, 8))
    laugh = kx(f, [(0, 0), (8, 0), (10, 1, 'o'), (21, 1), (25, 0)])
    add(P, 'hood', rot=(4 * math.sin(f * 1.4) * laugh + 3 * kx(f, [(0, 0), (5, 1), (8, -1, 'i'), (12, 0)])) * T,
        y=12 * abs(math.sin(f * 1.4)) * laugh)
    add(P, 'skull', rot=(-7 * laugh + 5 * math.sin(f * 1.4) * laugh) * T, y=9 * laugh, s=1 + .08 * laugh)
    add(P, 'jaw', y=-(30 + 18 * math.sin(f * 2.1)) * laugh)
    add(P, 'cloakL', rot=9 * math.sin(f * .9) * laugh * T)
    flash(W, f, 8, .8)


def h3_fx(R, n, fx, rnd):
    fx(R, 'star', n, 8, 14, (470, 470), 520, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'lines', n, 8, 8, (520, 470), 420, '#0B0B0D', behind=True, rnd=rnd, grow=1.35)
    fx(R, 'ring', n, 9, 9, (470, 480), 160, '#FFFFFF', rnd=rnd, grow=2.7)
    for k in range(16):                              # the blade's wake, in pixels, along its arc
        a = math.radians(196 + k * 7)
        at = (672 + math.cos(a) * 540, 760 + math.sin(a) * 540)
        fx(R, 'pix', n, 7 + k // 5, 7, at, rnd.uniform(14, 28), rnd.choice(('#FFFFFF', R.spot, R.spot)), vel=(-8, 10), pop=False, rnd=rnd, step=True)
    for k in range(4):                               # its laugh, as dashes off the skull
        fx(R, 'dash', n, 11 + k * 3, 5, (300 + k * 30, 330 - k * 20), 50, '#FFFFFF', vel=(-12, -8), ang=50, pop=False, rnd=rnd)


# ================================================================================================ H4 the Chatter Teeth
def chatter(f, f0, f1, period=2.0, close=24.0):
    if f < f0 or f > f1: return 0.
    return -close * abs(math.sin(math.pi * (f - f0) / period))


def h4_land(f, n, P, A, W, R):
    slap(f, P)
    add(P, 'upper', rot=kx(f, [(0, -16), (1, -20, 'o'), (3, 4, 'o'), (5, -10), (7, 2), (9, -3), (11, 0)]))   # clack, clack
    add(P, 'pupilL', y=-14 * bump(f, 0, 5), x=8 * bump(f, 2, 6)); add(P, 'pupilR', y=-14 * bump(f, 0, 5), x=-8 * bump(f, 2, 6))
    add(P, 'key', sy=kx(f, [(0, 1), (2, .4, 'o'), (4, 1, 'o'), (11, 1)]))
    A['lines'] = 1.0 if f in (1, 3) else 0.0


def h4_idle(f, n, P, A, W, R):
    breathe(f, P, .6)
    c = chatter(f, 6, 11, 1.6, 16) + chatter(f, 19, 25, 1.6, 20)
    add(P, 'upper', rot=c)
    add(P, 'root', y=7 * abs(math.sin(f * 1.9)) * (env(f, 6, 7, 10, 12) + env(f, 19, 20, 24, 26)))
    look = 16 * kx(f, [(0, 0), (4, 1, 'o'), (13, 1), (16, -1, 'o'), (26, -1), (31, 0)])
    add(P, 'pupilL', x=look, y=5 * sn(f, 16)); add(P, 'pupilR', x=look, y=5 * sn(f, 16))
    add(P, 'key', sy=max(.15, abs(math.cos(TAU * f / 16))))
    A['lines'] = 1.0 if (7 <= f <= 11 or 20 <= f <= 25) and f % 2 else 0.0


def h4_hit(f, n, P, A, W, R):
    jump(f, P, 6, 15, 82, n)
    add(P, 'root', y=24 * bump(f, 18, 5), rot=kx(f, [(0, 0), (6, 0), (9, -9, 'o'), (12, 7), (15, 0), (27, 0)]))   # and a little one
    on = kx(f, [(0, 0), (5, 0), (7, 1, 'o'), (22, 1), (25, 0)])
    add(P, 'upper', rot=(18 * on + chatter(f, 7, 23, 2.0, 34) * on) * tail(f, n))
    wind = kx(f, [(0, 0), (6, 1, 'o'), (24, 1), (27, 0)])
    add(P, 'key', sy=max(.12, abs(math.cos(TAU * f / 5))) if 1 <= f <= 24 else 1.0, rot=0)
    add(P, 'pupilL', x=18 * math.sin(f * 1.3) * on, y=14 * math.cos(f * 1.3) * on)
    add(P, 'pupilR', x=-18 * math.sin(f * 1.3) * on, y=14 * math.cos(f * 1.1) * on)
    add(P, 'eyeL1', s=1 + .16 * on); add(P, 'eyeR1', s=1 + .16 * on)
    A['lines'] = 1.0 if 7 <= f <= 23 and f % 2 == 0 else 0.0
    flash(W, f, 7, .8)


def h4_fx(R, n, fx, rnd):
    fx(R, 'star', n, 7, 14, (580, 620), 560, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'ring', n, 15, 9, (590, 900), 150, R.spot, rnd=rnd, grow=2.6, flat=.34)                 # where it lands back
    fx(R, 'lines', n, 7, 8, (600, 560), 400, '#0B0B0D', behind=True, rnd=rnd, grow=1.3)
    for k in range(12):                              # chips of teeth and spit
        fx(R, 'pix', n, 8 + k * 2 % 12, 7, (840 + rnd.uniform(-30, 40), 640 + rnd.uniform(-70, 70)), rnd.uniform(12, 22),
           rnd.choice(('#FFFFFF', R.spot, '#FFFFFF')), vel=(rnd.uniform(24, 48), rnd.uniform(-26, 8)), g=3, pop=False, rnd=rnd, step=True)


# ================================================================================================ the pixel lows
def l1_land(f, n, P, A, W, R):
    slap(f, P, 1.1)
    add(P, 'slot', x=kx(f, [(0, 0), (2, -120, 'o'), (5, -20), (7, -50), (11, 0)]))           # the shutter slams open and shut
    add(P, 'root', rot=wob(f, 0, 3.5, 6, .4) * tail(f, n, 3))


def l1_idle(f, n, P, A, W, R):
    breathe(f, P, .6)
    add(P, 'root', rot=2.2 * sn(f, 32), y=6 * cs(f, 32))
    add(P, 'slot', x=-250 * kx(f, [(0, 0), (4, 0), (7, 1, 'o'), (19, 1), (22, 0, 'i'), (31, 0)]) - 18 * buzz(f, 9, 18, 1))  # the drive reads


def l1_hit(f, n, P, A, W, R):
    jump(f, P, 4, 16, 86, n)
    u = (f - 4) / 12.0
    add(P, 'root', sx=math.cos(TAU * 2 * eo(u)) if 0 <= u <= 1 else 1.0)       # two flips in the air
    add(P, 'slot', x=-250 * (kx(f, [(0, 0), (16, 0), (18, 1, 'o'), (21, 0, 'i')]) + .7 * kx(f, [(0, 0), (21, 0), (23, 1, 'o'), (26, 0, 'i')])))
    flash(W, f, 4, .7); flash(W, f, 16, .6)


def l1_fx(R, n, fx, rnd):
    generic_hit_fx(R, n, fx, rnd, at=4)
    fx(R, 'ring', n, 16, 8, (512, 880), 150, R.spot, rnd=rnd, grow=2.6, flat=.34)
    for k in range(6):                               # data bits out of the slot as it reads
        fx(R, 'pix', n, 18 + k, 5, (600, 230), 13, rnd.choice((R.spot, '#FFFFFF')), vel=(rnd.uniform(10, 26), -rnd.uniform(14, 26)),
           g=2, pop=False, rnd=rnd, step=True)


def l2_land(f, n, P, A, W, R):
    add(P, 'root', sx=1 + kx(f, [(0, .26), (2, -.12, 'o'), (4, .07), (6, -.03), (8, .012), (10, 0)]),     # a jelly landing
                   sy=1 + kx(f, [(0, -.3), (2, .15, 'o'), (4, -.07), (6, .03), (8, -.01), (10, 0)]))
    add(P, 'armL', rot=kx(f, [(0, 0), (2, -32, 'o'), (5, 12), (8, -4), (11, 0)])); add(P, 'armR', rot=kx(f, [(0, 0), (2, 32, 'o'), (5, -12), (8, 4), (11, 0)]))
    add(P, 'mouth', sy=1 + .45 * bump(f, 0, 7))
    add(P, 'heartL', s=1 + .25 * bump(f, 2, 5)); add(P, 'heartR', s=1 + .25 * bump(f, 2, 5))


def l2_idle(f, n, P, A, W, R):
    add(P, 'root', y=16 * cs(f, 32), rot=2.5 * sn(f, 32, .25))
    beat = bump(f, 3, 4) + .8 * bump(f, 8, 4) + bump(f, 19, 4) + .8 * bump(f, 24, 4)
    add(P, 'heartL', s=1 + .16 * beat); add(P, 'heartR', s=1 + .16 * beat)
    add(P, 'mouth', sy=1 + .16 * cs(f, 16), sx=1 - .06 * cs(f, 16))
    add(P, 'armL', rot=-12 * cs(f, 16)); add(P, 'armR', rot=12 * cs(f, 16))
    add(P, 'hemL', rot=4 * sn(f, 16)); add(P, 'hemR', rot=-4 * sn(f, 16, .2))


def l2_hit(f, n, P, A, W, R):
    T = tail(f, n, 5)
    up = kx(f, [(0, 0), (4, -22, 'o'), (9, 96, 'o'), (16, 70), (22, 8, 'i'), (24, -6, 'o'), (27, 0)])
    swoop = kx(f, [(0, 0), (5, 6, 'o'), (9, -20, 'o'), (13, 18), (17, -9), (21, 3), (25, 0)])   # it swoops up and sways down
    add(P, 'root', y=up, rot=swoop, s=kx(f, [(0, 1), (4, .88, 'o'), (9, 1.1, 'o'), (16, 1.05), (22, .95), (24, 1.02), (27, 1)]))
    love = kx(f, [(0, 0), (5, 0), (8, 1, 'o'), (20, 1), (24, 0)])
    add(P, 'heartL', s=1 + .55 * love * (1 + .18 * math.sin(f * 2.2))); add(P, 'heartR', s=1 + .55 * love * (1 + .18 * math.sin(f * 2.2 + 1)))
    add(P, 'mouth', sy=1 + .6 * love, sx=1 + .25 * love)
    add(P, 'armL', rot=(-34 * love + 14 * math.sin(f * 1.8) * love) * T); add(P, 'armR', rot=(34 * love - 14 * math.sin(f * 1.8) * love) * T)
    add(P, 'hemL', rot=8 * math.sin(f * 1.2) * T); add(P, 'hemR', rot=-8 * math.sin(f * 1.2 + .4) * T)
    flash(W, f, 8, .6)


def l2_fx(R, n, fx, rnd):
    generic_hit_fx(R, n, fx, rnd, at=8)
    for k in range(8):                               # little hearts float off it (pixel discs in its pink)
        fx(R, 'disc', n, 9 + k * 1.5, 9, (512 + rnd.uniform(-220, 220), 380 + rnd.uniform(-60, 60)), rnd.uniform(14, 24), R.spot,
           vel=(rnd.uniform(-10, 10), -rnd.uniform(14, 26)), pop=True, rnd=rnd)


def l3_land(f, n, P, A, W, R):
    slap(f, P, 1.1)
    add(P, 'jaw', y=kx(f, [(0, 0), (1, -46, 'o'), (3, 0, 'i'), (5, -26, 'o'), (7, 0, 'i'), (11, 0)]))        # clack-clack
    add(P, 'root', rot=wob(f, 1, 4, 6, .4) * tail(f, n, 3))


def l3_idle(f, n, P, A, W, R):
    breathe(f, P, .6)
    add(P, 'root', rot=3.5 * sn(f, 32), y=5 * cs(f, 16))
    add(P, 'jaw', y=-24 * abs(math.sin(f * 1.5)) * env(f, 9, 10, 17, 19) - 10 * bump(f, 24, 5))


def l3_hit(f, n, P, A, W, R):
    laugh = kx(f, [(0, 0), (4, 0), (6, 1, 'o'), (21, 1), (25, 0)])
    T = tail(f, n, 5)
    add(P, 'root', rot=(-11 * laugh + 6 * math.sin(f * 1.5) * laugh) * T, y=30 * abs(math.sin(f * 1.5)) * laugh,
        sy=kx(f, [(0, 1), (4, .86, 'o'), (6, 1.1, 'o'), (9, 1.0), (27, 1)]), sx=kx(f, [(0, 1), (4, 1.1, 'o'), (6, .94, 'o'), (9, 1.0), (27, 1)]))
    add(P, 'jaw', y=-(62 + 40 * math.sin(f * 2.4)) * laugh)
    flash(W, f, 6, .7)


def l3_fx(R, n, fx, rnd):
    generic_hit_fx(R, n, fx, rnd, at=6)
    for x in (355, 688):                             # its eyes light up
        fx(R, 'pix', n, 6, 16, (x, 492), 56, R.spot, pop=True, rnd=rnd)
        fx(R, 'pix', n, 7, 13, (x, 492), 26, '#FFFFFF', pop=True, rnd=rnd)
    for k in range(4):                               # HA HA as dashes off its jaw
        fx(R, 'dash', n, 8 + k * 3, 5, (780 + k * 25, 700 - k * 30), 55, '#FFFFFF', vel=(16, -10), ang=-55, pop=False, rnd=rnd)


def l4_land(f, n, P, A, W, R):
    slap(f, P, .7)
    add(P, 'cam', rot=kx(f, [(0, -22), (2, 10, 'o'), (4, -6), (6, 3), (8, -1), (11, 0)]))              # it swings on its bracket
    A['led'] = 1.0 if f in (2, 3, 6, 7) else 0.0


def l4_idle(f, n, P, A, W, R):
    add(P, 'cam', rot=kx(f, [(0, 0), (6, 11, 'o'), (14, 11), (20, -9, 's'), (27, -9), (31, 0)]))       # it scans the street, stops, scans back
    A['led'] = 1.0 if (f % 8) < 3 else 0.0


def l4_hit(f, n, P, A, W, R):
    add(P, 'cam', rot=kx(f, [(0, 0), (4, 14, 'o'), (7, -26, 'o'), (9, -18), (11, -26), (13, -18), (15, -26), (21, 4, 'b'), (24, -1), (27, 0)]),
        s=kx(f, [(0, 1), (5, .94), (7, 1.2, 'o'), (17, 1.16), (22, 1)]))
    add(P, 'root', sx=1 + .05 * bump(f, 6, 5), sy=1 - .05 * bump(f, 6, 5), x=buzz(f, 7, 12, 6))
    A['led'] = 1.0 if 5 <= f <= 22 and f % 2 == 0 else 0.0
    flash(W, f, 7, .7)


def l4_fx(R, n, fx, rnd):
    generic_hit_fx(R, n, fx, rnd, at=7)
    for k in range(4):                               # the record light pulses
        fx(R, 'disc', n, 7 + k * 4, 6, (773, 497), 42 + k * 6, '#FF2A1A', pop=True, rnd=rnd)
    fx(R, 'ring', n, 8, 9, (773, 497), 110, '#FF2A1A', rnd=rnd, grow=2.6)


def l5_land(f, n, P, A, W, R):
    slap(f, P, 1.0)
    add(P, 'spin', rot=wob(f, 0, 6, 7, .35) * tail(f, n, 3))
    add(P, 'stream', y=-7 * (f % 4))


def l5_idle(f, n, P, A, W, R):
    breathe(f, P, .5)
    add(P, 'spin', rot=3 * sn(f, 32))
    add(P, 'stream', y=-7 * (f % 8) if f < 30 else 0)                         # the sand runs


def l5_hit(f, n, P, A, W, R):
    jump(f, P, 4, 18, 78, n)
    add(P, 'spin', rot=kx(f, [(0, 0), (5, 12, 'o'), (17, -360, 's'), (27, -360)]) + 360 * (f >= 17)
        + wob(f, 18, -8, 6, .35) * tail(f, n, 4))
    A['stream'] = 0.0 if 5 <= f <= 18 else 1.0
    add(P, 'stream', y=-7 * (f % 8) if f < 24 else 0)
    flash(W, f, 18, .6)


def l5_fx(R, n, fx, rnd):
    generic_hit_fx(R, n, fx, rnd, at=5)
    fx(R, 'ring', n, 18, 8, (512, 900), 150, R.spot, rnd=rnd, grow=2.6, flat=.34)
    for k in range(10):                              # sand flung out as it turns
        fx(R, 'pix', n, 8 + k, 6, (512, 520), rnd.uniform(9, 15), R.spot, vel=(rnd.uniform(-34, 34), rnd.uniform(-30, 10)), g=3, pop=False,
           rnd=rnd, step=True)


# ================================================================================================ feature symbols
def zp_common(f, n, P, A, R, heat=1.0):
    if f == 0 or f >= n - 1:
        return
    add(P, 'spark', rot=32 * hsh('sp', f) * heat, s=1 + .2 * hsh('ss', f) * heat)
    for i, L in enumerate(named(R, 'ray')):
        A[L['name']] = 1.0 if (f + i) % 3 else 0.25
    for i, L in enumerate(named(R, 'glitch')):
        add(P, L['name'], x=18 * hsh('g', i, f // 2) * heat)


def zp_land(f, n, P, A, W, R):
    slap(f, P)
    zp_common(f, n, P, A, R, 1.6)
    add(P, 'fuse0', rot=kx(f, [(0, -18), (2, 10, 'o'), (5, -5), (8, 2), (11, 0)]))
    add(P, 'spark', s=1 + .5 * bump(f, 1, 6))


def zp_idle(f, n, P, A, W, R):
    breathe(f, P)
    add(P, 'fuse0', rot=5 * sn(f, 32)); add(P, 'fuse1', rot=4 * sn(f, 16))
    add(P, 'skull', s=1 + .05 * cs(f, 16))
    add(P, 'root', x=buzz(f, 20, 26, 4))                                      # it twitches, about to go
    zp_common(f, n, P, A, R)


def zp_hit(f, n, P, A, W, R):
    T = tail(f, n, 5)
    swell = kx(f, [(0, 0), (7, 1, 'i'), (8, 1.35, 'o'), (10, -.12, 'o'), (13, .08), (17, -.03), (21, 0)])
    add(P, 'root', s=1 + .2 * swell, x=buzz(f, 1, 8, 10) * T, rot=buzz(f, 1, 8, 2.4) * T)
    add(P, 'skull', s=1 + .3 * max(0, swell), rot=8 * math.sin(f * 1.7) * max(0, swell) * T)
    add(P, 'fuse0', rot=14 * math.sin(f * 1.4) * env(f, 0, 2, 9, 16)); add(P, 'fuse1', rot=10 * math.sin(f * 1.9) * env(f, 0, 2, 9, 16))
    add(P, 'spark', s=1 + .9 * env(f, 0, 6, 8, 10))
    zp_common(f, n, P, A, R, 1 + 1.6 * env(f, 0, 3, 8, 12))
    for i, L in enumerate(named(R, 'glitch')):
        add(P, L['name'], x=120 * bump(f, 8, 9))
    flash(W, f, 8)


def zp_fx(R, n, fx, rnd):
    fx(R, 'star', n, 8, 11, (400, 640), 640, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'star', n, 8, 6, (400, 640), 430, '#FFFFFF', rnd=rnd)
    fx(R, 'lines', n, 8, 8, (420, 640), 440, '#0B0B0D', rnd=rnd, grow=1.4)
    fx(R, 'ring', n, 8, 9, (400, 640), 190, '#FFFFFF', rnd=rnd, grow=2.6)
    fx(R, 'ring', n, 12, 9, (400, 640), 170, R.spot, rnd=rnd, grow=2.8)
    for k in range(18):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(30, 60)
        fx(R, 'pix', n, 8 + k % 2, rnd.randint(7, 11), (400 + math.cos(a) * 120, 640 + math.sin(a) * 120), rnd.uniform(12, 26),
           rnd.choice((R.spot, '#FFFFFF', '#0B0B0D')), vel=(math.cos(a) * sp, math.sin(a) * sp), g=2.5, pop=False, rnd=rnd, step=True)
    for k in range(5):                               # sparks off the fuse while it burns down
        fx(R, 'spark', n, 1 + k * 1.4, 4, (776 + rnd.uniform(-40, 40), 206 + rnd.uniform(-40, 40)), rnd.uniform(40, 70), '#FFE312',
           vel=(rnd.uniform(-10, 10), -rnd.uniform(4, 12)), pop=True, rnd=rnd)


def key_land(f, n, P, A, W, R):
    slap(f, P, .9)
    add(P, 'cap', y=kx(f, [(0, -30), (2, 8, 'o'), (4, -4), (7, 0), (11, 0)]))
    add(P, 'burst', s=1 + .25 * bump(f, 0, 5))
    for L in named(R, 'lineB'):
        A[L['name']] = 1.0 if f < 4 else 0.0
    for i, L in enumerate(named(R, 'spk')):
        add(P, L['name'], s=1 + .4 * bump(f, i, 6), rot=20 * bump(f, i, 6))


def key_idle(f, n, P, A, W, R):
    breathe(f, P, .5)
    add(P, 'key', y=10 * cs(f, 32), rot=1.2 * sn(f, 32, .25))
    add(P, 'cap', y=-12 * bump(f, 14, 4) - 8 * bump(f, 19, 3))                # a nervous tap, tap
    add(P, 'burst', s=1 + .08 * cs(f, 16))
    for i, L in enumerate(named(R, 'lineA')):
        A[L['name']] = 1.0 if (f // 3 + i) % 4 else .3
    for i, L in enumerate(named(R, 'spk')):
        add(P, L['name'], rot=20 * sn(f, 32, i * .3), s=1 + .3 * cs(f + i * 5, 16))
    add(P, 'spA', s=1 + .18 * cs(f, 16), rot=10 * sn(f, 32)); add(P, 'spB', s=1 + .18 * cs(f + 8, 16), rot=-10 * sn(f, 32))


def key_hit(f, n, P, A, W, R):
    """Pressed. Hard, twice: it rears up, slams down, and again."""
    press = kx(f, [(0, 0), (4, 0), (6, 1, 'i'), (8, .2, 'o'), (12, 0), (14, 1, 'i'), (16, .2, 'o'), (19, 0)])
    lift = kx(f, [(0, 0), (4, 1, 'o'), (6, 0, 'i'), (12, .8, 'o'), (14, 0, 'i'), (27, 0)])
    add(P, 'key', y=46 * lift - 22 * press, sy=1 - .2 * press + .06 * lift, sx=1 + .09 * press, rot=-5 * lift)
    add(P, 'cap', y=-40 * press + 8 * lift)
    add(P, 'burst', s=1 + .5 * press)
    add(P, 'root', x=buzz(f, 6, 11, 6) + buzz(f, 14, 19, 5))
    for L in named(R, 'lineA'):
        A[L['name']] = 1.0 if lift > .15 else .2
    for L in named(R, 'lineB'):
        A[L['name']] = 1.0 if press > .3 else 0.0
    for i, L in enumerate(named(R, 'spk')):
        add(P, L['name'], rot=50 * press * (1 if i % 2 else -1), s=1 + .6 * press)
    add(P, 'spA', s=1 + .5 * press, rot=25 * press); add(P, 'spB', s=1 + .5 * press, rot=-25 * press)
    flash(W, f, 6, .8); flash(W, f, 14, .6)


def key_fx(R, n, fx, rnd):
    fx(R, 'star', n, 6, 14, (500, 620), 590, R.spot, behind=True, ink=True, rnd=rnd)
    for at in (6, 14):
        fx(R, 'lines', n, at, 7, (500, 760), 380, '#0B0B0D', rnd=rnd, grow=1.3)
        fx(R, 'ring', n, at, 8, (500, 800), 160, '#FFFFFF' if at == 6 else R.spot, rnd=rnd, grow=2.5)
    for k in range(14):
        a = rnd.uniform(math.pi, TAU); sp = rnd.uniform(22, 46)
        fx(R, 'pix', n, 6 + (k % 2) * 8, 8, (500 + rnd.uniform(-260, 260), 820), rnd.uniform(12, 24), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=3.5, pop=False, rnd=rnd, step=True)


def gp_wave(f, k, speed=1.0):
    u = (f / 32.0 * 2 * speed - k * .2) % 1.0
    return max(0., math.sin(math.pi * u)) ** 1.5


def gp_land(f, n, P, A, W, R):
    slap(f, P, .8)
    add(P, 'mast', rot=wob(f, 0, 7, 6, .35) * tail(f, n, 3))
    add(P, 'ball', s=1 + .4 * bump(f, 1, 5))
    for i, L in enumerate(named(R, 'bolt')):
        A[L['name']] = .3 if f in (0, 3, 4) else 1.0
        add(P, L['name'], s=1 + .2 * bump(f, 1 + i // 2, 5))


def gp_idle(f, n, P, A, W, R):
    breathe(f, P, .5)
    add(P, 'mast', rot=1.6 * sn(f, 32))
    add(P, 'ball', s=1 + .18 * cs(f, 8))
    add(P, 'arrow', y=-14 * abs(sn(f, 16)))
    for i, L in enumerate(named(R, 'bolt')):            # the signal goes out in rings: inner, middle, outer
        w, E = gp_wave(f, i // 2), env(f, 0, 3, 28, 31)
        add(P, L['name'], s=1 + (.24 * w - .12) * E)
        A[L['name']] = 1 - .8 * (1 - w) * E


def gp_hit(f, n, P, A, W, R):
    on = kx(f, [(0, 0), (5, 0), (7, 1, 'o'), (20, 1), (25, 0)])
    add(P, 'root', sy=kx(f, [(0, 1), (4, .86, 'o'), (7, 1.16, 'o'), (11, 1.03), (20, 1.03), (23, .97), (26, 1)]),
        sx=kx(f, [(0, 1), (4, 1.1, 'o'), (7, .92, 'o'), (11, 1), (27, 1)]), x=buzz(f, 8, 21, 5))
    add(P, 'mast', rot=4 * math.sin(f * 1.6) * on)
    add(P, 'ball', s=1 + .7 * on * (1 + .25 * math.sin(f * 2.2)))
    add(P, 'arrow', y=-34 * abs(math.sin(f * .9)) * on, s=1 + .2 * on)
    for i, L in enumerate(named(R, 'bolt')):
        strobe = 1.0 if (f // 2 + i // 2) % 2 == 0 else .15
        add(P, L['name'], s=1 + .55 * on * (.6 + .4 * strobe))
        A[L['name']] = 1 - .75 * (1 - strobe) * min(1, on * 4)
    flash(W, f, 7, .6)


def gp_fx(R, n, fx, rnd):
    fx(R, 'star', n, 7, 14, (512, 300), 600, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'ring', n, 7, 9, (512, 205), 140, '#FFFFFF', rnd=rnd, grow=3.0)
    fx(R, 'ring', n, 11, 9, (512, 205), 130, R.spot, rnd=rnd, grow=3.2)
    for k in range(18):                              # the upload: data raining down the mast
        x = 512 + rnd.uniform(-150, 150)
        fx(R, 'pix', n, 8 + k % 12, 7, (x, 320 + rnd.uniform(-40, 60)), rnd.uniform(10, 18), rnd.choice((R.spot, '#FFFFFF')),
           vel=(0, rnd.uniform(36, 58)), pop=False, rnd=rnd, step=True)


def chip_land(f, n, P, A, W, R):
    slap(f, P)
    add(P, 'skull', rot=kx(f, [(0, -20), (2, 12, 'o'), (5, -5), (8, 2), (11, 0)]), y=16 * bump(f, 0, 5))
    add(P, 'core', s=1 + .1 * bump(f, 1, 6))
    W['*'] = .06 if f == 2 else 0.0


def chip_idle(f, n, P, A, W, R):
    breathe(f, P, .5)
    add(P, 'root', rot=1.6 * sn(f, 32))
    add(P, 'core', s=1 + .05 * cs(f, 8))
    add(P, 'skull', rot=9 * sn(f, 32), y=6 * cs(f, 16))
    add(P, 'smoke0', rot=6 * sn(f, 32)); add(P, 'smoke1', rot=5 * sn(f, 32, .15)); add(P, 'smoke2', rot=5 * sn(f, 32, .3))
    for i, L in enumerate(named(R, 'puff')):
        t0 = 2 + i * 7
        u = (f - t0) / 14.0
        if 0 <= u <= 1:
            add(P, L['name'], y=50 * u, x=12 * math.sin(TAU * u), s=1 + .6 * u)
            A[L['name']] = 1 - u
        elif u > 1:
            A[L['name']] = sm((f - t0 - 14) / 5.0)
    W['*'] = .04 if f in (8, 9) else 0.0                                      # the circuit pulses


def chip_hit(f, n, P, A, W, R):
    jump(f, P, 4, 13, 64, n)
    on = kx(f, [(0, 0), (5, 0), (7, 1, 'o'), (19, 1), (24, 0)])
    add(P, 'core', s=1 + .2 * on * (1 + .3 * math.sin(f * 2)))
    add(P, 'skull', rot=kx(f, [(0, 0), (5, 0), (15, 360, 's'), (27, 360)]) - 360 * (f >= 15), y=16 * on, s=1 + .3 * on)
    add(P, 'smoke0', rot=12 * math.sin(f * 1.1) * on)
    for i, L in enumerate(named(R, 'puff')):
        add(P, L['name'], y=70 * on, s=1 + .7 * on)
        A[L['name']] = 1 - .85 * on
    flash(W, f, 5, .6); flash(W, f, 13, .4)


def chip_fx(R, n, fx, rnd):
    generic_hit_fx(R, n, fx, rnd, at=5)
    fx(R, 'ring', n, 13, 8, (512, 900), 150, R.spot, rnd=rnd, grow=2.6, flat=.34)
    for k in range(8):                               # bits fly off its pins
        side = 1 if k % 2 else -1
        fx(R, 'pix', n, 7 + k, 6, (512 + side * 380, 300 + k * 60), rnd.uniform(9, 15), R.spot, vel=(side * rnd.uniform(18, 30), 0),
           pop=False, rnd=rnd, step=True)


def crt_on(f, P, W):
    """A screen powering on: a bright line opens into the picture."""
    add(P, 'screen', sy=kx(f, [(0, .05), (3, 1.06, 'o'), (5, .98), (7, 1.0)]), sx=kx(f, [(0, 1.1), (3, .98, 'o'), (6, 1.0)]))
    if f <= 2: W['*'] = max(W.get('*', 0), [.3, .12, .04][f])


def bs_land(f, n, P, A, W, R):
    slap(f, P, .8)
    crt_on(f, P, W)
    add(P, 'mouthTop', y=kx(f, [(0, 0), (4, 0), (6, 22, 'o'), (9, 0), (11, 0)]))
    add(P, 'mouthBot', y=kx(f, [(0, 0), (4, 0), (6, -34, 'o'), (9, 0), (11, 0)]))


def bs_twitch(f, P, a, b):
    if a <= f <= b:
        add(P, 'screen', x=12 * hsh('tw', f), sx=1 + .03 * hsh('tx', f))


def bs_idle(f, n, P, A, W, R):
    breathe(f, P, .5)
    add(P, 'mouthTop', y=14 * cs(f, 16))
    add(P, 'mouthBot', y=-22 * cs(f, 16))
    add(P, 'tongue', y=8 * sn(f, 32), sx=1 + .06 * cs(f, 16))
    bs_twitch(f, P, 12, 15)
    W['*'] = .05 if f in (12, 14) else 0.0


def bs_hit(f, n, P, A, W, R):
    T = tail(f, n)
    shut = kx(f, [(0, 0), (3, 1, 'o'), (5, 1), (6, 0, 'o')])
    scream = kx(f, [(0, 0), (5, 0), (7, 1, 'o'), (20, 1), (25, 0)])
    add(P, 'root', sy=kx(f, [(0, 1), (3, .88, 'o'), (6, 1.1, 'o'), (9, 1.03), (20, 1.03), (23, .98), (26, 1)]),
        sx=kx(f, [(0, 1), (3, 1.08, 'o'), (6, .94, 'o'), (9, 1.0), (27, 1)]), x=buzz(f, 7, 21, 9) * T, rot=buzz(f, 7, 21, 2.2) * T)
    add(P, 'screen', s=1 + .06 * scream, x=8 * hsh('bs', f) * scream)
    add(P, 'mouthTop', y=(-30 * shut + 40 * scream) * T, sx=1 + .08 * scream)
    add(P, 'mouthBot', y=(34 * shut - 60 * scream) * T, sx=1 + .08 * scream)
    add(P, 'tongue', y=(-16 * scream + 10 * math.sin(f * 2.5) * scream) * T, s=1 + .24 * scream)
    flash(W, f, 6)
    if f in (11, 15, 18): W['*'] = max(W.get('*', 0), .05)


def bars_fx(R, n, fx, rnd, box, cols, frames):
    x0, y0, x1, y1 = box
    for f0 in frames:
        side = rnd.choice((x0, x1))
        fx(R, 'bar', n, f0, rnd.choice((1, 2, 2, 3)), (side + rnd.uniform(-30, 30), rnd.uniform(y0, y1)), rnd.uniform(14, 26),
           rnd.choice(cols), pop=False, rnd=rnd)


def bs_fx(R, n, fx, rnd):
    fx(R, 'star', n, 6, 15, (560, 430), 640, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'lines', n, 6, 9, (585, 420), 420, '#0B0B0D', rnd=rnd, grow=1.35)
    fx(R, 'ring', n, 6, 10, (585, 420), 170, '#FFFFFF', rnd=rnd, grow=2.7)
    bars_fx(R, n, fx, rnd, (300, 200, 880, 640), ('#FF2E93', '#1FC8FF', '#FFFFFF'), [6, 7, 8, 9, 11, 12, 14, 15, 17, 18, 20])
    for k in range(12):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(28, 52)
        fx(R, 'pix', n, 7 + k % 3, 9, (585 + math.cos(a) * 200, 415 + math.sin(a) * 200), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=2, pop=False, rnd=rnd, step=True)


def bs_land_fx(R, n, fx, rnd):
    land_fx(R, n, fx, rnd)
    fx(R, 'bar', n, 0, 3, (585, 420), 100, '#FFFFFF', pop=False, rnd=rnd)


def bs_idle_fx(R, n, fx, rnd):
    bars_fx(R, n, fx, rnd, (300, 200, 880, 640), ('#FF2E93', '#1FC8FF'), [12, 12, 13, 14])


def ds_land(f, n, P, A, W, R):
    slap(f, P, .8)
    crt_on(f, P, W)
    add(P, 'jaw', y=-36 * bump(f, 4, 5))
    add(P, 'skull', s=1 + .1 * bump(f, 3, 6))


def ds_idle(f, n, P, A, W, R):
    breathe(f, P, .5)
    add(P, 'skull', rot=3 * sn(f, 32), y=6 * cs(f, 16))
    add(P, 'jaw', y=-18 * cs(f, 16) - 10 * abs(math.sin(f * 1.6)) * env(f, 22, 24, 28, 30))
    if 20 <= f <= 22:
        add(P, 'screen', x=12 * hsh('ds', f))
    W['*'] = .05 if f in (20, 22) else 0.0


def ds_hit(f, n, P, A, W, R):
    T = tail(f, n)
    on = kx(f, [(0, 0), (4, 0), (7, 1, 'o'), (20, 1), (25, 0)])
    add(P, 'root', sy=kx(f, [(0, 1), (3, .9, 'o'), (7, 1.06, 'o'), (12, 1)]), sx=kx(f, [(0, 1), (3, 1.06, 'o'), (7, .97, 'o'), (12, 1)]),
        x=buzz(f, 7, 21, 9) * T, rot=buzz(f, 7, 21, 2) * T)
    add(P, 'screen', x=10 * hsh('dh', f) * on)
    add(P, 'skull', s=1 + .26 * on, y=14 * on, rot=7 * math.sin(f * 1.5) * on * T)       # it lunges at you, laughing
    add(P, 'jaw', y=-(36 + 22 * math.sin(f * 2.3)) * on)
    flash(W, f, 7)
    if f in (11, 15, 18): W['*'] = max(W.get('*', 0), .05)


def ds_fx(R, n, fx, rnd):
    fx(R, 'star', n, 7, 15, (600, 430), 640, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'lines', n, 7, 9, (640, 440), 420, '#0B0B0D', rnd=rnd, grow=1.35)
    fx(R, 'ring', n, 7, 10, (640, 440), 170, '#FFFFFF', rnd=rnd, grow=2.7)
    bars_fx(R, n, fx, rnd, (335, 190, 912, 680), ('#FF2E93', '#FFFFFF', '#0B0B0D'), [5, 6, 7, 8, 9, 10, 12, 13, 15, 16, 18, 19, 21])
    for k in range(12):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(28, 52)
        fx(R, 'pix', n, 7 + k % 3, 9, (620 + math.cos(a) * 200, 430 + math.sin(a) * 200), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=2, pop=False, rnd=rnd, step=True)


def ds_idle_fx(R, n, fx, rnd):
    bars_fx(R, n, fx, rnd, (335, 190, 912, 680), ('#FF2E93', '#FFFFFF'), [20, 20, 21, 22])


# ------------------------------------------------------------------------------------------------ effects by default
def generic_hit_fx(R, n, fx, rnd, at=5):
    fx(R, 'star', n, at, 14, (512, 520), 580, R.spot, behind=True, ink=True, rnd=rnd)
    fx(R, 'lines', n, at, 8, (512, 520), 420, '#0B0B0D', behind=True, rnd=rnd, grow=1.3)
    fx(R, 'ring', n, at, 9, (512, 520), 170, '#FFFFFF', rnd=rnd, grow=2.6)
    for k in range(10):
        a = rnd.uniform(0, TAU); sp = rnd.uniform(26, 48)
        fx(R, 'pix', n, at + 1 + k % 3, 9, (512 + math.cos(a) * 240, 520 + math.sin(a) * 240), rnd.uniform(12, 22), rnd.choice((R.spot, '#FFFFFF')),
           vel=(math.cos(a) * sp, math.sin(a) * sp), g=2.5, pop=False, rnd=rnd, step=True)


def land_fx(R, n, fx, rnd):
    """The slap: speed lines above it as it arrives, paper-white and spot pixels kicked out at its foot."""
    for k, x in enumerate((380, 512, 644)):
        fx(R, 'dash', n, 0, 3, (x, 120 - k % 2 * 30), 70, '#FFFFFF', vel=(0, 10), ang=0, pop=False, rnd=rnd)
    for side in (-1, 1):
        for k in range(4):
            fx(R, 'pix', n, 0, rnd.randint(5, 8), (512 + side * rnd.uniform(230, 330), 930 + rnd.uniform(-30, 10)), rnd.uniform(10, 18),
               rnd.choice(('#FFFFFF', R.spot, '#0B0B0D')), vel=(side * rnd.uniform(16, 32), -rnd.uniform(6, 20)), g=2.6, pop=False,
               rnd=rnd, step=True)
    fx(R, 'ring', n, 0, 6, (512, 940), 140, '#FFFFFF', rnd=rnd, grow=2.2, flat=.34)


ACT = {
    'H1': (h1_land, h1_idle, h1_hit), 'H2': (h2_land, h2_idle, h2_hit), 'H3': (h3_land, h3_idle, h3_hit), 'H4': (h4_land, h4_idle, h4_hit),
    'L1': (l1_land, l1_idle, l1_hit), 'L2': (l2_land, l2_idle, l2_hit), 'L3': (l3_land, l3_idle, l3_hit), 'L4': (l4_land, l4_idle, l4_hit),
    'L5': (l5_land, l5_idle, l5_hit),
    'ZP': (zp_land, zp_idle, zp_hit), 'ST': (key_land, key_idle, key_hit), 'GT': (key_land, key_idle, key_hit),
    'GP': (gp_land, gp_idle, gp_hit),
    'FDG': (chip_land, chip_idle, chip_hit), 'FDA': (chip_land, chip_idle, chip_hit), 'FDR': (chip_land, chip_idle, chip_hit),
    'BS': (bs_land, bs_idle, bs_hit), 'DS': (ds_land, ds_idle, ds_hit),
}
HIT_FX = {'H1': h1_fx, 'H2': h2_fx, 'H3': h3_fx, 'H4': h4_fx, 'L1': l1_fx, 'L2': l2_fx, 'L3': l3_fx, 'L4': l4_fx, 'L5': l5_fx,
          'ZP': zp_fx, 'ST': key_fx, 'GT': key_fx, 'GP': gp_fx, 'FDG': chip_fx, 'FDA': chip_fx, 'FDR': chip_fx, 'BS': bs_fx, 'DS': ds_fx}
LAND_FX = {'BS': bs_land_fx, 'DS': bs_land_fx}
IDLE_FX = {'BS': bs_idle_fx, 'DS': ds_idle_fx}


def play(R, clip, n, key, key_alpha, fx):
    sid = R.sid
    act = ACT[sid][('land', 'idle', 'hit').index(clip)]
    for f in range(n):
        P, A, W = {}, {}, {}
        act(f, n, P, A, W, R)
        if clip in ('hit', 'idle') and f in (0, n - 1):
            P, A, W = {}, {}, {}                     # exactly the rest pose at both ends
        if clip == 'land' and f == n - 1:
            P, W = {}, {}
        for b in R.bones:
            p = P.get(b)
            pb = R.arm.pose.bones[b]
            if p:
                key(pb, f, rot=p['rot'], sx=p['sx'], sy=p['sy'], x=p['x'], y=p['y'])
            else:
                key(pb, f)
        for name, ob in R.layers.items():
            base = 0.0 if name in R.hidden else 1.0
            a = A.get(name, base)
            if f in (0, n - 1) and clip != 'land':
                a = base
            lamp = name in DOTS.get(sid, ())         # a lamp is a flat colour: a white flash would recolour it
            key_alpha(ob, f, a, white=None if lamp else W.get(name, W.get('*', 0.0)))
    rnd = random.Random(zlib.crc32(('%s:%s' % (sid, clip)).encode()))
    if clip == 'hit':
        HIT_FX.get(sid, generic_hit_fx)(R, n, fx, rnd)
    elif clip == 'land':
        LAND_FX.get(sid, land_fx)(R, n, fx, rnd)
    elif sid in IDLE_FX:
        IDLE_FX[sid](R, n, fx, rnd)

"""Assemble every SCREAMWARE sound from the cleaned generated takes (art/screamware/sfx_raw/clean) and the synthesised
layers (chip.py), master each one against the High Peaks file it replaces, and write
art/screamware/sfx_raw/build/sfx_<stem>[_<n>].wav + build/report.json.

    python build.py [stem ...]

Same file names, same number of takes, the old file's length and loudness: every target comes from
art/screamware/sfx_old_measure.json (measure.py baseline - the High Peaks set, decoded and measured before anything
was replaced). A recipe gets the take number, the old file's length and a seeded generator, and returns stereo; the
mastering (audio.master: trim, fades, loudness to the old file's LUFS, a look-ahead limiter at -6.5 dBFS, no air
shelf) is shared. Loops (reels, money_tick, hover_loop) are built to the old frame count from whole cycles, so the
last sample runs on into the first, and take only a gain.

KEPT, not built here (owner's rule: the HUD's sounds stay; so do the black-and-white intro's own):
ui_click, ui_hover, toggle, bet, slider_tick, menu_open, menu_close, auto_start, auto_stop, skip, spin, intro_*, and
land_brick (index.html INTRO_SFX plays it as the ident's letters land).

Direction (docs/IDEATION.md): lo-fi hacker hardware and comic horror, soft and musical under the music - nothing
shrill (the owner found High Peaks's first set "way too high pitch"). Pitched parts are chip voices (pulse / triangle)
in D major pentatonic, on the same notes the page's ratios expect: the cluster note `line` on D, `ice_mult` on D5,
`glint` on D6 / 0.92, the jackpot ticks on D5 F#5 A5 D6, `mult_double` on D6 E6 F#6.
"""
import os, sys, json, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import chip as C
from audio import SR, hz

CLEAN = os.path.join(A.RAW, 'clean')
BUILD = os.path.join(A.RAW, 'build')
OLD = json.load(open(os.path.join(A.ROOT, 'art', 'screamware', 'sfx_old_measure.json')))
PENTA = ['D', 'E', 'F#', 'A', 'B']
_cache = {}


def pn(i, octave=5):
    """The i-th note of D major pentatonic counted from D<octave> (i may be negative)."""
    return f'{PENTA[i % 5]}{octave + i // 5}'


# ------------------------------------------------------------------ foley pieces (generated takes)
# name: (cleaned take, start s, length s) - picked on the review sheets (review.py raw); spec.py lists the rejects
X = {
    'key1': ('key_press_1', 1.868, .34), 'key2': ('key_press_2', .104, .30),
    'pat1': ('sticker_slap_1', .860, .11), 'pat2': ('sticker_slap_1', 1.455, .12), 'pat3': ('sticker_slap_1', 1.105, .08),
    'rub': ('sticker_slap_1', .205, .36),
    'thud': ('paper_thud_1', .445, .37),
    'clunk1': ('floppy_clunk_1', .102, .34), 'clunk2': ('floppy_clunk_2', .802, .50),
    'peel1': ('sticker_peel_1', .637, .20), 'peel2': ('sticker_peel_2', 1.401, .49),
    'tear1': ('paper_tear_1', .238, .41), 'tear2': ('paper_tear_2', 1.258, .20),
    'seek1': ('floppy_seek_1', .318, .42), 'seek2': ('floppy_seek_1', 1.427, .77), 'seek3': ('floppy_seek_1', 7.59, .64),
    'seek4': ('floppy_seek_1', 2.62, .27), 'seekc': ('floppy_seek_1', 6.33, .15),
    'bub1': ('bubbles_1', .517, .75), 'bub2': ('bubbles_1', 1.35, .75), 'bub3': ('bubbles_1', 3.062, .75),
    'teeth1': ('teeth_1', .72, .77), 'teeth2': ('teeth_2', .10, .75), 'teeth3': ('teeth_2', 1.05, .75),
    'scy1': ('scythe_1', .141, .71), 'scy2': ('scythe_2', 2.478, .90),
    'gasp1': ('gasp_1', 1.72, .39), 'gasp2': ('gasp_2', .218, .34),
    'bone1': ('bone_clack_1', .300, .10), 'bone2': ('bone_clack_1', .425, .13),
    'servo': ('servo_whirr_1', .70, 1.30),
    'sand1': ('sand_1', 1.2, .62), 'sand2': ('sand_1', 2.3, .62), 'sand3': ('sand_1', 3.4, .62),
    'ghost': ('ghost_1', .429, .47),
    'strike1': ('fuse_1', .097, .48), 'fizz1': ('fuse_1', .58, .95), 'strike2': ('fuse_2', .248, .58), 'fizz2': ('fuse_2', 1.40, 1.0),
    'blast1': ('blast_1', .281, 1.22), 'blast2': ('blast_2', .098, 1.50),
    'crt_thump': ('crt_on_1', .116, .43), 'crt_crackle': ('crt_on_1', 1.39, .49),
    'static': ('static_1', .0, 1.12),
    'zap': ('zap_1', 1.25, .62),
    'rewind': ('tape_rewind_1', .71, 1.77), 'rewind_click': ('tape_rewind_1', 2.655, .13),
    'typing': ('typing_1', 1.48, .84),
    'rat1': ('windup_1', .65, .25), 'rat2': ('windup_1', 1.55, .16), 'rat3': ('windup_1', 2.00, .18), 'rat4': ('windup_1', 2.54, .15),
    'rat5': ('windup_1', 3.05, .23), 'rat6': ('windup_1', 3.74, .15),
    'relay1': ('relay_1', 3.338, .04), 'relay2': ('relay_1', 5.248, .04), 'relay3': ('relay_1', 9.316, .04),
    'jar': ('jar_clink_1', .66, .25),
}


def take(key):
    if key not in _cache:
        _cache[key] = A.read_wav(os.path.join(CLEAN, key + '.wav'))[0]
    return _cache[key]


def fo(name, semis=0.0, lp=None, hp=None, dur=None, at=0.0, fout=.03, norm=True):
    """A foley excerpt: cut from its cleaned take at the onset, pitched by resampling (semis), filtered, faded,
    peak-normalised. at / dur: start later / stop sooner inside the excerpt."""
    key, a, d = X[name]
    x = take(key)
    a0 = int((a + at) * SR); b0 = int((a + min(d, at + dur if dur else d)) * SR)
    seg = x[max(0, a0 - int(.004 * SR)):min(len(x), b0)].copy()
    if not at:                                            # snap to the true onset (first point within 30 dB of the top)
        e = A.envelope_db(seg, SR, .002)
        i = int(np.argmax(e > e.max() - 30))
        seg = seg[max(0, i - int(.003 * SR)):]
    if abs(semis) > .05:
        seg = A.pitch_shift_resample(seg, semis)
    if lp:
        seg = A.lp(seg, lp, SR, 2)
    if hp:
        seg = A.hp(seg, hp, SR, 2)
    seg = A.fades(seg, SR, .002, min(fout, len(seg) / SR / 2))
    return seg / (np.abs(seg).max() + 1e-12) if norm else seg


def mixed(*parts):
    """Mono layers of different lengths summed (each starts at 0)."""
    out = np.zeros(max(len(p) for p in parts))
    for p in parts:
        out[:len(p)] += p
    return out


def st(m, width=.25):
    return A.to_stereo(m, width)


def circ_noise(rng, n, lo, hi, tilt=0.0):
    """Band-limited noise that is periodic over n samples (filtered in the frequency domain): loops without a seam."""
    S = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1e-6)) ** 6) / (1 + (f / hi) ** 6)
    if tilt:
        g *= (np.maximum(f, 20) / 1000) ** tilt
    return np.fft.irfft(S * g, n)


# ------------------------------------------------------------------ the board: spin, stops, landings
def reels(k, dur, rng):
    """The reels spinning (looped, its rate following the reels' speed): a drive motor's low whirr on D3 with a soft
    flutter and sixteen stepper ticks to the loop. Every part a whole number of cycles in the loop."""
    n = C.N(dur); t = np.arange(n) / SR
    f0 = 100 / dur                                        # 147.06 Hz: D3 +3 cents, 100 cycles
    hum = sum(np.sin(2 * np.pi * h * f0 * t + ph) / h ** 1.25 for h, ph in zip(range(1, 7), (0, .7, 1.9, .3, 2.5, 1.1)))
    hum += .5 * np.sin(2 * np.pi * 1.5 * f0 * t)           # A3 over it (150 cycles)
    flut = 1 + .32 * np.sin(2 * np.pi * (16 / dur) * t) + .12 * np.sin(2 * np.pi * (3 / dur) * t + 1)
    whirr = circ_noise(rng, n, 280, 1300) * (1 + .5 * np.sin(2 * np.pi * (16 / dur) * t + 1.3))
    ticks = np.zeros(n)
    for i in range(16):
        s = C.click(rng, 520 + 60 * (i % 2), .014, .004)
        ticks[int(i * n / 16) + 40:int(i * n / 16) + 40 + len(s)] += s * (.8 if i % 4 == 0 else .5)
    m = C.Mix(dur)
    m.add(hum * flut, 0, .4); m.add(whirr / (np.abs(whirr).max() + 1e-9), 0, .42, -.2); m.add(ticks, 0, .26, .25)
    return m.x


def reel_stop(k, dur, rng):
    """A column's last tile down: a floppy pushed home - a soft low plastic clunk."""
    src = [('clunk1', 0, 0.0), ('clunk2', 0, 0.0), ('clunk1', -2.5, .18)][k - 1]
    m = C.Mix(dur)
    m.add(fo(src[0], src[1], lp=1500, at=src[2], dur=dur), 0, .9)
    m.add(C.thump(150 - 8 * k, 78, dur, .05), 0, .55)
    return m.x


def land_snow(k, dur, rng):
    """(paper thud) a comic dropped flat: a low papery thump. Also under every reel stop (index.html plays it at .78)."""
    m = C.Mix(dur)
    m.add(fo('thud', [-3, -1, -4.5, -2][k - 1], lp=900, dur=dur), 0, .9)
    m.add(C.thump(rng.uniform(118, 140), 66, dur * .9, .04), 0, .7)
    return m.x


def land_wood(k, dur, rng):
    """(plastic clack) a chunky keycap: a short hollow thock."""
    m = C.Mix(dur)
    m.add(fo(['key1', 'key2', 'key1'][k - 1], [5, 7, 3][k - 1], lp=2400, dur=dur), 0, .9)
    m.add(C.thump(270 + 20 * k, 180, dur, .03), 0, .45)
    return m.x


def land_glass(k, dur, rng):
    """(the jar) glass set down: a low soft clink - a chip ping an octave under High Peaks's, over the jar take."""
    f = [hz('D6'), hz('B5'), hz('A5')][k - 1]
    m = C.Mix(dur)
    m.add(mixed(C.note(f, dur, .05, voice='sine'), .3 * C.note(f * 2.76, dur * .6, .02, voice='sine')), 0, .55, .1)
    m.add(fo('jar', [4, 2, 6][k - 1], lp=3000, dur=dur), 0, .8)
    m.add(C.click(rng, 2100, .008, .002), 0, .25)
    return m.x


def land_cloth(k, dur, rng):
    """(sticker slap) a sticker patted flat."""
    m = C.Mix(dur)
    m.add(fo(['pat1', 'pat2', 'pat1'][k - 1], [0, 0, -3][k - 1], lp=2600, dur=dur), 0, .9)
    m.add(C.noise(rng, dur, 300, 1900, .004, .03), 0, .35)
    m.add(C.thump(170, 100, dur, .03), 0, .35)
    return m.x


def land_soft(k, dur, rng):
    """A soft pad landing: the sticker pat, low."""
    m = C.Mix(dur)
    m.add(fo(['pat2', 'pat1', 'pat2'][k - 1], [-6, -7, -9][k - 1], lp=900, dur=dur), 0, .8)
    m.add(C.thump(150 - 10 * k, 82, dur * .9, .03), 0, .9)
    return m.x


def land_metal(k, dur, rng):
    """(Glitch Bomb) something heavy and hollow: the floppy clunk with a dull iron ring under it."""
    m = C.Mix(dur)
    m.add(fo(['clunk2', 'clunk1', 'clunk2'][k - 1], [-3, -5, -6][k - 1], lp=1800, dur=dur), 0, .9)
    f = 310 + 35 * k
    m.add(mixed(C.note(f, dur, .05, voice='sine'), .4 * C.note(f * 1.48, dur, .03, voice='sine')), .004, .3)
    m.add(C.thump(120, 70, dur * .7, .03), 0, .5)
    return m.x


def land_card(k, dur, rng):
    """(DEL / ALL keys) a keycap dropped on the board: a plastic clack with a papery edge."""
    m = C.Mix(dur)
    m.add(fo(['key2', 'key1'][k - 1], [9, 8][k - 1], lp=3800, dur=dur), 0, .9)
    m.add(fo(['pat3', 'pat1'][k - 1], 2, lp=4200, dur=dur), .002, .5)
    m.add(C.noise(rng, dur, 700, 3200, .002, .04), 0, .3)
    f = 520 + 60 * k
    m.add(mixed(C.note(f, dur, .04, voice='sine'), .4 * C.note(f * 1.7, dur, .02, voice='sine')), .002, .3)
    return m.x


def land_can(k, dur, rng):
    """A hollow plastic tock (bone on plastic)."""
    m = C.Mix(dur)
    m.add(fo(['bone1', 'bone2', 'bone2'][k - 1], [-12, -14, -16][k - 1], lp=2200, dur=dur), 0, .8)
    f = 380 + 40 * k
    m.add(mixed(C.note(f, dur, .03 + .01 * k, voice='sine'), .35 * C.note(f * 2.3, dur, .015, voice='sine')), .002, .5)
    m.add(C.thump(160, 110, dur * .5, .02), 0, .4)
    return m.x


def land_chain(k, dur, rng):
    """A little wind-up ratchet rattle: three or four soft clicks running down."""
    m = C.Mix(dur)
    names = [['rat1', 'rat2', 'rat3', 'rat4'], ['rat3', 'rat5', 'rat2', 'rat6'], ['rat4', 'rat1', 'rat6', 'rat3']][k - 1]
    at = 0.0
    for i, nm in enumerate(names):
        m.add(fo(nm, -12 - i, lp=1300, dur=.11), at, .9 * .78 ** i, rng.uniform(-.3, .3))
        m.add(C.thump(210 - 15 * i, 130, .07, .02), at, .5 * .8 ** i)
        at += dur * (.19 + .03 * i)
    return m.x


def land_coin(k, dur, rng):
    """(Data Chip) a small plastic tick and a two-note chip blip - far lower than the coin it replaces (7 kHz)."""
    m = C.Mix(dur)
    m.add(fo(['relay1', 'relay2'][k - 1], -14, lp=3500), 0, .5)
    a, b = [('A5', 'D6'), ('F#5', 'B5')][k - 1]
    m.add(C.note(a, .05, .03, .25, cut=3200), .004, .5); m.add(C.note(b, dur - .05, .07, .25, cut=3200), .05, .55, .15)
    return m.x


def land_baggie(k, dur, rng):
    """A paper crinkle: a short low peel."""
    m = C.Mix(dur)
    m.add(fo(['peel1', 'rub', 'peel1'][k - 1], [-7, -5, -10][k - 1], lp=2600, dur=dur), 0, .9)
    m.add(C.thump(150, 95, dur * .5, .02), 0, .3)
    return m.x


def whoosh(rng, dur, f0, f1, grit=.35, width=1.3):
    """A tape / static whoosh: sliding band of noise, a share of it sample-and-hold static, panned across."""
    n = C.N(dur)
    a = C.sweep_noise(rng, dur, f0, f1, width)
    s = C.static(rng, dur, min(f0, f1) * .8, max(f0, f1) * 1.3, rate=5200, crackle=.3) * np.sin(np.pi * np.arange(n) / n) ** 1.5
    b = C.sweep_noise(rng, dur, f0, f1, width)
    L = a + grit * s / (np.abs(s).max() + 1e-9) * np.abs(a).max()
    R = b + grit * s / (np.abs(s).max() + 1e-9) * np.abs(b).max()
    u = np.arange(n) / n
    return np.stack([L * (1 - .35 * u), R * (.65 + .35 * u)], 1)


def cascade(k, dur, rng):
    """A tumble's refill starting to fall: a soft tape whoosh sliding down with a handful of falling data blips."""
    m = C.Mix(dur)
    m.add(whoosh(rng, dur, 2100, 420, .3), 0, .8)
    notes = [pn(i, 5) for i in ([7, 6, 5, 4, 3, 2, 1, 0] if k == 1 else [8, 6, 5, 3, 2, 1, 0])]
    for i, nm in enumerate(notes):
        m.add(C.note(nm, .09, .04, .25, cut=2600), .13 + i * (dur - .2) / len(notes), .13 * (1 - .05 * i), rng.uniform(-.5, .5))
    return m.x


def snow_whoosh(k, dur, rng):
    """The other tumble sound: a short static whoosh coming down."""
    return whoosh(rng, dur, [2600, 2300, 2900][k - 1], [520, 460, 600][k - 1], .45)


def swish_in(k, dur, rng):
    """Under every menu opening: a soft tape swish up."""
    return whoosh(rng, dur, 420, [1900, 2200][k - 1], .25, 1.1)


def swish_out(k, dur, rng):
    """Under every menu closing: the swish back down."""
    return whoosh(rng, dur, [2000, 2200][k - 1], 400, .25, 1.1)


# ------------------------------------------------------------------ a win on the board
def line(k, dur, rng):
    """THE CLUSTER NOTE (the page plays it up and down D major pentatonic, one step a cascade): a soft chip chord on
    D - a triangle D3, a square D4, a thin pulse A4 - with a blip of D5 on its attack."""
    m = C.Mix(dur)
    m.add(C.tri(hz('D3'), dur) * C.env(C.N(dur), .004, .30, rel=.05), 0, .7)
    m.add(C.note('D4', dur, .24, .5, cut=2200), 0, .55, -.15)
    m.add(C.note('A4', dur, .20, .25, cut=2600, detune=4), .012, .5, .2)
    m.add(C.note('D5', .09, .03, .125, cut=3000), 0, .22)
    return m.x


def ice_mult(k, dur, rng):
    """A cell multiplier landing / a real win's ring: a chip ding on D5 (the page pitches it by the multiplier)."""
    duty = [.5, .25, .375, .25][k - 1]
    m = C.Mix(dur)
    m.add(C.note('D5', dur, [.13, .15, .15, .12][k - 1], duty, cut=[2600, 2200, 2000, 2200][k - 1], vib=.12 if k == 4 else 0), 0, .9)
    m.add(C.note('D6', dur * .6, .045, .25, cut=2800), .003, .14, [.25, -.25, .2, -.2][k - 1])
    m.add(C.tri(hz('D4'), dur * .5) * C.env(C.N(dur * .5), .003, .06), 0, .3)
    m.add(C.click(rng, 1500, .006, .002), 0, .2)
    return m.x


def glint(k, dur, rng):
    """One ting a lit symbol: D6 / 0.92 (1276.8 Hz - the page plays it at GLINT_SCALE x .92, so the run climbs
    D6 E6 F#6 G6 A6 B6), a soft triangle with a thin pulse on its attack."""
    f = hz('D6') / .92
    m = C.Mix(dur)
    m.add(C.tri(f, dur, steps=0, cut=5200) * C.env(C.N(dur), .003, [.16, .18, .15, .2][k - 1], rel=.05), 0, .9, [-.1, .1, -.2, .2][k - 1])
    m.add(C.note(f, .12, .03, [.25, .125, .25, .5][k - 1], cut=4200), 0, .16)
    m.add(C.note(f / 2, dur * .5, .08, voice='sine'), 0, .12)
    return m.x


def mult_double(k, dur, rng):
    """A cell multiplier doubling (many at once, mixed low): a tiny chip blip up to D6 / E6 / F#6."""
    top = ['D6', 'E6', 'F#6'][k - 1]
    n = C.N(dur); t = np.arange(n) / SR
    f = hz(top) * (1 - .29 * np.exp(-t / .012))
    return st(C.tri(f, dur, steps=0, cut=4500) * C.env(n, .003, .04, rel=.03) + .15 * C.pulse(f, dur, .25, 3600)[:n] * C.env(n, .002, .02), .2)


def pop(k, dur, rng):
    """A symbol popping off the board: a sticker's peel and a round chip bloop up to D6."""
    n = C.N(.14); t = np.arange(n) / SR
    m = C.Mix(dur)
    m.add(C.sine(300 * (1 + 2.9 * (t / .14) ** .7), .14) * C.env(n, .003, .06, rel=.04), 0, .8)
    m.add(C.note('D6', dur - .1, .12, .25, cut=3200), .09, .35, .1)
    m.add(C.note('A5', dur - .1, .1, voice='tri'), .09, .25, -.1)
    m.add(fo('peel1', -4, lp=3000, dur=.18), 0, .3)
    return m.x


def sym_break(k, dur, rng):
    """A winning sticker peeled off and flicked away: the peel, a low knock, paper scraps fluttering off."""
    m = C.Mix(dur)
    m.add(fo(['peel2', 'peel2', 'peel2'][k - 1], [-9, -6, -12][k - 1], lp=3400, dur=min(.32, dur), at=[0, .1, 0][k - 1]), 0, .9)
    m.add(fo('peel1', -5, lp=3000, dur=.18), .0, .5 if k == 2 else 0)
    m.add(C.thump(190, 110, .12, .04, att=.004), 0, .6)
    m.add(C.noise(rng, .08, 500, 2200, .002, .022), .002, .5)
    for i in range(int(rng.integers(6, 10))):
        at = .05 + (dur - .12) * rng.random() ** 1.6
        m.add(C.noise(rng, .03, 900, 3200, .001, .008), at, .28 * (1 - at / dur) ** 1.5, rng.uniform(-.8, .8))
    return m.x


def ice_break(k, dur, rng):
    """A winning symbol glitching out and SHATTERING into pixels: a paper tear for the snap, a low knock, and a
    spray of bit-crushed chip grains tumbling down the pentatonic to both sides."""
    m = C.Mix(dur)
    m.add(fo(['tear1', 'tear2', 'tear1', 'tear2', 'tear1', 'tear2'][k - 1], [-8, -10, -11, -7, -6, -12][k - 1], lp=3400, dur=min(.28, dur)), 0, .75)
    m.add(C.thump(rng.uniform(170, 205), 100, .12, .04), 0, .7)
    m.add(C.crush(C.noise(rng, .05, 700, 2600, .0008, .014), 5, 9000), 0, .5)
    notes = [pn(i, 5) for i in range(-2, 7)]
    for i in range(int(rng.integers(9, 14))):
        at = .015 + (dur - .06) * rng.random() ** 1.2
        g = rng.uniform(.02, .05)
        nm = notes[int(np.clip(len(notes) - 1 - at / dur * len(notes) + rng.integers(-1, 2), 0, len(notes) - 1))]
        s = C.crush(C.pulse(hz(nm), g, [.5, .25][i % 2], 3000) * C.env(C.N(g), .001, g * .5, rel=g / 3), 4)
        m.add(s, at, .42 * (1 - at / dur) ** .9 * rng.uniform(.6, 1), rng.uniform(-.9, .9))
    m.add(whoosh(rng, dur, 2200, 600, .6, 1.2), 0, .22)
    return m.x


def burn_clear(k, dur, rng):
    """Symbols wiped off the board: a fizz of static sliding down over a paper tear."""
    m = C.Mix(dur)
    m.add(whoosh(rng, dur, [2600, 3000, 3200][k - 1], 480, .7, 1.4), 0, .8)
    m.add(fo(['tear1', 'tear2', 'tear1'][k - 1], [-9, -12, -6][k - 1], lp=3000, dur=min(.3, dur)), .01, .5)
    m.add(C.thump(140, 80, .1, .035), 0, .3)
    return m.x


def glow_pulse(k, dur, rng):
    """A winning symbol lighting up: a soft swell - a CRT warming - on D (take 1) or A (take 2)."""
    notes = [['D4', 'A4', 'D5'], ['A3', 'F#4', 'A4']][k - 1]
    n = C.N(dur)
    x = sum(C.tri(hz(nm) * 2 ** (d / 1200), dur, steps=16, cut=3200) for nm, d in zip(notes, (-4, 3, 5))) / 3
    x = x * C.swell(n, .42, .58, 1.5)
    hum = C.sine(hz('A2'), dur) * C.swell(n, .5, .5, 2)
    return st(x + .15 * hum, .3)


def shine(k, dur, rng):
    """A shine sweeping across a symbol: a quiet swish up and two soft chip glints at its end."""
    m = C.Mix(dur)
    m.add(whoosh(rng, dur * .75, 700, 2600, .15, 1.0), 0, .45)
    a, b = [('F#5', 'A5'), ('A5', 'D6')][k - 1]
    m.add(C.note(a, .16, .06, voice='tri', cut=4200), dur * .62, .7, -.3); m.add(C.note(b, .16, .07, voice='tri', cut=4200), dur * .79, .75, .3)
    return m.x


def sparkle(k, dur, rng):
    """A run of twinkles: four or five soft chip notes scattered over the pentatonic (an octave under High Peaks's)."""
    m = C.Mix(dur)
    seqs = [['F#5', 'A5', 'D6', 'B5', 'F#6'], ['E5', 'D6', 'A5', 'F#5'], ['D5', 'B5', 'F#5', 'E6']][k - 1]
    for i, nm in enumerate(seqs):
        at = .005 + i * (dur - .2) / (len(seqs) - 1) * rng.uniform(.93, 1.0)
        m.add(C.note(nm, .26, .09, voice='tri', cut=4200), at, .7, rng.uniform(-.7, .7))
        m.add(C.note(nm, .06, .02, .125, cut=3600), at, .12, rng.uniform(-.7, .7))
    return m.x


# ------------------------------------------------------------------ the win figure
def win_text(k, dur, rng):
    """The win amount popping up: three quick key clacks and a chip ding D5 -> D6 over a soft low thump."""
    m = C.Mix(dur)
    m.add(fo('typing', -5, lp=3600, dur=.30), 0, .45)
    m.add(C.note('D5', .09, .04, .25, cut=3200), .0, .5); m.add(C.note('D6', dur - .08, .16, .25, cut=3400), .07, .6, .1)
    m.add(C.note('A5', dur - .08, .12, voice='tri'), .07, .3, -.2)
    m.add(C.thump(hz('A2') * 1.4, hz('A2'), .2, .07), 0, .5)
    return m.x


def count_tick(k, dur, rng):
    """The win figure counting: one tick of a chip counter (D5 / E5 / F#5; the page plays it at .86 - 1.08)."""
    n = C.N(dur)
    f = hz(['D5', 'E5', 'F#5'][k - 1])
    x = (C.pulse(f, dur, .5, 2600)[:n] + .6 * C.tri(f / 2, dur)[:n]) * C.env(n, .002, .013, rel=.014) + .2 * np.pad(C.click(rng, 1300 + 120 * k, .012, .003), (0, max(0, n - C.N(.012))))[:n]
    return st(x, 0)


def count_end(k, dur, rng):
    """The figure lands: a firm Enter key and a rolled chip chord of D major."""
    m = C.Mix(dur)
    m.add(fo('key2', 0, lp=3000), .10, .8)
    m.add(C.chord(['D4', 'F#4', 'A4', 'D5'], dur - .13, 1.0, .5, cut=2400, spread=.035), .12, 1.1)
    m.add(C.tri(hz('D3'), dur - .15) * C.env(C.N((dur - .15)), .004, .4, rel=.1), .12, .5)
    m.add(C.note('D6', .5, .12, voice='tri'), .26, .12, .3)
    return m.x


def count_whoosh(k, dur, rng):
    """The figure climbing again after the slam: a tape rewinding upward, a chip counter ticking up the scale."""
    m = C.Mix(dur)
    m.add(whoosh(rng, dur, 300, 2300, .2, 1.2), 0, .7)
    rw = fo('rewind', -7, lp=2600, dur=min(1.3, dur * 1.2))
    m.add(rw[:C.N(dur)] * np.linspace(.2, 1, min(len(rw), C.N(dur)))[:, None] ** 1.5, 0, .25)
    steps = 13 if k == 1 else 11
    for i in range(steps):
        at = .40 + (dur - .52) * (i / steps) ** .85
        m.add(C.note(pn(i - 3, 5), .06, .02, .25, cut=2800), at, .16 + .012 * i, rng.uniform(-.4, .4))
    return m.x


def mult_slam(k, dur, rng):
    """The x<N> slamming onto the figure: a heavy key and a low thump on D."""
    m = C.Mix(dur)
    m.add(fo(['key2', 'key1', 'key2'][k - 1], [-3, -5, -6][k - 1], lp=2600, dur=dur), 0, 1.0)
    m.add(C.thump(hz('D3'), hz('D2'), dur, .12), 0, .7)
    m.add(C.crush(C.noise(rng, .05, 200, 900, .001, .015), 5), 0, .3)
    return m.x


def float_away(k, dur, rng):
    """The figure floating away: a faint theremin gliding up and a breath of tape hiss."""
    n = C.N(dur)
    a, b = [('D5', 'A5'), ('E5', 'B5')][k - 1]
    th = C.theremin(np.geomspace(hz(a), hz(b), 64), dur, 5.2, .25, .3, 1.5)
    m = C.Mix(dur)
    m.add(th, 0, .5, 0); m.add(C.tri(np.geomspace(hz(a) / 2, hz(b) / 2, 64), dur, steps=0, cut=1500) * C.swell(n, .25, .75, 1.6), 0, .3)
    m.add(whoosh(rng, dur, 500, 2000, .1, 1.0), 0, .3)
    return m.x


def money_tick(k, dur, rng):
    """The counter running (looped; its rate follows the count): 54 chip ticks, 50 ms apart, walking the pentatonic.
    Each tick ends inside its own slot, so the loop has no seam."""
    n = C.N(dur)
    L, R = np.zeros(n), np.zeros(n)
    walk = [0, 2, 3, 2, 0, 3, 1, 3, 0, 2, 4, 2, 0, 3, 2, 3, 1, 2]
    slot = n / 54
    for i in range(54):
        f = hz(pn(walk[i % len(walk)], 5))
        s = (C.pulse(f, .042, .25 if i % 3 else .5, 2600)[:C.N(.042)] + .5 * C.tri(f / 2, .042)[:C.N(.042)])
        s = s * C.env(len(s), .002, .02, rel=.014) * (1.0 if i % 6 == 0 else .8)
        s[:len(C.click(rng, 1300, .008, .002))] += .15 * C.click(rng, 1300, .008, .002)
        a = int(i * slot) + 24
        p = .25 * (-1) ** i
        L[a:a + len(s)] += s * (1 - p); R[a:a + len(s)] += s * (1 + p)
    return np.stack([L, R], 1)


def medium_win(k, dur, rng):
    """The win ring on the total screen (each mark rings it a step higher): a chip bell chord, D4 A4 D5 rolled, a
    high D6 over it, a slow tape wobble on the tail."""
    m = C.Mix(dur)
    x = C.chord(['D4', 'A4', 'D5'], dur - .05, .85, .5, cut=2400, spread=.03)
    m.add(C.wobble(x, .8, .0025), 0, 1.0)
    m.add(C.wobble(C.note('D6', dur - .3, .5, voice='tri', cut=4200), .8, .0025, 1.0), .2, .35, .25)
    m.add(C.note('A5', dur - .3, .5, .125, cut=3000), .2, .12, -.25)
    m.add(C.tri(hz('D3'), 1.2) * C.env(C.N(1.2), .004, .35, rel=.1), 0, .35)
    return m.x


def trophy(k, dur, rng):
    """The total's arrival: a chip fanfare - D major run up over a triangle bass, landing on a held chord."""
    m = C.Mix(dur)
    m.add(C.arp(['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5'], .055, .22, .1, .25, cut=3200), .05, .7)
    m.add(C.chord(['D5', 'F#5', 'A5'], dur - .44, 1.4, .5, cut=2600, spread=.02), .42, 1.1)
    m.add(C.note('D6', dur - .6, .5, voice='tri', cut=4200, vib=.1), .46, .3, .2)
    m.add(C.tri(hz('D2'), .5) * C.env(C.N(.5), .004, .2, rel=.05), .05, .7); m.add(C.tri(hz('D3'), dur - .5) * C.env(C.N((dur - .5)), .004, .6, rel=.1), .42, .7)
    m.add(C.noise(rng, .25, 300, 2400, .004, .07), .42, .2)
    return m.x


def coins_rain(k, dur, rng):
    """The total's coins: a shower of 8-bit coin pickups - two quick notes each, a fourth or fifth apart, in the
    pentatonic - thinning out over four seconds. Kept in the 5th and 6th octaves and low-passed: the clip it replaces
    sat at 6 kHz."""
    m = C.Mix(dur)
    pairs = [('A5', 'D6'), ('F#5', 'B5'), ('E5', 'A5'), ('D5', 'A5'), ('B5', 'E6'), ('D5', 'F#5')]
    at = .03
    while at < dur - .18:
        a, b = pairs[int(rng.integers(len(pairs)))]
        g = (1 - at / dur) ** .8 * rng.uniform(.6, 1)
        p = rng.uniform(-.8, .8)
        duty = [.25, .5, .125][int(rng.integers(3))]
        m.add(C.note(a, .045, .025, duty, cut=3000), at, .5 * g, p)
        m.add(C.note(b, .16, .055, duty, cut=3000), at + .04, .6 * g, p)
        at += rng.uniform(.035, .075) * (1 + 2.2 * (at / dur) ** 1.5)
    m.add(C.noise(rng, .5, 300, 1800, .01, .15), 0, .2)
    return m.x


def fs_tick(k, dur, rng):
    """The free spins counter turning over: a relay's click and a short low blip."""
    m = C.Mix(dur)
    m.add(fo(['relay1', 'relay3'][k - 1], -12, lp=3600), 0, .7)
    m.add(C.note(['D4', 'A4'][k - 1], dur, .03, .5, cut=2200), .002, .7)
    m.add(C.thump(200, 130, .05, .015), 0, .4)
    return m.x


def buy_confirm(k, dur, rng):
    """A bonus bought: Enter, a burst of modem chatter, and an 'accepted' run up to a D chord."""
    m = C.Mix(dur)
    m.add(fo('key2', 2, lp=3000), 0, .7)
    m.add(modem(rng, .30, 4, 12), .04, .22)
    m.add(C.arp(['D4', 'A4', 'D5', 'F#5', 'A5', 'D6'], .05, .2, .09, .25, cut=3200), .16, .6)
    m.add(C.chord(['D4', 'A4', 'D5'], dur - .5, .4, .5, cut=2400), .45, .9)
    m.add(C.tri(hz('D3'), dur - .5) * C.env(C.N((dur - .5)), .004, .35, rel=.1), .45, .5)
    return m.x


def bonus_end(k, dur, rng):
    """The bonus is over: the run comes back down and the CRT switches off - a tone collapsing to a dot and a thump."""
    m = C.Mix(dur)
    m.add(C.arp(['D5', 'A4', 'F#4', 'D4', 'A3'], .095, .3, .14, .25, cut=2600), .08, .7)
    n = C.N(.5)
    off = C.pulse(np.geomspace(700, 55, 64), .5, .5, 1800)[:n] * C.env(n, .004, .16, rel=.1)
    m.add(off, .68, .5)
    m.add(C.thump(110, 55, .35, .12), .70, .9)
    m.add(C.chord(['D3', 'A3'], dur - .7, .9, .5, cut=1800), .70, .8)
    m.add(st(C.static(rng, .25, 400, 3000, 4000, .5) * C.env(C.N(.25), .002, .06)), .68, .12)
    return m.x


# ------------------------------------------------------------------ features
def modem(rng, dur, lo=3, n_tones=14, cut=3000):
    """Dial-up chatter: quick two-tone data warbles hopping about the pentatonic (synthesised - the generated
    'modem' take came back as one plain held tone)."""
    out = np.zeros(C.N(dur))
    step = dur / n_tones
    for i in range(n_tones):
        a, b = pn(int(rng.integers(lo, lo + 5)), 5), pn(int(rng.integers(lo, lo + 5)), 5)
        m = C.N(step); t = np.arange(m) / SR
        f = np.where(np.sin(2 * np.pi * rng.uniform(28, 46) * t) > 0, hz(a), hz(b))
        C.place(out, C.pulse(f, step, .5, cut)[:m] * C.env(m, .002, step, rel=step / 4), i * step, rng.uniform(.6, 1))
    return C.crush(out, 5, 11000)


def zippo_flick(k, dur, rng):
    """The Glitch Bomb landing and its fuse catching: the match strike and a soft fizz, a low knock as it lands."""
    m = C.Mix(dur)
    m.add(fo(['strike1', 'strike2', 'strike1'][k - 1], [-3, -4, -6][k - 1], lp=4500, hp=200, dur=min(.42, dur)), 0, .9)
    m.add(fo(['fizz1', 'fizz2', 'fizz2'][k - 1], -5, lp=4200, dur=dur - .14, fout=.12), .14, .6)
    m.add(C.thump(130, 72, .14, .045), 0, .3)
    return m.x


def zippo_burn(k, dur, rng):
    """The Glitch Bomb going off over its 3x3: a soft round boom, a sub knock on D, and the picture breaking up -
    a tail of bit-crushed static and a tone falling away."""
    m = C.Mix(dur)
    m.add(fo(['blast2', 'blast1', 'blast2'][k - 1], [2, 3, 0][k - 1], lp=2800, dur=dur, fout=.25), 0, .9)
    m.add(C.thump(hz('D3'), hz('D2') * .8, .5, .16), 0, .45)
    n = C.N(.55)
    n = C.N(dur - .05)
    m.add(st(C.crush(C.static(rng, dur - .05, 300, 2400, 3200, .6), 4) * C.env(n, .004, .3, rel=.2)), .03, .3)
    m.add(C.crush(C.pulse(np.geomspace(hz(['A4', 'F#4', 'B4'][k - 1]), 70, 64), .45, .5, 1800)[:C.N(.45)] * C.env(C.N(.45), .004, .14, rel=.1), 5), .02, .4)
    return m.x


def wipe(rng, dur, f0=2600, f1=380, n_blips=7):
    """A data wipe: static sliding down with a run of falling chip blips."""
    m = C.Mix(dur)
    m.add(whoosh(rng, dur, f0, f1, .6, 1.2), 0, .8)
    for i in range(n_blips):
        m.add(C.crush(C.note(pn(8 - i, 4), .05, .02, .5, cut=2600), 5), dur * (.08 + .8 * i / n_blips), .22, rng.uniform(-.5, .5))
    return m.x


def scratch(k, dur, rng):
    """The DEL key: one heavy mechanical key press, then the data wipe sweeping down."""
    m = C.Mix(dur)
    m.add(fo(['key1', 'key2', 'key1'][k - 1], [3, 5, 1][k - 1], lp=4500, hp=160, dur=.3), 0, .8)
    m.add(C.click(rng, 1700, .012, .003), 0, .5)
    m.add(wipe(rng, dur - .08, [2400, 2700, 2200][k - 1], 420, 6), .08, 1.1)
    return m.x


def scratch_reveal(k, dur, rng):
    """...and what it deleted: a two-note chip 'gone' (A4 -> D5 and its mirror) over the tail of the wipe."""
    m = C.Mix(dur)
    a, b = [('A4', 'D5'), ('B4', 'D5'), ('A4', 'E5')][k - 1]
    m.add(C.note(a, .12, .06, .25, cut=2800), 0, .7); m.add(C.note(b, dur - .12, .16, .25, cut=2800), .11, .8, .1)
    m.add(C.note(b, dur - .12, .16, voice='tri'), .11, .3, -.15)
    m.add(whoosh(rng, dur * .7, 1800, 420, .5, 1.1), 0, .28)
    return m.x


def gold_scratch(k, dur, rng):
    """The gold ALL key: a heavier press, a longer wipe taking the whole board, a soft chord of D falling through it."""
    m = C.Mix(dur)
    m.add(fo(['key2', 'key1', 'key2'][k - 1], [0, -1, -2][k - 1], lp=4000, hp=120, dur=.34), 0, .8)
    m.add(C.click(rng, 1400, .014, .004), 0, .5)
    m.add(C.thump(120, 62, .2, .07), 0, .3)
    m.add(wipe(rng, dur - .1, [3000, 2700, 3200][k - 1], 360, 10), .1, 1.2)
    m.add(C.arp([['D6', 'A5', 'F#5', 'D5'], ['A5', 'F#5', 'D5', 'A4'], ['D6', 'B5', 'A5', 'D5']][k - 1], .12, .4, .18, voice='tri', cut=4000), .18, .55)
    return m.x


def pump_roll(k, dur, rng):
    """The Upload Tower waking: a signal rising - modem chatter climbing the scale over a tone gliding up an octave."""
    m = C.Mix(dur)
    n = C.N(dur)
    for j in range(4):
        m.add(modem(rng, dur / 4, 1 + 2 * j, 6, cut=2800), j * dur / 4, .3 + .06 * j, rng.uniform(-.4, .4))
    g = C.tri(np.geomspace(hz(['D4', 'A3', 'D4'][k - 1]), hz(['D5', 'A4', 'A5'][k - 1]), 64), dur, cut=2600) * (np.linspace(.3, 1, n) ** 1.5) * C.env(n, .01, 9, rel=.06)
    m.add(g, 0, .45)
    m.add(whoosh(rng, dur, 300, 1700, .3, 1.1), 0, .25)
    return m.x


def lock_on(notes, dur, rng, bass=None, sparkle_n=0, chord_n=0):
    """The tower's roll landing: the grade's notes run up, a firm double beep on the top one - target locked."""
    m = C.Mix(dur)
    step = .07
    m.add(C.arp(notes, step, .22, .09, .25, cut=3000), .01, .7)
    at = .01 + step * len(notes)
    top = notes[-1]
    m.add(C.note(top, .07, .05, .5, cut=2800), at, .7); m.add(C.note(top, dur - at - .09, .22, .5, cut=2800), at + .09, .8)
    if chord_n:
        m.add(C.chord(notes[-chord_n:], dur - at - .09, .3, .25, cut=2600), at + .09, .7)
    if bass:
        m.add(C.tri(hz(bass), dur - at) * C.env(C.N((dur - at)), .004, .35, rel=.1), at, .7)
    for i in range(sparkle_n):
        m.add(C.note(pn(int(rng.integers(5, 9)), 5), .16, .06, voice='tri', cut=4000), at + .15 + i * .09, .22, rng.uniform(-.7, .7))
    m.add(C.click(rng, 900, .012, .003), at, .4)
    return m.x


def pump_regular(k, dur, rng):
    return lock_on([['A4', 'D5'], ['F#4', 'A4', 'D5'], ['D4', 'A4', 'D5']][k - 1], dur, rng)


def pump_plus(k, dur, rng):
    return lock_on([['D5', 'F#5', 'A5'], ['A4', 'D5', 'F#5', 'A5'], ['D5', 'E5', 'F#5', 'A5']][k - 1], dur, rng)


def pump_premium(k, dur, rng):
    return lock_on([['D5', 'F#5', 'A5', 'D6'], ['A4', 'D5', 'F#5', 'A5', 'D6'], ['D5', 'A5', 'B5', 'D6']][k - 1], dur, rng, bass='D3', chord_n=2)


def pump_fulltank(k, dur, rng):
    return lock_on([['D5', 'E5', 'F#5', 'A5', 'B5', 'D6'], ['A4', 'D5', 'F#5', 'A5', 'D6', 'F#6'], ['D5', 'F#5', 'A5', 'B5', 'D6', 'F#6']][k - 1],
                   dur, rng, bass='D3', sparkle_n=4, chord_n=3)


def bong_rip(k, dur, rng):
    """The Upload Tower's data beam roaring down the column: a low band of noise swelling under a buzzing pulse drone
    on D, data chatter streaming through it, all of it sagging a little as it falls."""
    n = C.N(dur); t = np.arange(n) / SR
    sw = (.35 + .65 * np.clip(t / .5, 0, 1)) * np.clip((dur - t) / .12, 0, 1)
    m = C.Mix(dur)
    roar = C.bp(rng.standard_normal(n), 110, 900) * (1 + .4 * np.sin(2 * np.pi * rng.uniform(19, 26) * t)) * sw
    m.add(roar / np.abs(roar).max(), 0, .8)
    f = hz('D2') * (1 + .06 * np.exp(-t / .5))
    drone = (C.pulse(f, dur, .25, 700)[:n] + C.pulse(f * 2.005, dur, .5, 900)[:n] * .6) * (1 + .5 * np.sin(2 * np.pi * 31 * t)) * sw
    m.add(drone / np.abs(drone).max(), 0, .5)
    for j in range(3):
        m.add(modem(rng, dur / 3, 4 - j, 9, cut=2000) * np.clip(np.linspace(.4, 1, C.N(dur / 3)), 0, 1), j * dur / 3, .2, rng.uniform(-.6, .6))
    low = C.bp(rng.standard_normal(n), 55, 150) * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .15, 0, 1)
    m.add(low / np.abs(low).max(), 0, .3)
    return m.x


def bong_out(k, dur, rng):
    """The beam let go: a puff of static falling away and the tower powering down."""
    n = C.N(dur)
    m = C.Mix(dur)
    m.add(whoosh(rng, dur, [2800, 2500][k - 1], 420, .5, 1.3) * np.exp(-np.arange(n) / SR / .4)[:, None], 0, .8)
    g = C.tri(np.geomspace(hz(['D5', 'A4'][k - 1]), hz('D3'), 64), dur * .7, cut=2000)
    m.add(g * C.env(len(g), .01, .22, rel=.1), .02, .3)
    return m.x


def drop_land(k, dur, rng):
    """A Data Chip landing: a small plastic tick and a chip plink (F#5 / A5 / B5 - an octave under the drips it replaces)."""
    nm = ['F#5', 'A5', 'B5'][k - 1]
    m = C.Mix(dur)
    m.add(C.note(nm, dur, .07, .25, cut=3200), .003, .7); m.add(C.note(nm, dur, .09, voice='tri'), .003, .45, .15)
    m.add(fo(['relay2', 'relay1', 'relay3'][k - 1], -10, lp=3600), 0, .5)
    m.add(C.thump(210, 140, .05, .015), 0, .35)
    return m.x


def drop_collect(k, dur, rng):
    """Data Chips collected: a quick run up the scale, pulled in on a rising breath of static."""
    seq = [[0, 2, 3, 5, 7, 8, 10], [0, 1, 3, 5, 6, 8, 10], [-2, 0, 2, 3, 5, 7, 10]][k - 1]
    m = C.Mix(dur)
    for i, s in enumerate(seq):
        m.add(C.note(pn(s, 4), .1, .04, .25, cut=3000), .02 + i * (dur - .22) / len(seq), .55 + .04 * i, (-1) ** i * .3)
    m.add(C.note(pn(seq[-1], 4), .22, .12, voice='tri'), dur - .22, .5)
    m.add(whoosh(rng, dur * .9, 350, 1900, .3, 1.1), 0, .3)
    return m.x


def gauge_refill(k, dur, rng):
    """The signal meter back to three bars: three bleeps stepping up, one for each bar."""
    seq = [['D5', 'F#5', 'A5'], ['A4', 'D5', 'F#5'], ['D5', 'A5', 'D6']][k - 1]
    m = C.Mix(dur)
    for i, nm in enumerate(seq):
        last = i == len(seq) - 1
        m.add(C.note(nm, dur - .3 if last else .13, .16 if last else .06, .5, cut=2800), .02 + i * .14, .7, (i - 1) * .25)
        m.add(C.click(rng, 1100, .01, .003), .02 + i * .14, .25)
    m.add(C.tri(hz('D4'), .3) * C.env(C.N(.3), .004, .12), .30, .35)
    return m.x


def gauge_tick(k, dur, rng):
    """The signal meter losing a bar: a relay's click and one bleep falling a third."""
    a, b = [('A4', 'F#4'), ('F#4', 'D4'), ('D4', 'B3')][k - 1]
    n = C.N(dur - .01); t = np.arange(n) / SR
    f = hz(b) + (hz(a) - hz(b)) * np.exp(-t / .03)
    m = C.Mix(dur)
    m.add(C.pulse(f, dur - .01, .5, 2400)[:n] * C.env(n, .003, .07, rel=.04), .008, .8)
    m.add(fo(['relay1', 'relay2', 'relay3'][k - 1], -12, lp=3600), 0, .6)
    m.add(C.thump(180, 110, .06, .02), 0, .4)
    return m.x


def token_land(k, dur, rng):
    """The CRT of Screams (FS scatter) landing: the set thumps on, static crackles, and its tone slides up to D."""
    m = C.Mix(dur)
    m.add(fo('crt_thump', [0, -2, 2][k - 1], lp=1400, dur=.4), 0, .9)
    m.add(fo('crt_crackle', [-4, -6, -2][k - 1], lp=3200, dur=.35), .05, .22)
    n = C.N((dur - .06)); t = np.arange(n) / SR
    f = hz('D5') * (1 - .45 * np.exp(-t / .05))
    m.add(C.pulse(f, dur - .06, .25, 3000)[:n] * C.env(n, .004, .2, rel=.08), .06, .5)
    m.add(C.note('D6', dur - .2, .14, voice='tri', cut=4000), .15, .22, [.2, -.2, 0][k - 1])
    m.add(C.sine(hz('A2'), dur) * C.env(C.N(dur), .01, .25, rel=.1), 0, .5)
    return m.x


def midnight_land(k, dur, rng):
    """The Zero-Day Skull Disk (XFS scatter) landing: darker - a deep floppy clunk, a theremin sliding onto a chord
    of B minor, a low B under it."""
    m = C.Mix(dur)
    m.add(fo(['clunk2', 'clunk1', 'clunk2'][k - 1], [-7, -9, -10][k - 1], lp=1200, dur=.45), 0, .9)
    m.add(C.thump(hz('B2'), hz('B1'), .5, .16), 0, .9)
    a, b = [('A3', 'B3'), ('D4', 'B3'), ('E4', 'F#4')][k - 1]
    th = C.theremin(np.r_[np.geomspace(hz(a), hz(b), 20), np.full(44, hz(b))], dur - .05, 5.4, .3, .45, 1.4)
    m.add(th, .05, .5)
    m.add(C.chord(['B2', 'F#3', 'D4'], dur - .08, .35, .5, cut=1300, att=.05), .08, .9)
    return m.x


def bonus_trigger(k, dur, rng):
    """A bonus triggered: a spooky theremin swooping up onto D, a chip fanfare in D under it, a crackle of static."""
    m = C.Mix(dur)
    glide = [np.r_[np.geomspace(hz('A4'), hz('D5'), 30), np.full(34, hz('D5'))],
             np.r_[np.geomspace(hz('F#4'), hz('A4'), 16), np.geomspace(hz('A4'), hz('D5'), 16), np.full(32, hz('D5'))],
             np.r_[np.geomspace(hz('D4'), hz('D5'), 34), np.full(30, hz('D5'))]][k - 1]
    m.add(C.theremin(glide, dur, 5.6, .32, .5, 1.3), 0, .55)
    arp = [['D4', 'F#4', 'A4', 'D5'], ['A3', 'D4', 'F#4', 'A4', 'D5'], ['D4', 'A4', 'D5', 'F#5']][k - 1]
    m.add(C.arp(arp, .085, .3, .12, .25, cut=3000), .03, .6)
    m.add(C.chord(['D4', 'A4', 'D5'], dur - .5, .4, .5, cut=2400, spread=.02), .42, .9)
    m.add(C.note('D6', dur - .55, .3, voice='tri', cut=4000), .46, .22, .2)
    m.add(C.tri(hz('D3'), dur) * C.env(C.N(dur), .006, .5, rel=.1), 0, .7)
    m.add(st(C.static(rng, .3, 400, 2800, 4000, .6) * C.env(C.N(.3), .002, .08)), 0, .12)
    return m.x


def thunder(k, dur, rng):
    """MELTDOWN's storm (stays thunder): High Peaks's crack and rolling rumble, with the screens crackling in the flash."""
    from scipy.signal import butter, sosfilt
    n = C.N(dur); t = np.arange(n) / SR
    m = C.Mix(dur)
    m.add(C.noise(rng, .12, 250, 1800, .004, .03), 0, .3, rng.uniform(-.4, .4))
    m.add(C.noise(rng, .2, 120, 700, .006, .06), .03, .35)
    rum = sosfilt(butter(3, [32, 150], 'bandpass', fs=SR, output='sos'), rng.standard_normal(n))
    roll = 1 + .6 * np.sin(2 * np.pi * rng.uniform(2.2, 3.4) * t + rng.uniform(0, 6)) + .4 * np.sin(2 * np.pi * rng.uniform(5, 8) * t)
    m.add(rum * roll * np.clip(t / .05, 0, 1) * np.exp(-t / (dur * .42)), .02, 1.0)
    m.add(C.thump(rng.uniform(70, 90), 40, .5, .2, att=.01), .03, .45)
    m.add(fo('static', [-6, -8, -4][k - 1], lp=2400, dur=.4, at=[0, .25, .5][k - 1], fout=.2), 0, .05)
    return m.x


# ------------------------------------------------------------------ jackpots: the pop-up alarm ladder
def jp_drop(k, dur, rng):
    """The "?" warning dropping onto the board: a pop-up's blip falling down the scale, then its alert - two notes."""
    m = C.Mix(dur)
    m.add(C.noise(rng, .2, 300, 2200, .008, .06), 0, .3)
    for i, nm in enumerate(['B5', 'A5', 'F#5', 'D5']):
        m.add(C.note(nm, .1, .04, .25, cut=3200), .02 + i * .055, .55, (i - 1.5) * .2)
    m.add(C.note('A5', .14, .08, .5, cut=2800), .28, .7); m.add(C.note('D6', dur - .45, .28, .5, cut=2800), .43, .8)
    m.add(C.note('D5', dur - .45, .3, voice='tri'), .43, .5)
    return m.x


def jp_tick(note):
    def f(k, dur, rng):
        """One highlight on the MINI / MINOR / MAJOR / GRAND bar while the wheel spins: an alarm blip on the level's
        own note (D5, F#5, A5, D6), so the spin reads as a rising, repeating little tune."""
        m = C.Mix(dur)
        m.add(C.note(note, dur, .085, .25, cut=3200), 0, .9)
        m.add(C.note(hz(note) / 2, dur * .7, .06, voice='tri'), 0, .4)
        m.add(C.click(rng, 1400, .008, .002), 0, .2)
        return m.x
    return f


def jp_land(k, dur, rng):
    """The wheel stopping on its level: a firm low chip chord on D, a run of blips up over it."""
    m = C.Mix(dur)
    m.add(C.tri(hz('D3'), dur) * C.env(C.N(dur), .004, .5, rel=.1), 0, .9)
    m.add(C.chord(['D4', 'A4'], dur, .45, .5, cut=2200), 0, .9)
    for i, nm in enumerate(['D5', 'F#5', 'A5', 'D6']):
        m.add(C.note(nm, .3, .09, .25, cut=3200), .04 + i * .04, .35, (i - 1.5) * .25)
    m.add(C.thump(140, 75, .15, .05), 0, .5)
    return m.x


JP_WIN = {   # level: (arpeggio, chord, repeats, alarm warbles)
    'mini': (['D5', 'F#5', 'A5'], ['D4', 'A4'], 1, 0),
    'minor': (['D5', 'F#5', 'A5', 'D6'], ['D4', 'F#4', 'A4'], 1, 0),
    'major': (['A4', 'D5', 'F#5', 'A5', 'D6'], ['D3', 'A3', 'F#4', 'A4'], 2, 4),
    'grand': (['D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'F#6', 'A6'], ['D3', 'A3', 'D4', 'F#4', 'A4'], 3, 8),
}


def jp_win(level):
    def f(k, dur, rng):
        """The prize fanfare - longer, fuller and higher the bigger the pop-up: the level's run (once, twice, three
        times), a held chord, a bass note; MAJOR and GRAND open with the alarm's two-note warble."""
        arp, chd, reps, alarm = JP_WIN[level]
        m = C.Mix(dur)
        t0 = 0.0
        for i in range(alarm):
            m.add(C.note(['A5', 'D6'][i % 2], .085, .05, .5, cut=2800), i * .08, .45, (-1) ** i * .3)
            t0 = (i + 1) * .08
        for r in range(reps):
            m.add(C.arp(arp, .07, .3, .12, .25, cut=3200), t0 + r * .55, .7)
        body = dur - t0 - .05
        m.add(C.chord(chd, body, body * .32, .5, cut=2300, att=.05, spread=.015), t0 + .05, 1.0)
        m.add(C.tri(hz(chd[0]), body) * C.env(C.N(body), .005, body * .35, rel=.15), t0 + .05, .7)
        end = t0 + reps * .55 - .05
        m.add(C.chord(arp[-3:], max(.3, dur - end), max(.2, (dur - end) * .35), .25, cut=3000, spread=.02), end, .6)
        if level in ('major', 'grand'):
            for i in range(6 if level == 'major' else 12):
                m.add(C.note(pn(int(rng.integers(5, 10)), 5), .18, .06, voice='tri', cut=4000), end + .1 + i * .11, .2, rng.uniform(-.8, .8))
        return m.x
    return f


# ------------------------------------------------------------------ the HUD's loop
def hover_loop(k, dur, rng):
    """Looped under the pointer on the Bonus button: a CRT's hum on A2 - mains harmonics breathing slowly, a faint
    flicker, a whisper of static. Whole cycles only."""
    n = C.N(dur); t = np.arange(n) / SR
    f = 110.0
    hum = np.sin(2 * np.pi * f * t) + .32 * np.sin(2 * np.pi * 2 * f * t + .6) + .12 * np.sin(2 * np.pi * 3 * f * t + 1.4) + .25 * np.sin(2 * np.pi * f / 2 * t)
    breathe = 1 + .12 * np.sin(2 * np.pi * .5 * t) + .05 * np.sin(2 * np.pi * 7 * t)
    hiss = circ_noise(rng, n, 500, 2200)
    L = hum * breathe + .02 * hiss / np.abs(hiss).max() * 4
    R = hum * (1 + .12 * np.sin(2 * np.pi * .5 * t + .8) + .05 * np.sin(2 * np.pi * 7 * t + 1)) + .02 * np.roll(hiss, n // 3) / np.abs(hiss).max() * 4
    return np.stack([L, R], 1)


# ------------------------------------------------------------------ the nine symbols' signatures
def win_h1(k, dur, rng):
    """THE SCREAMER: a short comic gasp-swell - the gasp itself, soft, and a theremin shooting up a fifth behind it."""
    m = C.Mix(dur)
    m.add(fo(['gasp2', 'gasp1', 'gasp2'][k - 1], [0, -4, -2][k - 1], lp=3200, hp=180), .02, .75)
    a, b = [('A4', 'E5'), ('F#4', 'D5'), ('B4', 'F#5')][k - 1]
    g = np.r_[np.geomspace(hz(a), hz(b), 26), np.full(38, hz(b))]
    m.add(C.theremin(g, dur, 6.2, .4, .35, 1.2), 0, .55)
    return m.x


def win_h2(k, dur, rng):
    """BRAIN IN A JAR: bubbles in the jar, then a small soft zap across the wires."""
    m = C.Mix(dur)
    m.add(fo(['bub1', 'bub2', 'bub3'][k - 1], [2, 4, 1][k - 1], lp=3400, hp=140, dur=dur * .8, fout=.15), 0, .9)
    n = C.N(.2); t = np.arange(n) / SR
    f = hz(['D5', 'A4', 'F#5'][k - 1])
    zap = C.pulse(f * (1 + .5 * np.sign(np.sin(2 * np.pi * 60 * t)) * np.exp(-t / .05)), .2, .5, 3000)[:n] * C.env(n, .002, .05, rel=.05)
    m.add(C.crush(zap, 4), dur * .58, .4, [.3, -.3, .2][k - 1])
    m.add(fo('zap', -8, lp=3000, dur=.22), dur * .58, .25)
    return m.x


def win_h3(k, dur, rng):
    """THE REAPER: the scythe - one dark, low swish - over a held low B."""
    m = C.Mix(dur)
    m.add(fo(['scy1', 'scy2', 'scy1'][k - 1], [3, 0, 1][k - 1], lp=3400, hp=150, dur=dur, fout=.2), 0, .9)
    m.add(whoosh(rng, dur * .75, 1700, 380, .1, 1.3), .02, .7)
    n = C.N(dur)
    m.add(C.tri(hz(['B3', 'D4', 'B3'][k - 1]), dur, steps=16, cut=1600) * C.swell(n, .3, .7, 1.4), 0, .22)
    return m.x


def win_h4(k, dur, rng):
    """CHATTER TEETH: the wind-up toy's plastic clatter, softened, and two turns of its key."""
    m = C.Mix(dur)
    x = fo(['teeth2', 'teeth1', 'teeth3'][k - 1], [-9, -12, -10][k - 1], lp=2600, dur=dur)
    m.add(x[:C.N(dur)] * np.exp(-np.arange(min(len(x), C.N(dur))) / SR / (dur * .6))[:, None], 0, .9)
    m.add(fo(['rat1', 'rat3', 'rat5'][k - 1], -10, lp=2200, dur=.12), 0, .4, )
    m.add(C.thump(160, 110, .08, .03), 0, .3)
    return m.x


def win_l1(k, dur, rng):
    """FLOPPY DISK: the drive seeking - its low buzzing grunts and a click."""
    m = C.Mix(dur)
    m.add(fo(['seek2', 'seek2', 'seek3'][k - 1], [-2, -5, -3][k - 1], lp=3600, hp=150, dur=dur, at=[.0, .12, .0][k - 1], fout=.1), 0, .9)
    n = C.N(.34); t = np.arange(n) / SR
    buzz = C.pulse(hz(['D3', 'A2', 'D3'][k - 1]), .34, .25, 900)[:n] * (np.sin(2 * np.pi * 31 * t) > -.2) * C.env(n, .01, .2, rel=.08)
    m.add(buzz, .04, .2); m.add(buzz[:n // 2], dur * .55, .16)
    m.add(fo('seekc', -5, lp=2400), dur * .5, .4)
    return m.x


def win_l2(k, dur, rng):
    """PIXEL GHOST: a soft 'whoo' - a hollow whistle rising and falling a tone with a slow wobble, a breath of air."""
    n = C.N(dur); t = np.arange(n) / SR
    a, b = [('A4', 'D5'), ('B4', 'E5'), ('F#4', 'B4')][k - 1]
    u = t / dur
    f = hz(a) * (hz(b) / hz(a)) ** np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 1.5
    f = f * 2 ** (.25 / 12 * np.sin(2 * np.pi * 5.5 * t) * np.clip(u * 2, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    who = (np.sin(ph) + .12 * np.sin(2 * ph)) * C.swell(n, .4, .6, 1.3)
    air = C.bp(rng.standard_normal(n), 500, 1600) * C.swell(n, .4, .6, 1.3)
    g = fo('ghost', 0, lp=2400)
    g = A.pitch_shift_resample(g, 12 * np.log2(hz(b) / 800.0))
    m = C.Mix(dur)
    m.add(who, 0, .8, [-.15, .15, 0][k - 1]); m.add(air / np.abs(air).max(), 0, .1)
    m.add(A.fades(g[:C.N(dur * .6)], SR, .08, .15), dur * .2, .18)
    return m.x


def win_l3(k, dur, rng):
    """PIXEL SKULL: two hollow clacks - bone on bone, pitched down into a small wooden box."""
    m = C.Mix(dur)
    for j, at in enumerate([0, [.17, .14, .2][k - 1], [.30, .31, .36][k - 1]]):
        m.add(fo(['bone1', 'bone2'][(j + k) % 2], [-10, -13, -15][k - 1] - 2 * j, lp=2400), at, (.8, .6, .35)[j], (-1) ** j * .25)
        f = [420, 360, 330][k - 1] * (1 - .12 * j)
        m.add(mixed(C.note(f, .26, .06, voice='sine'), .4 * C.note(f * 1.62, .2, .035, voice='sine'), .2 * C.note(f * 2.7, .1, .012, voice='sine')), at + .001, (.7, .55, .32)[j], (-1) ** j * .25)
        m.add(C.thump(170, 120, .06, .02), at, .3)
    return m.x


def win_l4(k, dur, rng):
    """CCTV CAMERA: the servo turning its head - a short low whirr - and one soft beep."""
    n = C.N(.34); t = np.arange(n) / SR
    f = hz(['D3', 'E3', 'D3'][k - 1]) * (1 + .5 * np.sin(np.pi * t / .34) ** 2)
    whirr = C.pulse(f, .34, .25, 1500)[:n] * (1 + .25 * np.sin(2 * np.pi * 47 * t)) * np.sin(np.pi * t / .34) ** .6
    m = C.Mix(dur)
    m.add(whirr, 0, .55, [-.3, .3, 0][k - 1])
    m.add(fo('servo', [-7, -5, -9][k - 1], lp=2600, dur=.36, at=[.05, .4, .75][k - 1], fout=.08), 0, .5)
    m.add(C.note(['A5', 'A5', 'F#5'][k - 1], dur - .36, .09, .5, cut=2600), .36, .5)
    m.add(C.note(['A4', 'A4', 'F#4'][k - 1], dur - .36, .09, voice='tri'), .36, .3)
    return m.x


def win_l5(k, dur, rng):
    """HOURGLASS CURSOR: sand hissing through - softened to a shh - and the tick as it turns over."""
    m = C.Mix(dur)
    x = fo(['sand1', 'sand2', 'sand3'][k - 1], [-10, -12, -9][k - 1], lp=2600, dur=dur * 1.3, fout=.12)
    n = min(len(x), C.N(dur * .8))
    m.add(x[:n] * (np.sin(np.pi * np.arange(n) / n) ** .8)[:, None], 0, .8)
    at = dur * .72
    m.add(C.click(rng, [900, 1000, 820][k - 1], .02, .005), at, .7)
    m.add(C.note(['D5', 'A4', 'D5'][k - 1], dur - at, .05, .25, cut=2400), at + .002, .4)
    m.add(C.thump(210, 150, .05, .015), at, .4)
    return m.x


# ------------------------------------------------------------------ the sets
# stem: (takes or None for a single file, recipe, options). Options: loop (built to the old frame count, gain only),
# fout (fade-out s), src ('gen+synth' / 'synth' - what the report says it is made of)
SETS = {
    'reels': (None, reels, dict(loop=True, src='synth')),
    'reel_stop': (3, reel_stop, dict(src='gen+synth')),
    'land_snow': (4, land_snow, dict(src='gen+synth')), 'land_wood': (3, land_wood, dict(src='gen+synth')),
    'land_glass': (3, land_glass, dict(src='gen+synth')), 'land_cloth': (3, land_cloth, dict(src='gen+synth')),
    'land_soft': (3, land_soft, dict(src='gen+synth')), 'land_metal': (3, land_metal, dict(src='gen+synth')),
    'land_card': (2, land_card, dict(src='gen')), 'land_can': (3, land_can, dict(src='gen+synth')),
    'land_chain': (3, land_chain, dict(src='gen+synth')), 'land_coin': (2, land_coin, dict(src='gen+synth')),
    'land_baggie': (3, land_baggie, dict(src='gen+synth', fout=.05)),
    'cascade': (2, cascade, dict(src='synth')), 'snow_whoosh': (3, snow_whoosh, dict(src='synth')),
    'swish_in': (2, swish_in, dict(src='synth')), 'swish_out': (2, swish_out, dict(src='synth')),
    'line': (None, line, dict(src='synth', fout=.08)), 'ice_mult': (4, ice_mult, dict(src='synth')),
    'glint': (4, glint, dict(src='synth', fout=.06)), 'mult_double': (3, mult_double, dict(src='synth')),
    'pop': (None, pop, dict(src='gen+synth')), 'break': (3, sym_break, dict(src='gen+synth', ceil=-8.0)),
    'ice_break': (6, ice_break, dict(src='gen+synth')), 'burn_clear': (3, burn_clear, dict(src='gen+synth')),
    'glow_pulse': (2, glow_pulse, dict(src='synth', fout=.08)), 'shine': (2, shine, dict(src='synth')),
    'sparkle': (3, sparkle, dict(src='synth')),
    'win_text': (None, win_text, dict(src='gen+synth', fout=.06)), 'count_tick': (3, count_tick, dict(src='synth', fout=.012)),
    'count_end': (1, count_end, dict(src='gen+synth', fout=.1)), 'count_whoosh': (2, count_whoosh, dict(src='gen+synth')),
    'mult_slam': (3, mult_slam, dict(src='gen+synth')), 'float_away': (2, float_away, dict(src='synth', fout=.1)),
    'money_tick': (None, money_tick, dict(loop=True, src='synth')),
    'medium_win': (None, medium_win, dict(src='synth', fout=.15)), 'trophy': (None, trophy, dict(src='synth', fout=.15)),
    'coins_rain': (None, coins_rain, dict(src='synth', fout=.15)),
    'fs_tick': (2, fs_tick, dict(src='gen+synth')), 'buy_confirm': (1, buy_confirm, dict(src='gen+synth', fout=.1)),
    'bonus_end': (None, bonus_end, dict(src='synth', fout=.1)),
    'zippo_flick': (3, zippo_flick, dict(src='gen+synth', fout=.06)), 'zippo_burn': (3, zippo_burn, dict(src='gen+synth', fout=.12)),
    'scratch': (3, scratch, dict(src='gen+synth')), 'scratch_reveal': (3, scratch_reveal, dict(src='synth', fout=.06)),
    'gold_scratch': (3, gold_scratch, dict(src='gen+synth', fout=.08)),
    'pump_roll': (3, pump_roll, dict(src='synth')), 'pump_regular': (3, pump_regular, dict(src='synth', fout=.06)),
    'pump_plus': (3, pump_plus, dict(src='synth', fout=.06)), 'pump_premium': (3, pump_premium, dict(src='synth', fout=.08)),
    'pump_fulltank': (3, pump_fulltank, dict(src='synth', fout=.1)),
    'bong_rip': (3, bong_rip, dict(src='synth', fout=.06)), 'bong_out': (2, bong_out, dict(src='synth', fout=.08)),
    'drop_land': (3, drop_land, dict(src='gen+synth')), 'drop_collect': (3, drop_collect, dict(src='synth')),
    'gauge_refill': (3, gauge_refill, dict(src='synth', fout=.06)), 'gauge_tick': (3, gauge_tick, dict(src='gen+synth')),
    'token_land': (3, token_land, dict(src='gen+synth', fout=.08)), 'midnight_land': (3, midnight_land, dict(src='gen+synth', fout=.1)),
    'bonus_trigger': (3, bonus_trigger, dict(src='synth', fout=.12)),
    'thunder': (3, thunder, dict(src='gen+synth', fout=.2)),
    'jp_drop': (1, jp_drop, dict(src='synth', fout=.08)), 'jp_land': (1, jp_land, dict(src='synth', fout=.1)),
    'jp_tick_mini': (1, jp_tick('D5'), dict(src='synth')), 'jp_tick_minor': (1, jp_tick('F#5'), dict(src='synth')),
    'jp_tick_major': (1, jp_tick('A5'), dict(src='synth')), 'jp_tick_grand': (1, jp_tick('D6'), dict(src='synth')),
    'jp_win_mini': (1, jp_win('mini'), dict(src='synth', fout=.15)), 'jp_win_minor': (1, jp_win('minor'), dict(src='synth', fout=.15)),
    'jp_win_major': (1, jp_win('major'), dict(src='synth', fout=.2)), 'jp_win_grand': (1, jp_win('grand'), dict(src='synth', fout=.25)),
    'hover_loop': (None, hover_loop, dict(loop=True, src='synth')),
    'win_h1': (3, win_h1, dict(src='gen+synth', fout=.08)), 'win_h2': (3, win_h2, dict(src='gen+synth', fout=.06)),
    'win_h3': (3, win_h3, dict(src='gen+synth', fout=.1)), 'win_h4': (3, win_h4, dict(src='gen', fout=.08)),
    'win_l1': (3, win_l1, dict(src='gen+synth', fout=.06)), 'win_l2': (3, win_l2, dict(src='gen+synth', fout=.08)),
    'win_l3': (3, win_l3, dict(src='gen+synth')), 'win_l4': (3, win_l4, dict(src='gen+synth', fout=.06)),
    'win_l5': (3, win_l5, dict(src='gen+synth', fout=.05)),
}
KEPT = ['ui_click', 'ui_hover', 'toggle', 'bet', 'slider_tick', 'menu_open', 'menu_close', 'auto_start', 'auto_stop', 'skip', 'spin',
        'intro_hit', 'intro_out', 'intro_shimmer', 'intro_whoosh', 'land_brick']


def files_of(stem):
    n = SETS[stem][0]
    return [f'sfx_{stem}'] if n is None else [f'sfx_{stem}_{i}' for i in range(1, n + 1)]


def master_loop(x, o):
    """A loop: exactly the old frame count, loudness by gain alone, nothing else touched."""
    assert len(x) == o['frames'], (len(x), o['frames'])
    y = x * 10 ** ((o['lufs'] - A.lufs(x)) / 20)
    pk = np.abs(y).max()
    return y * min(1.0, 10 ** (-6.5 / 20) / pk)


def master(x, o, fout=.03, ceil=-6.5):
    """One-shots: the old file's length at most, its loudness, a ceiling of -6.5 dBFS, exact-zero ends.
    (ceil: `break` is mastered to -8 - at -6.5 AAC's overshoot had deliver.py turn that copy down 1.4 dB.)"""
    n = int(round(o['seconds'] * SR))
    x = x[:n]
    y = A.master(x, SR, o['lufs'], ceil_db=ceil, fout=fout, fin=.002 if o['seconds'] < .1 else .003, soften=False)
    # the last tenths of a dB by plain gain, where the ceiling leaves room for it
    g = 10 ** ((o['lufs'] - A.lufs(y)) / 20)
    return y * min(g, 10 ** (ceil / 20) / (np.abs(y).max() + 1e-12))


def main():
    os.makedirs(BUILD, exist_ok=True)
    want = sys.argv[1:]
    rp = os.path.join(BUILD, 'report.json')
    rep = json.load(open(rp)) if os.path.exists(rp) else {}
    for stem, (n, fn, opt) in SETS.items():
        if want and stem not in want:
            continue
        rows = []
        for i, name in enumerate(files_of(stem)):
            o = OLD[name]
            rng = np.random.default_rng(zlib.crc32(name.encode()))
            x = fn(i + 1, o['frames'] / SR if opt.get('loop') else o['seconds'], rng)
            x = A.to_stereo(x) if x.ndim == 1 else x
            y = master_loop(x, o) if opt.get('loop') else master(x, o, opt.get('fout', .03), opt.get('ceil', -6.5))
            A.write_wav(os.path.join(BUILD, name + '.wav'), y)
            m = A.measure(y)
            m['hi_share'] = round(A.band_ratio(y, SR, 5000, 24000), 4)
            rows.append(dict(file=name + '.wav', **m, old_seconds=o['seconds'], old_lufs=o['lufs'], old_peak_db=o['peak_db'], old_centroid_hz=o['centroid_hz']))
        rep[stem] = dict(files=rows, src=opt['src'], loop=bool(opt.get('loop')), purpose=(fn.__doc__ or '').strip().split('\n')[0])
        print(f"{stem:15s} " + ' | '.join(f"{r['seconds']:.2f}s({r['old_seconds']:.2f}) {r['lufs']:.1f}LU({r['old_lufs']:.1f}) pk{r['peak_db']:.1f} c{r['centroid_hz']}({r['old_centroid_hz']})" for r in rows), flush=True)
    json.dump(rep, open(rp, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()

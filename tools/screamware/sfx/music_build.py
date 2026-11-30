"""Cut SCREAMWARE's five music cues out of the Lyria takes and encode them - to the very frame counts
frontend/index.html's MUSIC table already holds (cues.py: frames, head_frames, head_len), so the page needs no edit.

  python music_build.py                 every cue
  python music_build.py base menu       only these
  python music_build.py --wav intro     also art/music-src/preview/<cue>.wav (the head, then the loop twice)

It stands on tools/music/build.py (beat grid, seam scoring, encoders, the decode checks) and adds what this set needed:

  * KEY and TEMPO. Lyria kept the tempo it was asked for (but for the bonus: 135 for 128) and not the key (C# minor,
    G# minor, C minor, F minor, A-flat major came back for B minor / D major). Each take is moved onto a key that
    holds the effects' D major pentatonic, and onto the cue's exact tempo, in one pass of Rubber Band (the `rubberband`
    filter of the venv's ffmpeg) for the drum-led cues, or resampled and brought back to tempo with `atempo` for the
    ones that are mostly held notes. PLAN says by how much and how, with the notes that decided it.
  * EXACT LENGTH. The loop found on the beat grid is a few samples off the table's count: it is resampled to it
    (FFT resampling - the loop is periodic, so it stays seamless; the change is under 0.1%).
  * CLIPS. A 30 s clip cannot hold a 16-bar or 8-bar loop and the bars around it to judge the seam by, so those cues
    loop a shorter unit a whole number of times (menu: 8 bars x 2; intro and total: 2 bars x 4).
  * HEADS. The intro's and the total's openings are assembled so that they end, to the frame, where the table says
    the loop starts (the free-running part - a theremin rise, held chords - takes the small stretch, the part with a
    beat keeps its tempo), and levelled against the loop (Lyria's fanfare came 9 dB over its groove).

Masters: the loop reads -14 LUFS like the cues it replaces (the page's `level` does the rest), peaks under 0.9.
"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'music'))
import build as B                 # noqa: E402
from cues import CUES             # noqa: E402
import imageio_ffmpeg             # noqa: E402

FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
SRC = os.path.join(ROOT, 'art', 'music-src')
OUT = os.path.join(ROOT, 'frontend', 'assets')
PREVIEW = os.path.join(ROOT, 'art', 'music-src', 'preview')
# what index.html's MUSIC table holds for the AAC copies (the same for every cue: 4800 frames of pre-roll + 1024 of encoder delay)
AAC_START = 5824
AAC_FRAMES = {'base': 3517440, 'menu': 2010112, 'intro': 1266688, 'bonus': 2886656, 'total': 1243136}

# semis: the pitch move (semitones; the menu's take also sat 15 cents sharp). What each take came back as, by its bass
# line and held chords (2026-11-30):
PLAN = {
    'base':  dict(semis=-2.0, how='rb'),    # C# minor (bass C# - B - G# - F#) -> B minor, as asked
    'bonus': dict(semis=-2.0, how='rb'),    # a D#/E pedal in four-or-five sharps (E / B major, G# minor) -> D / A major scale; 135 BPM -> 128
    'menu':  dict(semis=-1.15, how='rb'),   # C minor, +15 cents (sub on C, motif on G) -> B minor: B, D and F# are all in the pentatonic
    'intro': dict(semis=+1.0, how='ws'),    # F minor (A-flat maj7 stabs, bass on F) -> F# minor (the A major scale)
    'total': dict(semis=+1.0, how='ws'),    # A-flat major (chords of E-flat, A-flat, B-flat, C) -> A major
}


# ------------------------------------------------------------------ pitch and tempo
def _ff(x, af):
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.f32'), os.path.join(d, 'b.f32')
        x.astype('<f4').tofile(a)
        subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', a,
                        '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '2', b], check=True)
        return np.fromfile(b, '<f4').reshape(-1, 2).astype(np.float64)


def rb(x, semis=0.0, tempo=1.0):
    """Pitch by `semis` semitones and play `tempo` times as fast, independently: Rubber Band (a phase vocoder; ffmpeg's
    `rubberband` filter at its defaults - asking for crisper transients made held tones warble). Keeps the drum
    hits on the grid best (measured: the 16th-note fold of the onsets stays as sharp as the take's)."""
    if abs(semis) < 1e-3 and abs(tempo - 1) < 1e-6:
        return x.copy()
    return _ff(x, f'rubberband=tempo={tempo:.8f}:pitch={2 ** (semis / 12):.8f}:pitchq=quality:channels=together')


def ws(x, semis=0.0, tempo=1.0):
    """The same move in the time domain: resampled to the new pitch (exact), then brought to tempo by ffmpeg's `atempo`
    (overlap-add). Keeps held chip chords and theremin lines clean (their spectral lines stay as narrow as the
    take's), at the price of a hit landing up to ~15 ms off: for the cues that are mostly held notes."""
    from fractions import Fraction
    k = Fraction(2 ** (-semis / 12)).limit_denominator(600)
    y = signal.resample_poly(x, k.numerator, k.denominator, axis=0) if abs(semis) > 1e-3 else x
    t = (k.numerator / k.denominator if abs(semis) > 1e-3 else 1.0) * tempo
    return _ff(y, f'atempo={t:.8f}') if abs(t - 1) > 1e-6 else y.copy()


def to_len(x, n):
    """Stretch x to exactly n frames without changing its pitch (atempo, then trimmed / padded by a few frames)."""
    y = ws(x, 0.0, len(x) / n)
    if len(y) >= n:
        return y[:n]
    return np.vstack([y, np.repeat(y[-1:], n - len(y), 0) * 0])


def fade(x, n_in=0, n_out=0):
    x = x.copy()
    if n_in:
        x[:n_in] *= (.5 - .5 * np.cos(np.pi * np.arange(n_in) / n_in))[:, None]
    if n_out:
        x[-n_out:] *= (.5 + .5 * np.cos(np.pi * np.arange(n_out) / n_out))[:, None]
    return x


def join(a, b, n=480):
    """a then b, crossfaded over n frames (equal power) - b starts n frames before a ends."""
    k = np.arange(n) / n
    mid = a[-n:] * np.cos(.5 * np.pi * k)[:, None] + b[:n] * np.sin(.5 * np.pi * k)[:, None]
    return np.vstack([a[:-n], mid, b[n:]])


def limit(x, ceil=.89, look=.003, periodic=False):
    """Look-ahead peak limiter: the gain dips ahead of a peak and comes back over a few ms; never over `ceil`.
    periodic: x is a loop - it is limited as if it went round, so the seam stays seamless."""
    from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
    W = int(look * SR) * 2 + 1
    mode = 'wrap' if periodic else 'nearest'
    pk = maximum_filter1d(np.abs(x).max(1), W, mode=mode)
    g = np.minimum(1.0, ceil / (pk + 1e-12))
    R = int(.06 * SR)                                   # release: the gain recovers over ~60 ms
    g = minimum_filter1d(g, W, mode=mode)
    g = np.minimum(g, uniform_filter1d(minimum_filter1d(g, R, mode=mode), R, mode=mode))
    g = uniform_filter1d(minimum_filter1d(g, W, mode=mode), W, mode=mode)
    return x * g[:, None]


def rms_db(x):
    return 10 * np.log10((x ** 2).mean() + 1e-12)


# ------------------------------------------------------------------ loops
def seam(x, beats, bpm, i, nb, w=4, span_s=.06):
    """How well x loops over beats [i, i + nb): tools/music/build.py's measures - the spectrum (dB) and the harmony
    either side of the junction, and, once lined up on the drum hits, how alike the two beats after each end are."""
    Bd, C = B.band_db(x, beats), B.chroma_per_beat(x, beats)
    w = max(1, min(w, len(beats) - 1 - (i + nb)))
    db = float(np.abs(Bd[i:i + w].mean(0) - Bd[i + nb:i + nb + w].mean(0))[2:22].mean())
    chord = float((C[i:i + w] * C[i + nb:i + nb + w]).sum(1).mean())
    S = int(round(beats[i])); L0 = int(round(beats[i + nb])) - S
    tr = B.transients(x.mean(1))
    # (a Lyria take drifts a few tens of ms against a straight grid over a minute - measured on the bonus - so the end
    # is looked for up to span_s either side of where the grid puts it; tools/music/build.py looks 20 ms)
    span = int(span_s * SR)
    A = min(int(4 * 60 / bpm * SR), len(x) - S - L0 - span - 1)
    lag = B.best_lag(tr[S:S + A] - tr[S:S + A].mean(), tr[S + L0 - span:S + L0 + span + A] - tr[S:S + A].mean(), span)
    L = L0 + lag
    hp = signal.sosfilt(signal.butter(2, 150, 'hp', fs=SR, output='sos'), x.mean(1))
    rho = float(np.corrcoef(hp[S:S + A], hp[S + L:S + L + A])[0, 1])
    return dict(i=i, S=S, L=L, lag=lag, db=db, chord=chord, rho=rho, score=-db + 4 * (chord - 1) + 2 * rho)


def take_loop(x, s, bpm):
    """The loop itself, its first 1/16 note crossfaded in from what the take plays after the loop's end."""
    S, L = s['S'], s['L']
    F16 = int(min(60 / bpm / 4, .08) * SR)
    loop = x[S:S + L].copy()
    f = .5 - .5 * np.cos(np.pi * np.arange(F16) / F16)
    loop[:F16] = x[S + L:S + L + F16] * (1 - f)[:, None] + x[S:S + F16] * f[:, None]
    return loop


def exact(loop, n):
    """A periodic loop resampled to exactly n frames (FFT: it stays periodic)."""
    return loop if len(loop) == n else signal.resample(loop, n, axis=0)


# ------------------------------------------------------------------ the cues
def prepare(cue):
    spec = CUES[cue]
    wavp = os.path.join(SRC, cue + '.wav')
    x = B.load(wavp if os.path.exists(wavp) else os.path.join(SRC, cue + '.mp3'))
    beats0, bpm0, _ = B.beat_grid(x, spec['ask_bpm'])
    y = (rb if PLAN[cue]['how'] == 'rb' else ws)(x, PLAN[cue]['semis'], spec['bpm'] / bpm0)
    beats, bpm, d = B.beat_grid(y, spec['bpm'])
    print(f"  {cue}: take {len(x) / SR:.1f}s at {bpm0:.3f} BPM -> {PLAN[cue]['semis']:+.2f} semitones, tempo x{spec['bpm'] / bpm0:.5f} "
          f"-> {len(y) / SR:.1f}s at {bpm:.3f} BPM (the table says {spec['bpm']})")
    return y, beats, bpm, d


def cue_long(cue):
    """base, bonus: a 32-bar loop. The start is chosen as tools/music/build.py chooses it (the spectrum and the harmony
    either side of the junction, no junction in a breakdown), among its five best the one whose hits line up best;
    the end is then lined up on the drum hits."""
    spec = CUES[cue]
    y, beats, bpm, d = prepare(cue)
    Bd, C = B.band_db(y, beats), B.chroma_per_beat(y, beats)
    nb, w = spec['bars'] * 4, 8
    rms = np.array([20 * np.log10(np.sqrt((y[int(beats[i]):int(beats[i + 1])] ** 2).mean()) + 1e-9) for i in range(len(beats) - 1)] + [-99])
    med = np.median(rms)
    db = lambda i, j, n: np.abs(Bd[i:i + n].mean(0) - Bd[j:j + n].mean(0))[2:22].mean()
    chord = lambda i, j, n: (C[i:i + n] * C[j:j + n]).sum(1).mean()
    lo = int(np.searchsorted(beats, spec['loop_from'] * SR))
    scored = []
    for i in range(max(lo, 4), len(beats) - nb - w - 1):
        if i % 4 != d or min(rms[list(range(i, i + w)) + list(range(i + nb, i + nb + w))]) < med - 6:
            continue
        scored.append((-db(i, i + nb, w) - .5 * db(i - 4, i + nb - 4, 4) + 4 * (chord(i, i + nb, w) - 1) + 2 * (chord(i - 4, i + nb - 4, 4) - 1), i))
    scored.sort(reverse=True)
    best = None
    for sc, i in scored[:5]:
        s = seam(y, beats, bpm, i, nb, w)
        s['pick'] = sc + 1.5 * s['rho']
        print(f"    from beat {i} ({s['S'] / SR:.2f}s): junction score {sc:.2f}, end moved {s['lag']:+d} frames, hits either side {s['rho']:.2f} alike")
        if best is None or s['pick'] > best['pick']:
            best = s
    loop = take_loop(y, best, bpm)
    return np.zeros((0, 2)), exact(loop, spec['frames']), dict(found=len(loop), rho=best['rho'], start_s=best['S'] / SR, bpm=bpm)


def cue_menu(cue='menu'):
    """A 30 s clip: the best 8 bars on a downbeat, played twice."""
    y, beats, bpm, d = prepare(cue)
    nb = CUES[cue]['unit_bars'] * 4
    cands = [seam(y, beats, bpm, i, nb, 4) for i in range(len(beats)) if i % 4 == d % 4 and i + nb + 2 < len(beats)]
    for s in cands:
        print(f"    from beat {s['i']} ({s['S'] / SR:.2f}s): {s['db']:.2f} dB apart, chord {s['chord']:.2f}, seam correlation {s['rho']:.2f}")
    s = max(cands, key=lambda s: s['score'])
    unit = take_loop(y, s, bpm)
    reps = CUES[cue]['bars'] // CUES[cue]['unit_bars']
    return np.zeros((0, 2)), exact(np.vstack([unit] * reps), CUES[cue]['frames']), dict(found=len(unit) * reps, rho=s['rho'], start_s=s['S'] / SR, bpm=bpm)


def groove_unit(y, beats, bpm, d, first_s, bars=2):
    """The best `bars`-bar loop on a downbeat at or after first_s (the groove at a clip's end)."""
    nb = bars * 4
    cands = [seam(y, beats, bpm, i, nb, 3) for i in range(len(beats)) if i % 4 == d % 4 and beats[i] / SR >= first_s - .05 and i + nb + 1 < len(beats)]
    for s in cands:
        print(f"    {bars} bars from beat {s['i']} ({s['S'] / SR:.2f}s): {s['db']:.2f} dB apart, chord {s['chord']:.2f}, seam correlation {s['rho']:.2f}")
    return max(cands, key=lambda s: s['score'])


def cue_intro(cue='intro'):
    """The clip: a theremin rise (to beat 9), stabbed chords, then - only for its last 9 s - the groove.
    Head: the rise, then three beats of the stabs at their own tempo, ending on the bar line the groove drops in on.
    Loop: two bars of the groove, four times."""
    spec = CUES[cue]
    y, beats, bpm, d = prepare(cue)
    s = groove_unit(y, beats, bpm, d, 23.5)
    unit = take_loop(y, s, bpm)
    loop = exact(np.vstack([unit] * 4), spec['frames'])
    b = lambda k: int(round(beats[k]))
    k0 = next(k for k in range(len(beats)) if k % 4 == d % 4 and beats[k] / SR > 6.5)      # the bar line after the stabs begin
    stabs = y[b(k0 - 3):b(k0)]                                 # three beats, untouched
    rise = to_len(y[:b(k0 - 3) + 480], spec['head_frames'] - len(stabs) + 480)   # the free rise takes the stretch
    head = join(rise, stabs, 480)
    assert len(head) == spec['head_frames'], (len(head), spec['head_frames'])
    tail = fade(y[b(k0):b(k0) + spec['head_len'] - spec['head_frames']], 0, spec['head_len'] - spec['head_frames'])
    pre = np.vstack([head, tail])
    pre[:96] *= np.linspace(0, 1, 96)[:, None]
    # the rise is quiet against the groove (Lyria's build): bring the head up to sit a little under the loop
    g = 10 ** ((rms_db(unit) - 3.0 - rms_db(pre[int(2.0 * SR):spec['head_frames']])) / 20)
    pre *= min(g, 4.0)
    return pre, loop, dict(found=len(unit) * 4, rho=s['rho'], start_s=s['S'] / SR, bpm=bpm, head_gain_db=20 * np.log10(min(g, 4.0)))


def cue_total(cue='total'):
    """The clip: a loud fanfare with drums (to beat 11), held chip chords, then - for its last 7 s - the groove.
    Head: the fanfare as played, then the chords (no beat of their own: they take the stretch) up to the bar line.
    Loop: two bars of the groove, four times."""
    spec = CUES[cue]
    y, beats, bpm, d = prepare(cue)
    s = groove_unit(y, beats, bpm, d, 21.5)
    unit = take_loop(y, s, bpm)
    loop = exact(np.vstack([unit] * 4), spec['frames'])
    b = lambda k: int(round(beats[k]))
    kf = d + 11                                                # where the fanfare stops and the chords begin
    fan = y[:b(kf)]
    tail_n = spec['head_len'] - spec['head_frames']
    need = spec['head_frames'] - len(fan) + 480                # chords up to the loop's entry...
    src = y[b(kf) - 480:b(kf + 9)]                             # ...from 9 beats of them (4.5 s), stretched to need + the tail
    ratio = (need + tail_n) / (b(kf + 5) - b(kf) + 480 + int(1.2 * SR))
    chords = to_len(src[:int((need + tail_n) / ratio)], need + tail_n)
    # level the three parts against the groove: the fanfare 2.5 dB over it, the chords 2 dB under it
    ref = rms_db(unit)
    fan = fan * 10 ** ((ref + 2.5 - rms_db(fan[int(.3 * SR):])) / 20)
    chords = chords * 10 ** ((ref - 2.0 - rms_db(chords)) / 20)
    head = join(fan, chords, 480)
    assert len(head) == spec['head_len'], (len(head), spec['head_len'])
    pre = fade(head, 0, tail_n)
    pre[:96] *= np.linspace(0, 1, 96)[:, None]
    return pre, loop, dict(found=len(unit) * 4, rho=s['rho'], start_s=s['S'] / SR, bpm=bpm)


MAKE = {'base': cue_long, 'bonus': cue_long, 'menu': cue_menu, 'intro': cue_intro, 'total': cue_total}


# ------------------------------------------------------------------ build
def build(cue, wav=False):
    spec = CUES[cue]
    pre, loop, info = MAKE[cue](cue)
    assert len(loop) == spec['frames'] and len(pre) == spec.get('head_len', 0), (cue, len(loop), len(pre))
    # level: the loop reads -14 LUFS under a ceiling of -1 dBFS. A sparse cue of bare kicks cannot get there on gain
    # alone, so the peaks are limited (a few dB on the hits, nothing on the body) and the gain found again.
    g = 10 ** ((B.MASTER_LUFS - B.lufs(np.vstack([loop, loop]))) / 20)
    for _ in range(4):
        l2 = limit(loop * g, periodic=True)
        err = B.MASTER_LUFS - B.lufs(np.vstack([l2, l2]))
        if abs(err) < .1:
            break
        g *= 10 ** (err / 20)
    red = 20 * np.log10(np.abs(loop * g).max() / .89) if np.abs(loop * g).max() > .89 else 0.0
    loop = l2
    pre = limit(pre * g) if len(pre) else pre
    peak = max(np.abs(loop).max(), np.abs(pre).max() if len(pre) else 0)
    cue_pcm = np.vstack([pre, loop])
    ogg, aac = os.path.join(OUT, f'music_{cue}.ogg'), os.path.join(OUT, f'music_{cue}.aac')
    B.encode(cue_pcm, ogg, 'ogg', 'libopus', B.OPUS_RATE, 'flt')
    lead = loop[-B.PREROLL:] if not len(pre) else np.zeros((B.PREROLL, 2))
    B.encode(np.vstack([lead, cue_pcm]), aac, 'adts', 'aac', B.AAC_RATE, 'fltp')
    # what a decoder hands back: Opus to the sample, AAC with its encoder delay in front - both as the page's table says
    hl = len(pre)
    drums = cue_pcm[hl + SR // 4:hl + SR // 4 + SR]
    yo = B.decoded(ogg)
    assert len(yo) == len(cue_pcm), (cue, len(yo), len(cue_pcm))
    assert B.offset_of(yo, drums, hl + SR // 4) == hl + SR // 4, cue
    ya = B.decoded(aac)
    aac_start = B.offset_of(ya, drums, B.PREROLL + 1024 + hl + SR // 4) - hl - SR // 4
    assert aac_start == AAC_START and len(ya) == AAC_FRAMES[cue], (cue, aac_start, len(ya))
    out = dict(cue=cue, frames=len(loop), head=spec.get('head_frames', 0), headLen=hl, aacStart=aac_start, aacFrames=len(ya),
               loop_lufs=round(float(B.lufs(np.vstack([loop, loop]))), 2), peak=round(float(np.abs(cue_pcm).max()), 3),
               seconds=round(len(cue_pcm) / SR, 3), ogg_kb=os.path.getsize(ogg) // 1024, aac_kb=os.path.getsize(aac) // 1024,
               resampled_from=info['found'], seam_rho=round(info['rho'], 3), loop_from_s=round(info['start_s'], 2), bpm=round(info['bpm'], 3),
               semis=PLAN[cue]['semis'], how=PLAN[cue]['how'], limited_db=round(float(red), 1))
    print('  ' + json.dumps(out))
    if wav:
        os.makedirs(PREVIEW, exist_ok=True)
        demo = np.vstack([pre, loop, loop])
        with wave.open(os.path.join(PREVIEW, cue + '.wav'), 'wb') as fh:
            fh.setnchannels(2); fh.setsampwidth(2); fh.setframerate(SR)
            fh.writeframes((np.clip(demo, -1, 1) * 32767).astype('<i2').tobytes())
    return out


def main(argv):
    want = [a for a in argv if a in CUES] or list(CUES)
    rep = {}
    for cue in want:
        print(cue)
        rep[cue] = build(cue, wav='--wav' in argv)
    p = os.path.join(ROOT, 'art', 'music-src', 'build.json')
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(rep)
    json.dump(old, open(p, 'w'), indent=1)


if __name__ == '__main__':
    main(sys.argv[1:])

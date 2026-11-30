"""SCREAMWARE's synthesised layers: lo-fi hacker hardware in numpy (48 kHz mono float, noise-free by construction).

8-bit chip voices (pulse / triangle, band-limited by oversampling, then low-passed so they never get shrill), a
theremin, CRT hum and thumps, static and tape whooshes, glitch grains, a little bit-crush. Everything pitched sits in
D major pentatonic (D E F# A B; the Zero-Day sounds use B minor, which is inside the same notes), like the High Peaks
set it replaces - the page pitches several of these by ratio (index.html SND_SCALE), so the root must stay D.
"""
import numpy as np
from scipy import signal
from audio import SR, hz

OS = 4   # oversampling for the chip oscillators


def N(dur):
    """Samples in dur seconds - the one rounding every generator and envelope here shares."""
    return int(round(dur * SR))


def t_(dur):
    return np.arange(int(round(dur * SR))) / SR


def env(n, att=.003, tau=.1, hold=0.0, rel=None):
    """Raised-cosine attack, optional hold, exponential decay; `rel` seconds of fade at the very end."""
    t = np.arange(n) / SR
    a = np.where(t < att, .5 - .5 * np.cos(np.pi * np.clip(t / max(att, 1e-6), 0, 1)), 1.0)
    e = a * np.exp(-np.maximum(0, t - att - hold) / tau)
    if rel:
        r = min(n, int(rel * SR))
        if r > 1:
            e[-r:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, r))
    return e


def swell(n, up=.6, down=.4, power=1.6):
    """A soft rise and fall (for theremin swells and pads): the peak sits `up` of the way through."""
    u = np.arange(n) / max(1, n - 1)
    return np.where(u < up, np.sin(.5 * np.pi * u / up) ** power, np.cos(.5 * np.pi * (u - up) / max(1e-6, down)) ** power * (u < up + down))


def _freq(f, n):
    return np.full(n, float(f)) if np.isscalar(f) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f)), np.asarray(f, float))


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, min(f, SR / 2 - 200), 'lowpass', fs=SR, output='sos'), x, axis=0)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x, axis=0)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, min(hi, SR / 2 - 200)], 'bandpass', fs=SR, output='sos'), x, axis=0)


def pulse(f, dur, duty=.5, cut=4200, phase=0.0):
    """Chip pulse wave (duty .5 square, .25 / .125 the thinner NES voices). f: Hz or an array for a glide.
    Made at 4x the rate and decimated (no aliasing whistle), then low-passed at `cut` so it stays soft."""
    n = int(round(dur * SR)) * OS
    fr = _freq(f, n)
    ph = (phase + np.cumsum(fr) / (SR * OS)) % 1.0
    x = np.where(ph < duty, 1.0, -1.0) - (2 * duty - 1)
    y = signal.resample_poly(x, 1, OS)
    return lp(y, cut)


def tri(f, dur, steps=16, cut=5000, phase=0.0):
    """Chip triangle: a triangle quantised to `steps` levels (the NES bass voice's faint grit); steps=0 is a clean one."""
    n = int(round(dur * SR)) * OS
    fr = _freq(f, n)
    ph = (phase + np.cumsum(fr) / (SR * OS)) % 1.0
    x = 4 * np.abs(ph - .5) - 1
    if steps:
        x = np.round((x * .5 + .5) * (steps - 1)) / (steps - 1) * 2 - 1
    return lp(signal.resample_poly(x, 1, OS), cut)


def sine(f, dur, phase=0.0):
    n = int(round(dur * SR))
    return np.sin(2 * np.pi * (phase + np.cumsum(_freq(f, n)) / SR))


def note(name, dur, tau=.12, duty=.25, att=.003, cut=4200, voice='pulse', hold=0.0, vib=0.0, detune=0.0):
    """One chip note with its envelope. vib: a 6 Hz vibrato in semitones; detune: cents."""
    f = hz(name) if isinstance(name, str) else float(name)
    f *= 2 ** (detune / 1200)
    n = int(round(dur * SR))
    if vib:
        f = f * 2 ** (vib / 12 * np.sin(2 * np.pi * 6 * np.arange(n) / SR))
    x = pulse(f, dur, duty, cut) if voice == 'pulse' else tri(f, dur, cut=cut) if voice == 'tri' else sine(f, dur)
    return x[:n] * env(n, att, tau, hold, rel=min(.02, dur / 4))


def place(dst, src, at=0.0, gain=1.0):
    i = int(round(at * SR))
    if i < 0:
        src, i = src[-i:], 0
    n = min(len(src), len(dst) - i)
    if n > 0:
        dst[i:i + n] += gain * src[:n]
    return dst


def arp(notes, step=.06, dur=.2, tau=.09, duty=.25, voice='pulse', cut=4200, gains=None, total=None):
    """Notes one after another, `step` s apart (a chip arpeggio)."""
    out = np.zeros(int(round((total or step * (len(notes) - 1) + dur) * SR)))
    for i, nm in enumerate(notes):
        place(out, note(nm, dur, tau, duty, voice=voice, cut=cut), i * step, gains[i] if gains else 1.0)
    return out


def chord(notes, dur, tau=.4, duty=.5, voice='pulse', cut=3000, att=.004, spread=0.0, detune=4.0):
    """Notes together (rolled by `spread` s), each a hair detuned against the next so the chord shimmers."""
    out = np.zeros(int(round((dur + spread * len(notes)) * SR)))
    for i, nm in enumerate(notes):
        place(out, note(nm, dur, tau, duty, att, cut, voice, detune=detune * ((i % 3) - 1)), i * spread, 1.0 / (1 + .12 * i))
    return out / max(1, len(notes)) ** .5


def theremin(f, dur, vib_rate=5.6, vib=.28, att=.5, power=1.4):
    """A 1950s horror theremin: a sine with a breath of 2nd and 3rd harmonic, a wide slow vibrato that comes in
    late, and a soft swell. f: Hz or an array to glide through (portamento is the instrument)."""
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    fr = _freq(f, n)
    depth = vib * np.clip(t / (dur * .5), 0, 1)
    fr = fr * 2 ** (depth / 12 * np.sin(2 * np.pi * vib_rate * t))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) + .22 * np.sin(2 * ph + .4) + .08 * np.sin(3 * ph)
    return x * swell(n, att, 1 - att, power)


def thump(f0, f1, dur, tau, att=.002):
    """A low knock: a sine falling from f0 to f1."""
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** np.clip(t / dur, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, att, tau, rel=min(.02, dur / 4))


def noise(rng, dur, lo, hi, att=.003, tau=.05, order=2, hold=0.0):
    n = int(round(dur * SR))
    return bp(rng.standard_normal(n), lo, hi, order) * env(n, att, tau, hold, rel=min(.02, dur / 4))


def static(rng, dur, lo=500, hi=5000, rate=4000, crackle=.5):
    """TV static: sample-and-hold noise (a chip noise channel at `rate` Hz) band-limited, with random crackle pops."""
    n = int(round(dur * SR))
    hold = max(1, int(SR / rate))
    x = np.repeat(rng.standard_normal(n // hold + 2), hold)[:n]
    x = bp(x, lo, hi)
    if crackle:
        k = max(1, int(dur * 120 * crackle))
        pops = np.zeros(n)
        pops[rng.integers(0, n, k)] = rng.uniform(-1, 1, k) * 4
        x = x + bp(pops, 900, 4500) * 6
    return x


def sweep_noise(rng, dur, f0, f1, width=1.2, shape=None, bands=7):
    """A whoosh: noise through a band that slides from f0 to f1 (Hz). Built from fixed bands cross-faded in turn, so
    there is no zipper. width: the band's width in octaves. shape: its loudness over time (default a soft arch)."""
    n = int(round(dur * SR))
    u = np.arange(n) / max(1, n - 1)
    raw = rng.standard_normal(n)
    cs = np.geomspace(f0, f1, bands)
    pos = u * (bands - 1)
    out = np.zeros(n)
    for i, c in enumerate(cs):
        lo, hi = c / 2 ** (width / 2), c * 2 ** (width / 2)
        g = np.clip(1 - np.abs(pos - i), 0, 1)
        out += bp(raw, max(30, lo), min(hi, 11000)) * g
    e = np.sin(np.pi * u) ** 1.3 if shape is None else shape
    return out * e


def crush(x, bits=6, rate=None):
    """Bit-crush (quantise to `bits`) and, with `rate`, hold samples at that rate; then a low-pass at 0.45 x rate to
    take the aliasing's edge off. For grit, never for fizz."""
    y = x
    if rate:
        h = max(1, int(round(SR / rate)))
        idx = (np.arange(len(x)) // h) * h
        y = x[idx]
        y = lp(y, min(9000, rate * .45), 4)
    if bits:
        pk = np.abs(y).max() + 1e-12
        q = 2 ** (bits - 1)
        y = np.round(y / pk * q) / q * pk
    return y


def glitch_grains(rng, dur, n_grains, f_lo=300, f_hi=1800, grain=(.012, .04), decay=1.5, duty=.5, notes=None):
    """Pixel shatter: short chip blips (random pitches, or picked from `notes`) scattered over `dur`, denser and
    louder at the start. Returns (mono, [(time, pan)]) with the grains already mixed centre; use grains_stereo for pan."""
    out = np.zeros(int(round(dur * SR)))
    for _ in range(n_grains):
        at = dur * .9 * rng.random() ** decay
        g = rng.uniform(*grain)
        f = hz(notes[rng.integers(len(notes))]) if notes else float(np.exp(rng.uniform(np.log(f_lo), np.log(f_hi))))
        s = pulse(f, g, duty, cut=3600) * env(int(round(g * SR)), .001, g * .5, rel=g / 3)
        place(out, s, at, (1 - at / dur) ** 1.2 * rng.uniform(.5, 1))
    return out


def wobble(x, rate=.9, depth=.004, phase=0.0):
    """Tape wow: the pitch drifting slowly (a time-warp by a slow sine). depth: the peak speed change (0.004 = 7 cents)."""
    n = len(x)
    t = np.arange(n) / SR
    warp = t + depth / (2 * np.pi * rate) * np.sin(2 * np.pi * rate * t + phase)
    return np.interp(warp * SR, np.arange(n), x, left=0, right=0)


def sat(x, drive=1.5):
    """Soft tape saturation, level-matched."""
    pk = np.abs(x).max() + 1e-12
    return np.tanh(x / pk * drive) / np.tanh(drive) * pk


def norm(x, peak=1.0):
    return x * (peak / (np.abs(x).max() + 1e-12))


def bubble(f0, dur, rise=.7):
    t = t_(dur)
    f = f0 * (1 + rise * (t / dur) ** .8)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .002, dur * .45, rel=dur / 4)


def click(rng, f=1800, dur=.012, tau=.003):
    """A small plastic / relay click: a damped resonance with a grain of noise."""
    n = int(round(dur * SR))
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) + .5 * np.sin(2 * np.pi * f * 1.52 * t) + .3 * bp(rng.standard_normal(n), f * .6, f * 2.2)
    return s * env(n, .0005, tau, rel=dur / 3)


class Mix:
    """A stereo canvas: place a mono (or stereo) sound at a time, a level and a place left to right (-1 .. 1)."""
    def __init__(self, dur):
        self.x = np.zeros((int(round(dur * SR)), 2))

    def add(self, s, at=0.0, gain=1.0, pan=0.0):
        i = int(round(at * SR))
        if i < 0:
            s, i = s[-i:], 0
        n = min(len(s), len(self.x) - i)
        if n <= 0:
            return self
        if s.ndim == 2:
            self.x[i:i + n] += s[:n] * gain
            return self
        a = (pan + 1) * np.pi / 4
        self.x[i:i + n, 0] += s[:n] * gain * np.cos(a) * 1.4142
        self.x[i:i + n, 1] += s[:n] * gain * np.sin(a) * 1.4142
        return self

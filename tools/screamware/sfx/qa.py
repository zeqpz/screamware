"""QA every delivered sound against the High Peaks file it replaced (art/screamware/sfx_old_measure.json).

    python qa.py            -> art/screamware/sfx_qa.json, a table on stdout, the failures listed at the end

Both copies (.ogg and .aac) are decoded with ffmpeg and measured with the same code as the baseline. Checks:
  decode     both copies decode to audio
  length     within 10% of the old file (loops: the Opus copy is the old frame count exactly)
  loudness   within 0.5 LU of the old file (integrated, BS.1770; clips under 0.4 s padded to one gating block)
  peak       at or under -6.0 dBFS in both copies (the old set's ceiling)
  start/end  no clipped start (the first sample of the master under -50 dBFS re its peak... the master starts on an
             exact zero) and no clipped tail (the last 5 ms at least 40 dB under the peak; the master ends on zero)
  loops      reels, money_tick, hover_loop: the jump across the wrap against the file's own sample steps, and a click
             detector (5 kHz+ energy in the 6 ms round the wrap against the same measure at 50 other points)
  shrill     centroid and share of energy over 5 kHz, against the old file: flagged if the centroid is over 2.2 kHz
             or over 1.3x the old one (when that is above 1.5 kHz), or the 5 kHz+ share is over 10%
  pitch      the sounds the page pitches by ratio sit on their notes (line: D; ice_mult: D5; glint: D6 / 0.92;
             jp ticks: D5 F#5 A5 D6; mult_double: D6 E6 F#6), within 12 cents
  kept       the HUD's and the intro's files are byte-for-byte what they were (sizes; git tells the rest)"""
import os, sys, json
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import build as BLD
import measure as M

SR = 48000
ASSETS = os.path.join(A.ROOT, 'frontend', 'assets')
MASTERS = os.path.join(A.ROOT, 'art', 'screamware', 'sfx_masters')
OLD = BLD.OLD
NOTE = {'sfx_line': ('D3', 'any octave'), 'sfx_ice_mult': 587.33, 'sfx_glint': 1174.66 / .92, 'sfx_jp_tick_mini_1': 587.33, 'sfx_jp_tick_minor_1': 739.99,
        'sfx_jp_tick_major_1': 880.0, 'sfx_jp_tick_grand_1': 1174.66, 'sfx_mult_double_1': 1174.66, 'sfx_mult_double_2': 1318.51, 'sfx_mult_double_3': 1479.98}


def f0_near(x, f, tail=True):
    """The strongest spectral line within a semitone and a half of f (Hz), read on the sound's tail (after any glide)."""
    m = x.mean(1)
    m = m[len(m) // 3:] if tail and len(m) > 4000 else m
    n = 1 << 18
    S = np.abs(np.fft.rfft(m * np.hanning(len(m)), n)); fr = np.fft.rfftfreq(n, 1 / SR)
    sel = (fr > f * 2 ** (-1.5 / 12)) & (fr < f * 2 ** (1.5 / 12))
    return float(fr[sel][np.argmax(S[sel])])


def loop_seam(x):
    step = np.abs(np.diff(x, axis=0)).max(1)
    jump = float(np.abs(x[0] - x[-1]).max())
    y = np.vstack([x, x, x]).mean(1)
    hf = np.abs(signal.sosfiltfilt(signal.butter(4, 5000, 'hp', fs=SR, output='sos'), y))
    w = int(.003 * SR); n = len(x)
    at = lambda i: float(hf[i - w:i + w].max())
    rng = np.random.default_rng(1)
    others = np.array([at(n + int(i)) for i in rng.integers(w, n - w, 50)])
    return dict(jump=jump, step_p99=float(np.percentile(step, 99)), click_at_wrap=at(2 * n), click_elsewhere_p90=float(np.percentile(others, 90)))


def main():
    out, fails = {}, []
    kept_changed = []
    for name in sorted(OLD):
        if name.startswith('music_'):
            continue
        o = OLD[name]
        stem = name[4:]
        st = stem if stem in BLD.SETS else stem.rsplit('_', 1)[0]
        ogg, aac = os.path.join(ASSETS, name + '.ogg'), os.path.join(ASSETS, name + '.aac')
        if st not in BLD.SETS:
            same = os.path.getsize(ogg) == o['ogg_bytes'] and os.path.getsize(aac) == o['aac_bytes']
            out[name] = dict(status='kept', unchanged=same, seconds=o['seconds'], lufs=o['lufs'])
            if not same:
                kept_changed.append(name)
            continue
        r = dict(status='new', made_of=BLD.SETS[st][2]['src'], old_seconds=o['seconds'], old_lufs=o['lufs'], old_peak=o['peak_db'], old_centroid=o['centroid_hz'], old_hi=o['hi_share'])
        bad = []
        try:
            x, xa = M.decode(ogg), M.decode(aac)
        except Exception as e:
            fails.append((name, ['does not decode: ' + str(e)[:80]])); continue
        if not len(x) or not len(xa) or not np.isfinite(x).all():
            bad.append('empty or not finite')
        m = A.measure(x); ma = dict(lufs=A.lufs(xa), peak=A.peak_db(xa))
        w = A.read_wav(os.path.join(MASTERS, name + '.wav'))[0]
        r.update(seconds=m['seconds'], lufs=m['lufs'], peak=m['peak_db'], aac_lufs=round(ma['lufs'], 2), aac_peak=round(ma['peak'], 2), centroid=m['centroid_hz'],
                 hi=round(A.band_ratio(x, SR, 5000, 24000), 4), frames=len(x), aac_frames=len(xa))
        loop = BLD.SETS[st][2].get('loop')
        if loop:
            if len(x) != o['frames']:
                bad.append(f"loop frames {len(x)} != {o['frames']}")
            s = loop_seam(w); r['seam_master'] = {k: round(v, 5) for k, v in s.items()}
            s2 = loop_seam(x); r['seam_ogg'] = {k: round(v, 5) for k, v in s2.items()}
            # the master must wrap clean. The Opus copy always carries a trace of the codec's start-up at the wrap (the
            # High Peaks copies: 0.0034 on hover_loop, 0.0005 on reels, 0.0028 on money_tick): flagged over 0.004 (-48 dBFS)
            if s['jump'] > 3 * s['step_p99'] + 1e-4 or s['click_at_wrap'] > 2.5 * s['click_elsewhere_p90'] + 1e-4:
                bad.append(f'seam (master): jump {s["jump"]:.4f} vs step {s["step_p99"]:.4f}, click {s["click_at_wrap"]:.4f} vs {s["click_elsewhere_p90"]:.4f}')
            if s2['click_at_wrap'] > max(.004, 2.5 * s2['click_elsewhere_p90']) or s2['jump'] > max(.004, 3 * s2['step_p99']):
                bad.append(f'seam (ogg): jump {s2["jump"]:.4f}, click {s2["click_at_wrap"]:.4f}')
        else:
            if abs(m['seconds'] / o['seconds'] - 1) > .10:
                bad.append(f"length {m['seconds']:.3f} vs {o['seconds']:.3f}")
            pk = np.abs(w).max()
            if np.abs(w[0]).max() > pk * 10 ** (-50 / 20) or np.abs(w[-1]).max() > pk * 10 ** (-50 / 20):
                bad.append('master does not start / end on zero')
            if np.abs(x[-int(.005 * SR):]).max() > np.abs(x).max() * 10 ** (-40 / 20):
                bad.append(f'tail not down: last 5 ms at {A.db(np.abs(x[-int(.005 * SR):]).max() / np.abs(x).max()):.0f} dB re peak')
        # the AAC copy against the Opus copy by total energy: the loudness meter gates in 400 ms blocks, so a clip of
        # 0.2 s reads up to 3 LU apart merely for sitting 21 ms later in the file (AAC's priming) - the High Peaks
        # copies read the same way (15 of them over 1 LU apart)
        r['aac_energy_db'] = round(float(10 * np.log10((xa ** 2).sum() / ((x ** 2).sum() + 1e-20))), 2)
        if abs(m['lufs'] - o['lufs']) > .5:
            bad.append(f"loudness {m['lufs']:.1f} vs {o['lufs']:.1f}")
        if abs(r['aac_energy_db']) > .6:
            bad.append(f"aac copy {r['aac_energy_db']:+.1f} dB against the opus copy")
        if m['peak_db'] > -6.0 or ma['peak'] > -6.0:
            bad.append(f"peak {m['peak_db']:.1f} / aac {ma['peak']:.1f}")
        if m['clip']:
            bad.append('clipped samples')
        if m['centroid_hz'] > 2200 or (m['centroid_hz'] > 1500 and m['centroid_hz'] > 1.3 * o['centroid_hz']) or r['hi'] > .10:
            bad.append(f"bright: centroid {m['centroid_hz']} (old {o['centroid_hz']}), 5k+ share {r['hi']}")
        key = name if name in NOTE else 'sfx_' + st
        if key in NOTE:
            f = NOTE[key]
            if isinstance(f, tuple):
                cands = [A.hz('D3'), A.hz('D4'), A.hz('A4')]
                got = [f0_near(x, c) for c in cands]
                cents = max(abs(1200 * np.log2(g / c)) for g, c in zip(got, cands))
                r['pitch'] = [round(g, 1) for g in got]
            else:
                g = f0_near(x, f); cents = abs(1200 * np.log2(g / f)); r['pitch'] = round(g, 1)
            r['pitch_cents_off'] = round(float(cents), 1)
            if cents > 12:
                bad.append(f'pitch {r["pitch"]} is {cents:.0f} cents off')
        r['fail'] = bad
        if bad:
            fails.append((name, bad))
        out[name] = r
    json.dump(out, open(os.path.join(A.ROOT, 'art', 'screamware', 'sfx_qa.json'), 'w'), indent=1, default=float)
    new = [r for r in out.values() if r['status'] == 'new']
    print(f"{len(out)} sfx files: {len(new)} new, {len(out) - len(new)} kept ({len(kept_changed)} of the kept changed: {kept_changed})")
    print(f"new files failing a check: {len(fails)}")
    for n, b in fails:
        print('  ', n, b)
    d = np.array([r['lufs'] - r['old_lufs'] for r in new]); l = np.array([r['seconds'] / r['old_seconds'] - 1 for r in new])
    print(f"loudness new - old: mean {d.mean():+.2f} LU, worst {d[np.argmax(np.abs(d))]:+.2f}; length: mean {l.mean() * 100:+.1f}%, worst {l[np.argmax(np.abs(l))] * 100:+.1f}%")
    print(f"peak (ogg) max {max(r['peak'] for r in new):.2f} dBFS, (aac) max {max(r['aac_peak'] for r in new):.2f}; centroid: median {np.median([r['centroid'] for r in new]):.0f} Hz (old {np.median([r['old_centroid'] for r in new]):.0f}), max {max(r['centroid'] for r in new)}")


if __name__ == '__main__':
    main()

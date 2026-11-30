"""QA the delivered music cues (decoded from frontend/assets/music_<cue>.ogg and .aac) against index.html's MUSIC table.
  python music_qa.py [--plot]
For each: the decoded length against headLen + frames; the AAC copy's length and where the cue starts in it; loudness
of the loop and of the head; peak; the SEAM - the loop wrapped round on itself: the jump across the wrap against the
signal's own sample-to-sample steps, and a click detector (the 6 kHz+ energy in the 10 ms around the wrap against the
same measure at every other bar line of the loop); the key (share of the harmonic energy on the D major / G major /
A major scales and on the D major pentatonic itself). --plot writes art/music-src/preview/qa_<cue>.png."""
import os, re, sys, json
import numpy as np
from scipy import signal, ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'music'))
import build as B   # noqa: E402
SR = 48000


def table():
    s = open(os.path.join(ROOT, 'frontend', 'index.html'), encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'^\s*(base|menu|intro|bonus|total):\s*\{ ogg: "assets/music_\1\.ogg"(.*?)\},\s*$', s, re.M):
        out[m.group(1)] = {k: float(v) for k, v in re.findall(r'(\w+): ([\d.]+)', m.group(2))}
    return out


def harmonic_pc(x):
    mono = signal.resample_poly(x.mean(1), 1, 4)
    f, t, Z = signal.stft(mono, 12000, nperseg=8192, noverlap=8192 - 1024)
    S = np.abs(Z); H = ndimage.median_filter(S, size=(1, 17)); P = ndimage.median_filter(S, size=(17, 1))
    Sh = (S * (H ** 2 / (H ** 2 + P ** 2 + 1e-12))).sum(1)
    sel = (f >= 60) & (f < 2000); midi = 69 + 12 * np.log2(f[sel] / 440)
    pc = np.zeros(12); np.add.at(pc, np.round(midi).astype(int) % 12, Sh[sel] * np.clip(1 - np.abs(midi - np.round(midi)) / .35, 0, 1))
    return pc / pc.sum()


def seam_check(loop, bars):
    wrap = np.vstack([loop[-SR:], loop[:SR]])                     # one second either side of the wrap
    step = np.abs(np.diff(loop, axis=0)).max(1)
    jump = float(np.abs(loop[0] - loop[-1]).max())
    hf = np.abs(signal.sosfiltfilt(signal.butter(4, 6000, 'hp', fs=SR, output='sos'), np.vstack([loop, loop[:SR]]).mean(1)))
    w = int(.005 * SR)
    at = lambda i: float(hf[max(0, i - w):i + w].max())
    bar = len(loop) / bars
    others = np.array([at(int(round(k * bar))) for k in range(1, bars)])
    return dict(jump=jump, step_p999=float(np.percentile(step, 99.9)), click_at_wrap=at(len(loop)), click_other_bars_median=float(np.median(others)),
                click_other_bars_max=float(others.max()))


def main():
    T = table()
    rows = {}
    for cue, t in T.items():
        y = B.decoded(os.path.join(ROOT, 'frontend', 'assets', f'music_{cue}.ogg')).astype(float)
        ya = B.decoded(os.path.join(ROOT, 'frontend', 'assets', f'music_{cue}.aac')).astype(float)
        hl, fr = int(t.get('headLen', 0)), int(t['frames'])
        loop, head = y[hl:hl + fr], y[:hl]
        drums = y[hl + SR // 4:hl + SR // 4 + SR]
        aac_start = B.offset_of(ya, drums, B.PREROLL + 1024 + hl + SR // 4) - hl - SR // 4
        pc = harmonic_pc(loop)
        sc = np.zeros(12); sc[[2, 4, 6, 7, 9, 11, 1]] = 1
        pe = np.zeros(12); pe[[2, 4, 6, 9, 11]] = 1
        r = dict(ogg_frames=len(y), want_frames=hl + fr, aac_frames=len(ya), want_aac_frames=int(t['aacFrames']), aac_start=int(aac_start), want_aac_start=int(t['aacStart']),
                 loop_lufs=round(float(B.lufs(np.vstack([loop, loop]))), 2), head_lufs=round(float(B.lufs(head)), 2) if hl else None,
                 peak_ogg=round(float(np.abs(y).max()), 3), peak_aac=round(float(np.abs(ya).max()), 3),
                 on_D=round(float((pc * sc).sum()), 2), on_G=round(float((pc * np.roll(sc, 5)).sum()), 2), on_A=round(float((pc * np.roll(sc, 7)).sum()), 2),
                 on_penta=round(float((pc * pe).sum()), 2), centroid=round(float(np.sum(np.fft.rfftfreq(1 << 16, 1 / SR) * np.abs(np.fft.rfft(loop[:1 << 16].mean(1))) ** 2) / np.sum(np.abs(np.fft.rfft(loop[:1 << 16].mean(1))) ** 2))),
                 **{k: round(v, 5) for k, v in seam_check(loop, int(t['bars'])).items()})
        r['ok'] = (r['ogg_frames'] == r['want_frames'] and r['aac_frames'] == r['want_aac_frames'] and r['aac_start'] == r['want_aac_start'])
        rows[cue] = r
        print(cue, json.dumps(r))
        if '--plot' in sys.argv:
            import matplotlib; matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            fig, ax = plt.subplots(3, 1, figsize=(15, 10))
            def spec(a, seg, t0, title, marks=()):
                f, tt, Z = signal.stft(seg.mean(1), SR, nperseg=2048, noverlap=2048 - 256)
                P = 20 * np.log10(np.abs(Z) + 1e-9)
                a.pcolormesh(tt + t0, f[1:], P[1:], vmin=P.max() - 70, vmax=P.max(), cmap='magma', shading='auto'); a.set_yscale('log'); a.set_ylim(40, 16000)
                for mk in marks: a.axvline(mk, color='cyan', lw=.8)
                a2 = a.twinx(); a2.plot(np.arange(len(seg)) / SR + t0, seg.mean(1), color='white', lw=.3); a2.set_ylim(-3, 1.2); a2.set_yticks([])
                a.set_title(title, fontsize=9)
            hop = 4800
            full = np.vstack([head, loop])
            rr = np.array([np.sqrt((full[i:i + hop] ** 2).mean()) for i in range(0, len(full) - hop, hop)])
            ax[0].plot(np.arange(len(rr)) * hop / SR, 20 * np.log10(rr + 1e-9)); ax[0].set_ylim(-45, 0); ax[0].grid(alpha=.3)
            if hl: ax[0].axvline(t['head'] / SR, color='r'); ax[0].axvline(hl / SR, color='orange')
            ax[0].set_title(f'{cue}: RMS dB over the cue (red: the loop comes in; orange: the head has rung out)', fontsize=9)
            spec(ax[1], np.vstack([loop[-int(1.5 * SR):], loop[:int(1.5 * SR)]]), -1.5, 'the loop wrapped round: its last 1.5 s, then its first 1.5 s (cyan = the wrap)', (0,))
            if hl:
                h = int(t['head'])
                mix = head[h - 2 * SR:].copy(); n = min(len(mix) - 2 * SR, len(loop)); mix = np.vstack([mix, np.zeros((max(0, 2 * SR - (len(mix) - 2 * SR)), 2))])[:4 * SR]
                mix[2 * SR:] += loop[:2 * SR]
                spec(ax[2], mix, -2, 'as played: the head\'s last 2 s, then the loop coming in under its tail (cyan = the loop starts)', (0,))
            else:
                spec(ax[2], loop[:int(8 * SR)], 0, 'the loop\'s first 8 s')
            fig.tight_layout(); p = os.path.join(ROOT, 'art', 'music-src', 'preview', f'qa_{cue}.png'); os.makedirs(os.path.dirname(p), exist_ok=True); fig.savefig(p, dpi=70); plt.close(fig)
            print('   ', p)
    json.dump(rows, open(os.path.join(ROOT, 'art', 'music-src', 'qa.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()

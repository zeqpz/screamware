"""Listen by numbers: a sheet of spectrograms (log frequency, 60 dB range) with each take's waveform over it.
  python review.py raw [name ...]      cleaned raw takes  -> art/screamware/sfx_raw/review/raw_<n>.png
  python review.py build [stem ...]    built masters      -> art/screamware/sfx_raw/review/build_<n>.png
  python review.py old [stem ...]      the High Peaks files being replaced (decoded from frontend/assets at baseline time
                                       is not kept: this reads art/highpeaks/sfx_masters where a master exists)
Eight takes a sheet."""
import os, sys, glob, re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A

OUT = os.path.join(A.RAW, 'review')


def panel(ax, x, title):
    m = x.mean(1)
    n = 1024 if len(m) > 4096 else 256
    f, t, Z = signal.stft(np.pad(m, (0, max(0, n * 2 - len(m)))), A.SR, nperseg=n, noverlap=n * 3 // 4)
    P = 20 * np.log10(np.abs(Z) + 1e-9)
    top = P.max()
    ax.pcolormesh(t, f[1:], P[1:], vmin=top - 60, vmax=top, cmap='magma', shading='auto')
    ax.set_yscale('log'); ax.set_ylim(60, 16000)
    ax.set_yticks([100, 300, 1000, 3000, 10000]); ax.set_yticklabels(['100', '300', '1k', '3k', '10k'], fontsize=6)
    ax.tick_params(axis='x', labelsize=6)
    ax2 = ax.twinx()
    tt = np.arange(len(m)) / A.SR
    ax2.plot(tt, m / (np.abs(m).max() + 1e-12), color='white', lw=.4, alpha=.8)
    ax2.set_ylim(-4, 1.2); ax2.set_yticks([])
    ax.set_title(title, fontsize=7)


def sheet(items, prefix):
    os.makedirs(OUT, exist_ok=True)
    paths = []
    for s in range(0, len(items), 8):
        part = items[s:s + 8]
        fig, axes = plt.subplots(2, 4, figsize=(15, 6))
        for ax in axes.flat:
            ax.axis('off')
        for ax, (title, x) in zip(axes.flat, part):
            ax.axis('on'); panel(ax, x, title)
        fig.tight_layout()
        p = os.path.join(OUT, f'{prefix}_{s // 8 + 1}.png')
        fig.savefig(p, dpi=80); plt.close(fig)
        paths.append(p)
    return paths


def main():
    mode, want = sys.argv[1], sys.argv[2:]
    items = []
    if mode == 'raw':
        for p in sorted(glob.glob(os.path.join(A.RAW, 'clean', '*.wav'))):
            nm = os.path.basename(p)[:-4]
            if want and not any(nm.startswith(w) for w in want):
                continue
            x = A.read_wav(p)[0]
            items.append((f'{nm}  {len(x) / A.SR:.2f}s cen {A.centroid(x, A.SR):.0f}', x))
    elif mode == 'build':
        for p in sorted(glob.glob(os.path.join(A.RAW, 'build', '*.wav'))):
            nm = os.path.basename(p)[:-4]
            if want and not any(nm[4:].startswith(w) for w in want):
                continue
            x = A.read_wav(p)[0]
            items.append((f'{nm[4:]}  {len(x) / A.SR:.2f}s {A.lufs(x):.1f}LU cen {A.centroid(x, A.SR):.0f}', x))
    for p in sheet(items, mode + ('_' + '_'.join(want) if want else '')):
        print(p)


if __name__ == '__main__':
    main()

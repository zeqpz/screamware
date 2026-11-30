"""Measure every sfx_*/music_* file in frontend/assets (decoded from the .ogg and the .aac): length, loudness, peak,
centroid, share of energy over 5 kHz, start / end levels.
  python measure.py baseline      -> art/screamware/sfx_old_measure.json  (run BEFORE replacing anything)
  python measure.py now           -> art/screamware/sfx_new_measure.json
"""
import os, sys, json, glob, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
ASSETS = os.path.join(A.ROOT, 'frontend', 'assets')
OUTDIR = os.path.join(A.ROOT, 'art', 'screamware')


def decode(path):
    b = subprocess.run([FF, '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, '<f4').reshape(-1, 2).astype(float)


def one(path):
    x = decode(path)
    if not len(x):
        return dict(error='empty')
    m = A.measure(x) if len(x) < 48000 * 30 else dict(seconds=round(len(x) / 48000, 3), peak_db=round(A.peak_db(x), 2), lufs=round(A.lufs(x), 2),
                                                        centroid_hz=round(A.centroid(x, 48000)), clip=int((np.abs(x) > .999).sum()))
    m['hi_share'] = round(A.band_ratio(x, 48000, 5000, 24000), 4)
    n = min(len(x), 480)
    m['start_db'] = round(A.db(np.abs(x[:n]).max()), 1)       # first 10 ms peak
    m['end_db'] = round(A.db(np.abs(x[-n:]).max()), 1)        # last 10 ms peak
    m['frames'] = len(x)
    return m


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else 'now'
    out = {}
    for p in sorted(glob.glob(os.path.join(ASSETS, 'sfx_*.ogg')) + glob.glob(os.path.join(ASSETS, 'music_*.ogg'))):
        name = os.path.basename(p)[:-4]
        r = one(p)
        a = p[:-4] + '.aac'
        if os.path.exists(a):
            xa = decode(a)
            r['aac_frames'] = len(xa); r['aac_peak_db'] = round(A.peak_db(xa), 2)
            r['aac_lufs'] = round(A.lufs(xa), 2)
        else:
            r['aac_frames'] = None
        r['ogg_bytes'] = os.path.getsize(p); r['aac_bytes'] = os.path.getsize(a) if os.path.exists(a) else 0
        out[name] = r
    dst = os.path.join(OUTDIR, 'sfx_old_measure.json' if which == 'baseline' else 'sfx_new_measure.json')
    if which == 'baseline' and os.path.exists(dst):
        sys.exit('baseline exists already: ' + dst)
    json.dump(out, open(dst, 'w'), indent=1)
    print(len(out), 'files ->', dst)


if __name__ == '__main__':
    main()

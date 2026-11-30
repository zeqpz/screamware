"""Encode the built SCREAMWARE sounds over the High Peaks files they replace: frontend/assets/sfx_<stem>[_<n>].ogg
(Opus, 48 kHz, 96 kb/s stereo) and .aac (AAC-LC in ADTS, 48 kHz, 128 kb/s stereo) - the same encoders and settings as
tools/highpeaks/sfx/deliver.py (the imageio-ffmpeg binary of the venv) - and keep the 16-bit WAV masters in
art/screamware/sfx_masters/. Writes art/screamware/sfx_manifest.json.

    python deliver.py [stem ...]

It only ever REPLACES: a file that is not already in frontend/assets under that exact name is refused (no new sound
names, no renames - index.html is not touched), and the kept sounds (build.py KEPT: the HUD's and the intro's) are
never written. If a codec's overshoot pushes a decoded peak over -6.2 dBFS, that copy is re-encoded a touch quieter."""
import os, sys, json, shutil, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import build as BLD
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
BUILD = os.path.join(A.RAW, 'build')
ASSETS = os.path.join(A.ROOT, 'frontend', 'assets')
MAN = os.path.join(A.ROOT, 'art', 'screamware', 'sfx_manifest.json')
MASTERS = os.path.join(A.ROOT, 'art', 'screamware', 'sfx_masters')
OPUS = ['-c:a', 'libopus', '-b:a', '96k', '-ar', '48000', '-vbr', 'on', '-application', 'audio']
AAC = ['-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-f', 'adts']


def ff(*args):
    subprocess.run([FF, '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)


def decode(path):
    b = subprocess.run([FF, '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, '<f4').reshape(-1, 2).astype(float)


def encode(src, dst, codec_args, ceil=-6.2):
    ff('-i', src, *codec_args, dst)
    pk, vol = A.peak_db(decode(dst)), 0.0
    for _ in range(4):
        if pk <= ceil:
            break
        vol += ceil - pk - .15
        ff('-i', src, '-af', f'volume={vol:.2f}dB', *codec_args, dst)
        pk = A.peak_db(decode(dst))
    return pk


def main():
    rep = json.load(open(os.path.join(BUILD, 'report.json')))
    man = json.load(open(MAN)) if os.path.exists(MAN) else {}
    want = sys.argv[1:]
    os.makedirs(MASTERS, exist_ok=True)
    n = 0
    for stem, r in rep.items():
        if (want and stem not in want) or stem not in BLD.SETS:
            continue
        assert stem not in BLD.KEPT
        rows = []
        for f in r['files']:
            base = f['file'][:-4]
            for ext in ('.ogg', '.aac'):
                if not os.path.exists(os.path.join(ASSETS, base + ext)):
                    raise SystemExit(f'refusing to add a new file: {base + ext} is not in frontend/assets')
            src = os.path.join(BUILD, f['file'])
            shutil.copyfile(src, os.path.join(MASTERS, base + '.wav'))
            po = encode(src, os.path.join(ASSETS, base + '.ogg'), OPUS)
            pa = encode(src, os.path.join(ASSETS, base + '.aac'), AAC)
            rows.append(dict(file=base, seconds=f['seconds'], lufs=f['lufs'], peak_db=f['peak_db'], peak_db_ogg=round(po, 2), peak_db_aac=round(pa, 2),
                             centroid_hz=f['centroid_hz'], old_seconds=f['old_seconds'], old_lufs=f['old_lufs']))
            n += 1
        man[stem] = dict(files=rows, made_of=r['src'], loop=r['loop'], purpose=r['purpose'], replaces='High Peaks file of the same name')
        print(f'{stem:16s} {len(rows)}', flush=True)
    json.dump(man, open(MAN, 'w'), indent=1, default=float)
    print(n, 'files delivered;', MAN)


if __name__ == '__main__':
    main()

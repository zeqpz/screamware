"""Generate SCREAMWARE's music takes with Google's Lyria 3 through OpenRouter (tools/music/lyria.py's streaming call,
with the key read from ~/Documents/gamdevkey.txt - never printed).

  python music_gen.py base bonus menu intro total     one take of each, with the model cues.py names (pro $0.08, clip $0.04)

Takes land in art/music-src/takes/screamware/<cue>_<stamp>.mp3 with a .json beside each (model, prompt, usage/cost).
At most 4 requests in flight. Copy the keeper to art/music-src/<cue>.mp3 (music_build.py --take does it)."""
import json, os, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'music'))
import lyria                      # noqa: E402
from cues import CUES             # noqa: E402

lyria.KEY_FILE = os.path.join(os.path.expanduser('~'), 'Documents', 'gamdevkey.txt')
OUT = os.path.join(ROOT, 'art', 'music-src', 'takes', 'screamware')
gate = threading.Semaphore(4)


def take(cue, stamp, log):
    model = lyria.MODELS[CUES[cue].get('model', 'pro')]
    with gate:
        t0 = time.time()
        for attempt in range(2):          # a prompt can come back PROHIBITED_CONTENT once and pass the next time
            try:
                blob, text, usage = lyria.generate(CUES[cue]['prompt'], model)
                break
            except Exception as e:
                err = str(e)[:300]
                if attempt == 1 or 'HTTP 402' in err and 'in_flight' not in err:
                    log.append(f'{cue}: FAILED {err}'); return
                time.sleep(25)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f'{cue}_{stamp}.mp3')
    open(path, 'wb').write(blob)
    json.dump({'cue': cue, 'model': model, 'prompt': CUES[cue]['prompt'], 'text': text, 'usage': usage},
              open(path[:-4] + '.json', 'w', encoding='utf-8'), indent=1)
    log.append(f"{cue}: {path} ({len(blob) // 1024} KB, {time.time() - t0:.0f} s, ${(usage or {}).get('cost', '?')})")


def main(argv):
    cues = [a for a in argv if a in CUES]
    if not cues:
        sys.exit(f"which cue? {', '.join(CUES)}")
    stamp = time.strftime('%Y%m%d-%H%M%S')
    log = []
    jobs = [threading.Thread(target=take, args=(c, stamp, log)) for c in cues]
    for j in jobs:
        j.start()
    for j in jobs:
        j.join()
    print('\n'.join(sorted(log)))


if __name__ == '__main__':
    main(sys.argv[1:])

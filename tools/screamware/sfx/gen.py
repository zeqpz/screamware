"""Generate raw takes (resumable): art/screamware/sfx_raw/<name>_<take>.pcm (int16 LE stereo 24 kHz).
Every call is logged to art/screamware/sfx_raw/log.jsonl (name, take, seconds, generation id, cost).
  python gen.py [--first] [--cap 0.40] [name ...]   --first: only take 1 of each name
  python gen.py --cost                               fill in each logged call's real cost and print the total
At most 4 requests in flight. It stops before a batch that would take the pass over --cap dollars (default 0.40),
counting a take not yet priced at $0.0025 a second."""
import os, sys, json, time, concurrent.futures as cf, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orapi, spec

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
RAW = os.path.join(ROOT, 'art', 'screamware', 'sfx_raw')
LOG = os.path.join(RAW, 'log.jsonl')
RATE = 0.0025      # dollars a second of returned audio (measured 2026-11-30: 10.0 s -> $0.025)
EST = 4.0          # seconds a take is guessed at before it exists
_lock = threading.Lock()


def log(rec):
    with _lock, open(LOG, 'a') as f:
        f.write(json.dumps(rec) + '\n')


def one(name, prompt, take):
    out = os.path.join(RAW, f'{name}_{take}.pcm')
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return name, take, 'kept', 0
    t0 = time.time()
    try:
        b, h = orapi.speech(prompt)
    except Exception as e:
        log(dict(name=name, take=take, seconds=0, error=str(e)[:200], t=time.time()))
        return name, take, f'ERR {str(e)[:160]}', 0
    open(out + '.part', 'wb').write(b)
    os.replace(out + '.part', out)
    sec = len(b) / 4 / 24000
    log(dict(name=name, take=take, seconds=round(sec, 3), id=h.get('X-Generation-Id'), wall=round(time.time() - t0, 1), t=time.time(), prompt=prompt))
    return name, take, f'{sec:.2f}s', sec


def spent():
    """Dollars so far: each logged call's real cost, or seconds x RATE where it is not known yet."""
    tot, n = 0.0, 0
    if not os.path.exists(LOG):
        return 0.0, 0
    for line in open(LOG):
        r = json.loads(line)
        if not r.get('id'):
            continue
        n += 1
        tot += r['cost'] if 'cost' in r else r.get('seconds', 0) * RATE
    return tot, n


def fill_costs():
    recs = [json.loads(l) for l in open(LOG)]
    for r in recs:
        if r.get('id') and 'cost' not in r:
            try:
                with orapi._req('/generation?id=' + r['id']) as resp:
                    r['cost'] = float(json.load(resp)['data']['total_cost'])
            except Exception:
                pass
    with open(LOG, 'w') as f:
        for r in recs:
            f.write(json.dumps(r) + '\n')


def main():
    os.makedirs(RAW, exist_ok=True)
    args = sys.argv[1:]
    if args[:1] == ['--cost']:
        fill_costs(); tot, n = spent()
        print(f'{n} calls, ${tot:.4f}'); return
    first = '--first' in args
    cap = float(args[args.index('--cap') + 1]) if '--cap' in args else 0.40
    names = [a for a in args if a in spec.S]
    work = [(n, p, t) for n, p, k, _ in spec.jobs() if not names or n in names
            for t in range(1, (1 if first else k) + 1) if not os.path.exists(os.path.join(RAW, f'{n}_{t}.pcm'))]
    print(f'{len(work)} takes to make, ${spent()[0]:.4f} spent so far, cap ${cap:.2f}', flush=True)
    done = 0
    with cf.ThreadPoolExecutor(4) as ex:
        for i in range(0, len(work), 4):
            tot, _ = spent()
            batch = work[i:i + 4]
            if tot + len(batch) * EST * RATE > cap:
                print(f'stopping: ${tot:.4f} spent, the next {len(batch)} would pass ${cap:.2f}'); break
            for n, t, r, d in ex.map(lambda w: one(*w), batch):
                done += 1
                print(f'[{done}/{len(work)}] {n}_{t}: {r}', flush=True)
    tot, n = spent()
    print(f'{n} calls logged, about ${tot:.4f}', flush=True)


if __name__ == '__main__':
    main()

"""OpenRouter text-to-audio for the SCREAMWARE SFX pass (from tools/highpeaks/sfx/orapi.py).
The key is read from ~/Documents/gamdevkey.txt inside this module and never printed, logged or committed."""
import json, os, time, urllib.request, urllib.error

KEY_FILE = os.path.join(os.path.expanduser('~'), 'Documents', 'gamdevkey.txt')
BASE = 'https://openrouter.ai/api/v1'
MODEL = 'bytedance-seed/seed-audio-1-0'


def _key():
    return open(KEY_FILE, encoding='utf-8').read().strip()


def _req(path, body=None, timeout=240):
    data = None if body is None else json.dumps(body).encode('utf-8')
    req = urllib.request.Request(BASE + path, data=data, method='POST' if body is not None else 'GET')
    req.add_header('Authorization', 'Bearer ' + _key())
    req.add_header('X-Title', 'sfx tools')
    if body is not None:
        req.add_header('Content-Type', 'application/json')
    return urllib.request.urlopen(req, timeout=timeout)


def credit_left():
    """Dollars left on the account (OpenRouter /credits: bought - used)."""
    with _req('/credits') as r:
        d = json.load(r)['data']
    return float(d['total_credits']) - float(d['total_usage'])


def speech(text, retries=4):
    """Returns (pcm_bytes, headers dict). int16 LE stereo 24 kHz.
    A 400 is the provider's random moderation reject (~1%): tried again. A 402 "in_flight_budget_exhausted" means
    too many requests are in the air for what the account holds: wait and try again."""
    body = {'model': MODEL, 'input': text, 'response_format': 'pcm'}
    last = None
    for a in range(retries):
        try:
            with _req('/audio/speech', body) as r:
                return r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            msg = e.read()[:300]
            last = f'HTTP {e.code}: {msg!r}'
            if e.code == 402 and b'in_flight' in msg:
                time.sleep(20 + 10 * a); continue
            if e.code in (401, 402, 403):
                break
        except Exception as e:
            last = repr(e)
        time.sleep(3 + 4 * a)
    raise RuntimeError(last)

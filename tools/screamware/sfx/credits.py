"""Print the OpenRouter account's credit (never the key).  python credits.py"""
import json, os, urllib.request
KEY_FILE = os.path.join(os.path.expanduser('~'), 'Documents', 'gamdevkey.txt')


def credits():
    key = open(KEY_FILE, encoding='utf-8').read().strip()
    out = {}
    for path in ('/credits', '/key'):
        req = urllib.request.Request('https://openrouter.ai/api/v1' + path, headers={'Authorization': 'Bearer ' + key})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                out[path] = json.load(r).get('data')
        except Exception as e:
            out[path] = repr(e)[:200]
    return out


if __name__ == '__main__':
    c = credits()
    d = c['/credits']
    if isinstance(d, dict):
        print(f"total_credits {d.get('total_credits')}  total_usage {d.get('total_usage')}  left {d.get('total_credits', 0) - d.get('total_usage', 0):.4f}")
    else:
        print('/credits', d)
    k = c['/key']
    if isinstance(k, dict):
        print('key: usage', k.get('usage'), 'limit', k.get('limit'), 'limit_remaining', k.get('limit_remaining'), 'is_free_tier', k.get('is_free_tier'))
    else:
        print('/key', k)

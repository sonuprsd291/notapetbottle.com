"""List HFCM snippets and apply approved snippet replacements (guarded by sha1), then fetch live pages."""
import base64, json, os, re, time, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(ROOT + path, data=data, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo', 'Content-Type': 'application/json'})
    for a in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            return {'error': f'{method} {path} -> {e.code}: {e.read()[:500].decode("utf-8","replace")}'}
        except OSError as e:
            print('retry', e); time.sleep(10 * (a + 1))
    return {'error': 'network'}
os.makedirs('out', exist_ok=True)
cfg = json.load(open('hfcm/action.json'))
lst = call('GET', '/napb/v1/hfcm'); json.dump(lst, open(f'out/list-{int(time.time())}.json', 'w'), indent=1)
if 'rows' in lst:
    for r in lst['rows']: print(r['script_id'], r.get('name'), r.get('status'), r.get('display_on'), r.get('s_pages'), r.get('sha1'))
else: print(lst)
log = []
for a in cfg.get('apply', []):
    res = call('POST', '/napb/v1/hfcm', {'id': a['id'], 'snippet': open(a['src'], encoding='utf-8').read(), 'expect_sha1': a['expect_sha1']})
    log.append(res); print(res)
time.sleep(5)
for u in cfg.get('check', []):
    h = urllib.request.urlopen(urllib.request.Request(u + f'?nc={int(time.time())}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8', 'replace')
    slug = u.rstrip('/').split('/')[-1] or 'home'; open(f'out/live-{slug}.html', 'w').write(h)
    blocks = []
    for m in re.finditer(r'<script[^>]*ld\+json[^>]*>(.*?)</script>', h, re.S):
        try: d = json.loads(m.group(1)); blocks.append([n.get('@type') for n in d.get('@graph', [d])])
        except Exception as e: blocks.append(f'INVALID {e}')
    log.append({'url': u, 'status': 'ok', 'ldjson': blocks, 'aggregateRating': 'aggregateRating' in h})
json.dump(log, open('out/result.json', 'w'), indent=1); print(json.dumps(log, indent=1))

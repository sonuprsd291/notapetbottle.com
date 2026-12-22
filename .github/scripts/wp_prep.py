"""Read-only prep dump for the daily optimisation batches (branch claude/project-thread-b2ftvs).
Raw content of the posts/pages in daily/prep-ids.json, the HFCM snippet list, the REST routes for redirects."""
import base64, json, os, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def get(path):
    req = urllib.request.Request(ROOT + path, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo'})
    err = ''
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as r: return json.load(r)
        except urllib.error.HTTPError as e: return {'error': f'{path} -> {e.code}: {e.read()[:300].decode("utf-8", "replace")}'}
        except OSError as e: err = str(e)
    return {'error': f'{path} -> network {err}'}
os.makedirs('out', exist_ok=True)
if 'error' in get('/dbs-seo/v1/status') and 'network' in str(get('/')): raise SystemExit('site unreachable from this runner: rerun')
for kind, pid in json.load(open('daily/prep-ids.json')):
    d = get(f'/wp/v2/{kind}/{pid}?context=edit&_fields=id,slug,link,status,title,content,modified')
    json.dump(d, open(f'out/{kind}-{pid}.json', 'w'), indent=1); print(kind, pid, d.get('modified') or d.get('error'))
h = get('/napb/v1/hfcm'); json.dump(h, open('out/hfcm.json', 'w'), indent=1); print('hfcm', len(h.get('rows', [])) or h)
idx = get('/'); routes = idx.get('routes', {})
json.dump({k: v.get('methods') for k, v in routes.items() if 'redirect' in k.lower() or k.startswith(('/rankmath', '/dbs-seo', '/napb'))}, open('out/routes.json', 'w'), indent=1)

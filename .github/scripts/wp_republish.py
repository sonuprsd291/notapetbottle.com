"""Republish approved draft posts unchanged (owner approved 18 Dec 2026). Also lists trashed posts (read-only)."""
import base64, json, os, time, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json/wp/v2'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def call(m, p, b=None):
    req = urllib.request.Request(ROOT + p, data=json.dumps(b).encode() if b is not None else None, method=m, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {'error': f'{m} {p} -> {e.code}: {e.read()[:300].decode("utf-8","replace")}'}
os.makedirs('out', exist_ok=True); log = {}
for pid in json.load(open('optimise/republish.json')):
    b = call('GET', f'/posts/{pid}?context=edit&_fields=id,status,slug,date,date_gmt,modified')
    if b.get('status') != 'draft': log[pid] = ['skipped', b.get('status'), b.get('error')]; continue
    r = call('POST', f'/posts/{pid}', {'status': 'publish'})
    log[pid] = [b['slug'], b['date'], r.get('error') or [r.get('status'), r.get('date'), r.get('link')]]
time.sleep(5)
for pid, v in log.items():
    if isinstance(v[2], list) and v[2][2]:
        try: v.append(urllib.request.urlopen(urllib.request.Request(v[2][2], headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).status)
        except urllib.error.HTTPError as e: v.append(e.code)
tr = call('GET', '/posts?context=edit&status=trash&per_page=100&_fields=id,slug,title,modified')
log['trash'] = [[t['id'], t['slug'], t['title']['raw'][:70], t['modified']] for t in tr] if isinstance(tr, list) else tr
json.dump(log, open('out/republish-log.json', 'w'), indent=1); print(json.dumps(log, indent=1))

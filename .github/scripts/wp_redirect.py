"""Apply approved page redirects through Rank Math. Per item: back up the page, save a 301, verify it live,
and only then unpublish the old page (draft, reversible) so it leaves the sitemap. Stops before unpublishing if the 301 isn't live."""
import base64, json, os, time, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def call(method, path, body=None):
    req = urllib.request.Request(ROOT + path, data=json.dumps(body).encode() if body is not None else None, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {'error': f'{e.code}: {e.read()[:400].decode("utf-8", "replace")}'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None
def head(u):
    try: r = urllib.request.build_opener(NoRedirect).open(urllib.request.Request(f'{u}?nc={int(time.time())}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60); return r.status, ''
    except urllib.error.HTTPError as e: return e.code, e.headers.get('Location', '')
def live(x):
    c, l = head(x['from']); return c == 301 and l.split('?')[0] == x['to'], [c, l]
os.makedirs('out', exist_ok=True); log = []; bad = 0
for x in json.load(open('daily/redirects.json')):
    b = call('GET', f"/wp/v2/{x['kind']}/{x['id']}?context=edit"); json.dump(b, open(f"out/page-{x['id']}-before-{int(time.time())}.json", 'w'), indent=1)
    e = {'from': x['from'], 'to': x['to']}; log.append(e)
    if b.get('link') != x['from']: e['skip'] = f"page link is {b.get('link') or b.get('error')}"; bad = 1; continue
    ok, _ = live(x)
    if not ok:
        e['save'] = call('POST', '/rankmath/v1/updateRedirection', {'objectID': x['id'], 'objectType': 'post', 'hasRedirect': True, 'redirectionID': '', 'redirectionUrl': x['to'], 'redirectionType': '301'})
        time.sleep(5); ok, e['live'] = live(x)
    if not ok: e['result'] = 'NOT REDIRECTING: page left published'; bad = 1; continue
    r = call('POST', f"/wp/v2/{x['kind']}/{x['id']}", {'status': 'draft'}); e['status'] = r.get('status') or r.get('error')
    time.sleep(5); ok, e['after_draft'] = live(x)
    if not ok: r = call('POST', f"/wp/v2/{x['kind']}/{x['id']}", {'status': 'publish'}); e['result'] = 'redirect lost after unpublishing: page republished'; bad = 1
    else: e['result'] = 'ok'
json.dump(log, open('out/redirects.json', 'w'), indent=1); print(json.dumps(log, indent=1)); raise SystemExit(bad)

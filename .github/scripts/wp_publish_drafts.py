"""Publish existing DRAFT pages by ID (owner approved in the project thread, 17 Dec 2026). Backs up first, checks the live URL."""
import base64, json, os, sys, time, urllib.request, urllib.error
BASE = 'https://notapetbottle.com/wp-json/wp/v2'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-rebuild', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'{method} {path} -> {e.code}: {e.read()[:600].decode("utf-8","replace")}')
os.makedirs('out', exist_ok=True)
res = []
for pid in map(int, sys.argv[1:]):
    before = call('GET', f'/pages/{pid}?context=edit')
    json.dump(before, open(f'out/page-{pid}-before.json', 'w'), indent=1)
    assert before['status'] in ('draft', 'publish'), before['status']
    slug = before['slug']
    after = call('POST', f'/pages/{pid}', {'status': 'publish', 'slug': slug})
    time.sleep(3)
    link = after['link']
    html = urllib.request.urlopen(urllib.request.Request(link + f'?nocache={int(time.time())}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8', 'replace')
    open(f'out/page-{pid}-live.html', 'w').write(html)
    r = {'id': pid, 'status': after['status'], 'link': link, 'live_has_new': 'napb-page' in html, 'h1_count': html.count('<h1'),
         'title': html.split('<title>')[1].split('</title>')[0] if '<title>' in html else None, 'faq_schema': 'FAQPage' in html, 'gform': 'gform_wrapper' in html}
    print(json.dumps(r)); res.append(r)
json.dump(res, open('out/publish-summary.json', 'w'), indent=1)

"""Read-only SEO audit dump: public HTML for audit/urls.txt + raw content of all pages and published posts."""
import base64, json, os, time, urllib.request, urllib.error
SITE = 'https://www.notapetbottle.com'
BASE = 'https://notapetbottle.com/wp-json/wp/v2'
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def get(url, auth=False):
    h = {'User-Agent': UA}
    if auth: h['Authorization'] = AUTH
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=90) as r: return r.read()
os.makedirs('out/html', exist_ok=True); os.makedirs('out/raw', exist_ok=True)
for u in [l.strip() for l in open('audit/urls.txt') if l.strip()]:
    n = u.strip('/').replace('/', '__') or 'home'
    try: open(f'out/html/{n}.html', 'wb').write(get(f'{SITE}{u}?nc={int(time.time())}')); print('ok', u)
    except Exception as e: print('ERR', u, e)
chk = {}
for u in [l.strip() for l in open('audit/check-urls.txt') if l.strip()]:
    try:
        r = urllib.request.urlopen(urllib.request.Request(f'{SITE}{u}', headers={'User-Agent': UA}), timeout=60); chk[u] = [r.status, r.geturl()]
    except urllib.error.HTTPError as e: chk[u] = [e.code, None]
    except Exception as e: chk[u] = [str(e), None]
json.dump(chk, open('out/url-status.json', 'w'), indent=1); print(chk)
idx = []
for kind in ('pages', 'posts'):
    n = 1
    while True:
        try: items = json.loads(get(f'{BASE}/{kind}?context=edit&per_page=100&page={n}&status=publish,draft,future,private,pending&_fields=status,id,slug,link,title,content,excerpt,modified,parent,categories', True))
        except Exception as e: print('stop', kind, n, e); break
        for p in items:
            json.dump(p, open(f"out/raw/{kind[:-1]}-{p['id']}.json", 'w'), indent=1)
            idx.append([kind[:-1], p.get('status'), p['id'], p['slug'], p['link'], p['modified'], len(p['content']['raw'])])
        if len(items) < 100: break
        n += 1
json.dump(idx, open('out/index.json', 'w'), indent=1); print(len(idx), 'items')

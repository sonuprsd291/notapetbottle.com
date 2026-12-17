"""Set SEO titles/descriptions via the dbs-seo-connector plugin and manage menu items (owner approved 17 Dec 2026).
Reads rebuild/buyer-finish.json: {"seo":[{"url","title","meta"}], "menu_add":[{"menu","parent","title","url","object_id","order"}]}"""
import base64, json, os, sys, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(ROOT + path, data=data, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-rebuild', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        return {'error': f'{method} {path} -> {e.code}: {e.read()[:400].decode("utf-8","replace")}'}
cfg = json.load(open('rebuild/buyer-finish.json'))
os.makedirs('out', exist_ok=True); log = {}
for s in cfg.get('seo', []):
    for f in ('title', 'meta'):
        log[f"{s['url']} {f}"] = call('POST', '/dbs-seo/v1/apply', {'url': s['url'], 'field': f, 'value': s[f]})
for m in cfg.get('menu_add', []):
    exist = call('GET', f"/wp/v2/menu-items?menus={m['menu']}&per_page=100&context=edit")
    if isinstance(exist, list) and any(int(i.get('object_id') or 0) == m['object_id'] for i in exist):
        log[f"menu {m['title']}"] = 'already there'; continue
    body = {'title': m['title'], 'menus': m['menu'], 'parent': m.get('parent', 0), 'type': 'post_type', 'object': 'page', 'object_id': m['object_id'], 'status': 'publish', 'menu_order': m.get('order', 0)}
    r = call('POST', '/wp/v2/menu-items', body); log[f"menu {m['title']}"] = {k: r.get(k) for k in ('id', 'url', 'parent', 'menu_order', 'error')} if isinstance(r, dict) else r
# report menus
menus = call('GET', '/wp/v2/menus?context=edit&per_page=50')
log['menus'] = [{k: x.get(k) for k in ('id', 'name', 'locations')} for x in menus] if isinstance(menus, list) else menus
for mm in (menus if isinstance(menus, list) else []):
    items = call('GET', f"/wp/v2/menu-items?menus={mm['id']}&per_page=100&context=edit")
    log[f"items {mm['id']}"] = [[i['id'], i['parent'], i['menu_order'], i['title'].get('rendered') if isinstance(i['title'], dict) else i['title'], i['url']] for i in items] if isinstance(items, list) else items
json.dump(log, open('out/finish.json', 'w'), indent=1); print(json.dumps(log, indent=1)[:6000])

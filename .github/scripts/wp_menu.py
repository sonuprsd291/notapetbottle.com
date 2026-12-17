"""Restructure Main Menu (id 21) into Solutions / Our Products dropdowns (owner approved 17 Dec 2026). Writes before/after to out/."""
import base64, json, os, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json/wp/v2'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def call(m, p, b=None):
    req = urllib.request.Request(ROOT + p, data=json.dumps(b).encode() if b is not None else None, method=m, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {'error': f'{m} {p} -> {e.code}: {e.read()[:300].decode("utf-8","replace")}'}
os.makedirs('out', exist_ok=True); log = {}
def items(): return call('GET', '/menu-items?menus=21&per_page=100&context=edit')
before = items(); json.dump(before, open('out/menu-before.json', 'w'), indent=1)
have = {i['id'] for i in before}; assert {62, 65, 3525, 3526, 3527, 3528, 64, 1623, 1815, 3017} <= have, have
def add(title, obj, parent, order):
    ex = [i for i in items() if int(i.get('object_id') or 0) == obj and i['parent'] == parent]
    if ex: return ex[0]['id']
    r = call('POST', '/menu-items', {'title': title, 'menus': 21, 'parent': parent, 'type': 'post_type', 'object': 'page', 'object_id': obj, 'status': 'publish', 'menu_order': order})
    log[f'add {title}'] = r.get('error') or r['id']; return r.get('id')
def upd(i, **b): r = call('POST', f'/menu-items/{i}', b); log[f'upd {i}'] = r.get('error') or 'ok'
# fix-up: the Solutions parent reused item 3525; rename it and add White-Label Water as its first child
upd(3525, title='Solutions', parent=0, menu_order=2)
r = call('POST', '/menu-items', {'title': 'White-Label Water', 'menus': 21, 'parent': 3525, 'type': 'post_type', 'object': 'page', 'object_id': 3510, 'status': 'publish', 'menu_order': 1})
log['add White-Label child'] = r.get('error') or r['id']
upd(3526, menu_order=2); upd(3527, menu_order=3); upd(3528, menu_order=4)
after = items(); json.dump(after, open('out/menu-after.json', 'w'), indent=1)
log['after'] = [[i['id'], i['parent'], i['menu_order'], i['title'].get('raw') if isinstance(i['title'], dict) else i['title']] for i in after]
json.dump(log, open('out/menu-log.json', 'w'), indent=1); print(json.dumps(log, indent=1))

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
sol = add('Solutions', 3510, 0, 2)
upd(62, menu_order=1, parent=0)
upd(3525, parent=sol, menu_order=1, title='White-Label Water')
upd(3526, parent=sol, menu_order=2, title='Hotels & Restaurants')
upd(3527, parent=sol, menu_order=3, title='Weddings & Events')
upd(3528, parent=sol, menu_order=4, title='Corporate Offices')
upd(65, menu_order=3, parent=0)
add('Packaged Drinking Water', 1676, 65, 1)
add('Natural Mineral Water', 1678, 65, 2)
add('PLA Bottles', 1644, 65, 3)
upd(64, parent=65, menu_order=4, title='NPB-PLA Material')
upd(1623, menu_order=4, parent=0); upd(1815, menu_order=5, parent=0); upd(3017, menu_order=6, parent=0)
after = items(); json.dump(after, open('out/menu-after.json', 'w'), indent=1)
log['after'] = [[i['id'], i['parent'], i['menu_order'], i['title'].get('raw') if isinstance(i['title'], dict) else i['title']] for i in after]
json.dump(log, open('out/menu-log.json', 'w'), indent=1); print(json.dumps(log, indent=1))

"""Remove ACF Pro (unused) and WPCode (installed by attacker on 13 Dec). Approved by owner 18 Dec.
Safety: check usage first; deactivate; test key pages; reactivate automatically if anything breaks; only then delete."""
import base64, json, os, re, sys, urllib.request, urllib.error
BASE = 'https://www.notapetbottle.com/wp-json'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-audit', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=90) as x: return x.status, json.load(x)
    except urllib.error.HTTPError as e: return e.code, e.read()[:300].decode('utf-8', 'replace')
    except Exception as e: return 0, str(e)
def page(path):
    try:
        r = urllib.request.Request('https://www.notapetbottle.com' + path + ('&' if '?' in path else '?') + 'nc=' + str(os.getpid()), headers={'User-Agent': 'Mozilla/5.0'})
        x = urllib.request.urlopen(r, timeout=60); t = x.read().decode('utf-8', 'replace')
        bad = bool(re.search(r'critical error|Fatal error|Parse error|Warning</b>:', t))
        return x.status, bad, len(t), bool(re.search(r'gform_wrapper', t))
    except urllib.error.HTTPError as e: return e.code, True, 0, False
    except Exception as e: return 0, True, 0, False
PAGES = ['/', '/contact/', '/our-products/', '/pla-bottles-in-india/', '/white-label-water/', '/what-does-pla-stand-for-polylactic-acid-explained/', '/blog/']
TARGETS = {'acf': 'advanced-custom-fields-pro/acf', 'wpcode': 'insert-headers-and-footers/ihaf'}
out = {}
# usage check: shortcodes/blocks in any content
uses = {'acf': [], 'wpcode': []}
for kind in ('pages', 'posts'):
    n = 1
    while True:
        s, data = req('GET', f'/wp/v2/{kind}?context=edit&status=publish,draft,private&per_page=50&page={n}&_fields=id,slug,content')
        if not isinstance(data, list) or not data: break
        for p in data:
            c = p['content'].get('raw', '')
            if re.search(r'\[acf[ \]]|wp:acf/', c): uses['acf'].append(p['slug'])
            if re.search(r'\[wpcode|wp:wpcode', c): uses['wpcode'].append(p['slug'])
        if len(data) < 50: break
        n += 1
out['uses'] = uses
before = {p: page(p) for p in PAGES}
out['before'] = before
todo = [k for k in TARGETS if not uses[k]]
out['skipped_in_use'] = [k for k in TARGETS if uses[k]]
for k in todo:
    out[f'{k}_deactivate'] = req('PUT', f'/wp/v2/plugins/{TARGETS[k]}', {'status': 'inactive'})[0]
after = {p: page(p) for p in PAGES}
out['after'] = after
broken = [p for p in PAGES if before[p][0] == 200 and (after[p][0] != 200 or after[p][1] or (before[p][3] and not after[p][3]))]
out['broken'] = broken
if broken:
    for k in todo: out[f'{k}_reactivate'] = req('PUT', f'/wp/v2/plugins/{TARGETS[k]}', {'status': 'active'})[0]
    print(json.dumps(out, indent=1, default=str)); sys.exit('Rolled back: pages broke after deactivation')
for k in todo:
    s, b = req('DELETE', f'/wp/v2/plugins/{TARGETS[k]}')
    out[f'{k}_delete'] = [s, 'deleted' if s == 200 else b]
out['final'] = {p: page(p) for p in PAGES}
s, pl = req('GET', '/wp/v2/plugins?context=edit')
out['plugins'] = [(p['plugin'], p['status']) for p in pl] if isinstance(pl, list) else pl
print(json.dumps(out, indent=1, default=str))

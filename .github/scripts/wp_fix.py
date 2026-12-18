"""16-18 Dec security fixes (approved by owner 18 Dec): remove WP File Manager; read-only checks of WPCode, Gravity Forms, ACF usage."""
import base64, json, os, re, sys, urllib.request, urllib.error
BASE = 'https://www.notapetbottle.com/wp-json'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def req(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-audit', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=90) as x:
            return x.status, json.load(x)
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:400].decode('utf-8', 'replace')
    except Exception as e:
        return 0, str(e)
def home():
    try:
        r = urllib.request.Request('https://www.notapetbottle.com/?x=1', headers={'User-Agent': 'Mozilla/5.0'})
        return urllib.request.urlopen(r, timeout=60).status
    except urllib.error.HTTPError as e:
        return e.code
out = {}
out['home_before'] = home()
# 1. WP File Manager: deactivate then delete
if os.environ.get('DO_WPFM') == '1':
    out['wpfm_deactivate'] = req('PUT', '/wp/v2/plugins/wp-file-manager/file_folder_manager', {'status': 'inactive'})[0]
    s, b = req('DELETE', '/wp/v2/plugins/wp-file-manager/file_folder_manager')
    out['wpfm_delete'] = [s, b if s != 200 else 'deleted']
# 2. WPCode snippets (read-only)
s, types = req('GET', '/wp/v2/types')
out['rest_types'] = sorted(types.keys()) if isinstance(types, dict) else types
for ep in ['/wp/v2/wpcode?context=edit&per_page=100&status=publish,draft,private', '/wpcode/v1/snippets', '/wp/v2/hfcm']:
    out['try ' + ep] = req('GET', ep)
# 3. Gravity Forms + ACF usage (read-only)
gf_hits, acf_hits = [], []
for kind in ('pages', 'posts'):
    page = 1
    while True:
        s, data = req('GET', f'/wp/v2/{kind}?context=edit&status=publish,draft,private&per_page=50&page={page}&_fields=id,slug,status,content,acf,meta')
        if not isinstance(data, list) or not data: break
        for p in data:
            c = p['content'].get('raw', '')
            if re.search(r'gravityform|gform|wp:gravityforms', c, re.I): gf_hits.append((kind, p['id'], p['slug'], p['status']))
            a = p.get('acf')
            if a and any(v not in (None, '', [], False) for v in (a.values() if isinstance(a, dict) else [])): acf_hits.append((kind, p['id'], p['slug'], list(a.keys())[:10]))
            if re.search(r'\[acf |wp:acf/', c): acf_hits.append((kind, p['id'], p['slug'], 'acf shortcode/block'))
        if len(data) < 50: break
        page += 1
out['gf_used_in_content'] = gf_hits
out['acf_used'] = acf_hits
out['gf_forms'] = req('GET', '/gf/v2/forms')
s, h = 0, ''
try:
    r = urllib.request.Request('https://www.notapetbottle.com/?x=2', headers={'User-Agent': 'Mozilla/5.0'})
    h = urllib.request.urlopen(r, timeout=60).read().decode('utf-8', 'replace')
except Exception as e: h = str(e)
out['home_has_gform'] = bool(re.search(r'gform_wrapper|gform_\d', h))
out['home_has_dbs_form'] = bool(re.search(r'dbs-easy-form|dbs_easy|dbsef', h, re.I))
for name in ['contact', 'our-products']:
    try:
        r = urllib.request.Request(f'https://www.notapetbottle.com/{name}/', headers={'User-Agent': 'Mozilla/5.0'})
        t = urllib.request.urlopen(r, timeout=60).read().decode('utf-8', 'replace')
        out[f'{name}_gform'] = bool(re.search(r'gform_wrapper', t)); out[f'{name}_dbsform'] = bool(re.search(r'dbs-easy-form|dbs_easy|dbsef', t, re.I))
    except Exception as e: out[f'{name}_err'] = str(e)
out['home_after'] = home()
s, pl = req('GET', '/wp/v2/plugins?context=edit')
out['plugins'] = [(p['plugin'], p['status']) for p in pl] if isinstance(pl, list) else pl
print(json.dumps(out, indent=1, default=str)[:12000])

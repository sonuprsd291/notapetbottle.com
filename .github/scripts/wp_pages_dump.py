"""Read-only: dump pages (context=edit, incl. Elementor data) to out/pages/<id>.json"""
import base64, json, os, urllib.request
BASE = 'https://notapetbottle.com/wp-json/wp/v2'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def get(p):
    r = urllib.request.Request(BASE + p, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-audit'})
    with urllib.request.urlopen(r, timeout=90) as x: return json.load(x)
os.makedirs('out/pages', exist_ok=True)
pages = get('/pages?context=edit&per_page=100&status=publish,draft,private')
idx = []
for p in pages:
    json.dump(p, open(f"out/pages/{p['id']}.json", 'w'), indent=1)
    m = p.get('meta') or {}
    idx.append([p['id'], p['slug'], p['status'], m.get('_elementor_edit_mode'), len(m.get('_elementor_data') or ''), len(p['content']['raw']), p.get('parent'), p.get('template')])
json.dump(idx, open('out/index.json', 'w'), indent=1)
for r in idx: print(r)

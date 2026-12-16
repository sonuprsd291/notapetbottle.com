"""Read-only: list Elementor templates (header/footer/popup) with revisions and rendered HTML."""
import base64, json, os, sys, urllib.request, urllib.error
BASE = 'https://notapetbottle.com/wp-json'
U, P = os.environ['WPU'], os.environ['WPP']
AUTH = 'Basic ' + base64.b64encode(f'{U}:{P}'.encode()).decode()
def get(path):
    req = urllib.request.Request(BASE + path, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-audit'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {'error': e.code, 'body': e.read()[:300].decode('utf-8', 'replace')}
os.makedirs('out/tpl', exist_ok=True)
types = get('/wp/v2/types')
json.dump({k: v.get('rest_base') for k, v in types.items()} if isinstance(types, dict) else types, open('out/types.json', 'w'), indent=1)
summary = []
for base, st in [(b, s_) for b in ['elementor_library', 'wcf-addons-template', 'e-floating-buttons'] for s_ in ['publish', 'draft', 'private', 'trash']]:
    items = get(f'/wp/v2/{base}?context=edit&per_page=100&status={st}')
    if not isinstance(items, list):
        summary.append({'base': base, 'status': st, 'error': items}); continue
    for t in items:
        tid = t['id']
        revs = get(f'/wp/v2/{base}/{tid}/revisions?context=edit&per_page=100&_fields=id,date,modified')
        row = {'base': base, 'link': t.get('link'), 'id': tid, 'status': t['status'], 'title': (t.get('title') or {}).get('raw'), 'slug': t['slug'], 'date': t['date'], 'modified': t['modified'],
               'type_terms': t.get('elementor_library_type'), 'meta': t.get('meta'), 'template': t.get('template'),
               'keys': sorted(t.keys()),
               'revisions': [(r['id'], r['date']) for r in revs] if isinstance(revs, list) else revs}
        summary.append(row)
        json.dump(t, open(f'out/tpl/{base}-{tid}.json', 'w'), indent=1, default=str)
terms = get('/wp/v2/elementor_library_type?per_page=100')
json.dump({'templates': summary, 'type_terms': terms}, open('out/templates.json', 'w'), indent=1, default=str)
print(json.dumps(summary, indent=1, default=str)[:6000])

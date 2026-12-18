"""Deactivate (or reactivate) the Elementor plugin family via the WP REST API, then health-check
the live site; on failure, reactivate everything that was switched off.
Usage: wp_plugins.py deactivate|activate"""
import base64, json, os, sys, time, urllib.request, urllib.error
BASE = 'https://notapetbottle.com/wp-json/wp/v2'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
UA = 'Mozilla/5.0 site-rebuild'
def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={'Authorization': AUTH, 'User-Agent': UA, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
ORDER = ['marquee-addons-for-elementor', 'animation-addons-for-elementor-pro', 'animation-addons-for-elementor', 'elementor-pro', 'unlimited-elements-for-elementor-premium', 'elementor']
mode = sys.argv[1]
if mode == 'status':
    targets_only = True
os.makedirs('out', exist_ok=True)
plugins = call('GET', '/plugins?context=edit')
json.dump([{k: p.get(k) for k in ('plugin', 'name', 'status', 'version')} for p in plugins], open('out/plugins-before.json', 'w'), indent=1)
by_dir = {p['plugin'].split('/')[0]: p for p in plugins}
targets = [] if mode == 'status' else [by_dir[d] for d in (ORDER if mode == 'deactivate' else reversed(ORDER)) if d in by_dir]
for d in ORDER:
    if d in by_dir: print('STATUS', d, by_dir[d]['status'])
want = 'inactive' if mode == 'deactivate' else 'active'
changed = []
for p in targets:
    print(p['plugin'], p['status'], '->', want)
    if p['status'] == want: continue
    try:
        r = call('POST', '/plugins/' + p['plugin'], {'status': want})
    except urllib.error.HTTPError as e:
        print('  POST error', e.code, e.read()[:300])
        time.sleep(3)
        r = next((x for x in call('GET', '/plugins?context=edit') if x['plugin'] == p['plugin']), {})
    print('  now', r.get('status')); changed.append(p['plugin'])
    if r.get('status') != want:
        print('REFUSED - undoing'); break
def page(u):
    req = urllib.request.Request('https://www.notapetbottle.com' + u + ('&' if '?' in u else '?') + 'nocache=' + str(int(time.time())), headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e: return e.code, ''
time.sleep(5)
ok = True; report = {}
for u in ['/', '/our-products/', '/material/', '/impact/', '/contact/', '/pla-bottles-in-india/', '/what-is-pla/', '/alternatives-to-plastic-water-bottles/', '/guide/', '/category/guide/', '/privacy-policy/']:
    code, html = page(u)
    checks = {'code': code, 'header': 'data-elementor-type="header"' in html, 'footer': 'data-elementor-type="footer"' in html,
              'napb_css': 'napb-theme.css' in html, 'fatal': 'critical error' in html.lower()}
    if u == '/alternatives-to-plastic-water-bottles/': checks['single'] = 'elementor-location-single' in html
    if u == '/guide/': checks['archive'] = html.count('<article') >= 1
    report[u] = checks; print(u, checks)
    if code != 200 or checks['fatal'] or not checks['header'] or not checks['footer'] or checks.get('single') is False or checks.get('archive') is False: ok = False
json.dump({'mode': mode, 'changed': changed, 'ok': ok, 'report': report}, open('out/plugins-result.json', 'w'), indent=1)
if not ok and mode == 'deactivate':
    print('HEALTH CHECK FAILED - reactivating')
    for pl in reversed(changed): print(pl, call('POST', '/plugins/' + pl, {'status': 'active'}).get('status'))
    sys.exit(1)
print('OK')

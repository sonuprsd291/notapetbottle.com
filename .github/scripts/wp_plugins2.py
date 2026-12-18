"""Elementor-family deactivation in phases (owner approved 17-18 Dec 2026).
phase1: deactivate marquee, animation addons pro+free, elementor-pro, then try Unlimited Elements.
        Writes out/state.json; if Unlimited stays active, sets needs_ftp=true (workflow renames its folder).
phase2: deactivate elementor, health-check the live site. Exit 1 if unhealthy.
rollback: reactivate everything phase1/phase2 changed (folder rename is undone by the workflow first).
status: print plugin states + health check, change nothing."""
import base64, json, os, sys, time, urllib.request, urllib.error
BASE = 'https://notapetbottle.com/wp-json/wp/v2'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
UA = 'Mozilla/5.0 site-rebuild'
UE = 'unlimited-elements-for-elementor-premium'
def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={'Authorization': AUTH, 'User-Agent': UA, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
def plugins():
    return {p['plugin'].split('/')[0]: p for p in call('GET', '/plugins?context=edit')}
def set_status(path, want):
    try:
        r = call('POST', '/plugins/' + path, {'status': want}); st = r.get('status')
    except urllib.error.HTTPError as e:
        print('  POST', path, 'HTTP', e.code, e.read()[:300]); time.sleep(3)
        st = next((p['status'] for p in plugins().values() if p['plugin'] == path), 'missing')
    print(' ', path, '->', st); return st
def page(u):
    req = urllib.request.Request('https://www.notapetbottle.com' + u + '?nocache=' + str(int(time.time())), headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e: return e.code, ''
def health():
    ok = True; rep = {}
    for u in ['/', '/our-products/', '/material/', '/impact/', '/contact/', '/pla-bottles-in-india/', '/what-is-pla/', '/sustainable-water-bottle-in-india/',
              '/alternatives-to-plastic-water-bottles/', '/what-is-pla-used-for/', '/guide/', '/category/guide/', '/privacy-policy/']:
        code, h = page(u)
        c = {'code': code, 'header': 'data-elementor-type="header"' in h, 'footer': 'data-elementor-type="footer"' in h,
             'popup': 'id="napb-lead"' in h, 'gform': 'gform_wrapper_1' in h, 'fatal': 'critical error' in h.lower(),
             'elementor_frontend_js': 'elementor/assets/js/frontend' in h}
        if u.startswith('/alternatives') or u.startswith('/what-is-pla-used'): c['single'] = 'elementor-location-single' in h and '<h1' in h
        if u == '/guide/': c['archive'] = '<article' in h
        bad = code != 200 or c['fatal'] or not c['header'] or not c['footer'] or c.get('single') is False or c.get('archive') is False
        rep[u] = c; print(u, c, 'BAD' if bad else ''); ok = ok and not bad
    return ok, rep
mode = sys.argv[1]; os.makedirs('out', exist_ok=True)
st = json.load(open('out/state.json')) if os.path.exists('out/state.json') else {'changed': []}
pl = plugins()
for d in ['marquee-addons-for-elementor', 'animation-addons-for-elementor-pro', 'animation-addons-for-elementor', 'elementor-pro', UE, 'elementor']:
    if d in pl: print('BEFORE', d, pl[d]['plugin'], pl[d]['status'])
if mode == 'phase1':
    json.dump([{k: p.get(k) for k in ('plugin', 'status', 'version')} for p in pl.values()], open('out/plugins-before.json', 'w'), indent=1)
    for d in ['marquee-addons-for-elementor', 'animation-addons-for-elementor-pro', 'animation-addons-for-elementor', 'elementor-pro']:
        if d in pl and pl[d]['status'] == 'active':
            if set_status(pl[d]['plugin'], 'inactive') == 'inactive': st['changed'].append(pl[d]['plugin'])
            else: print('REFUSED', d); st['abort'] = True; break
    st['ue_path'] = pl[UE]['plugin'] if UE in pl else None
    st['needs_ftp'] = False
    if not st.get('abort') and UE in pl and pl[UE]['status'] == 'active':
        if set_status(pl[UE]['plugin'], 'inactive') == 'inactive': st['changed'].append(pl[UE]['plugin'])
        else: st['needs_ftp'] = True
elif mode == 'phase2':
    if 'elementor' in pl and pl['elementor']['status'] == 'active':
        if set_status(pl['elementor']['plugin'], 'inactive') == 'inactive': st['changed'].append(pl['elementor']['plugin'])
        else: print('ELEMENTOR STILL ACTIVE (site works on the mu-plugin since Pro is off)'); st['elementor_left_active'] = True
    time.sleep(5)
    ok, rep = health(); st['ok'] = ok; st['report'] = rep
    json.dump(st, open('out/state.json', 'w'), indent=1)
    if not ok: sys.exit(1)
elif mode == 'rollback':
    for path in reversed(st['changed']): set_status(path, 'active')
    time.sleep(5); ok, rep = health(); st['rollback_ok'] = ok
elif mode == 'status':
    ok, rep = health()
json.dump(st, open('out/state.json', 'w'), indent=1)
if mode == 'phase1' and st.get('abort'): sys.exit(1)

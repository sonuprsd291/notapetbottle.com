"""Read-only WordPress access check (no writes)."""
import base64, json, os, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json'
u, p = os.environ.get('WPU', ''), os.environ.get('WPP', '')
AUTH = 'Basic ' + base64.b64encode(f"{u}:{p}".encode()).decode()
def call(path, auth=True):
    h = {'User-Agent': 'Mozilla/5.0 access-check'}
    if auth: h['Authorization'] = AUTH
    try:
        with urllib.request.urlopen(urllib.request.Request(ROOT + path, headers=h), timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300].decode('utf-8', 'replace')
    except Exception as e:
        return 0, str(e)
log = {'secrets_present': {'user': bool(u), 'password': bool(p)}}
s, idx = call('/', auth=False); log['rest_index'] = s
log['namespaces'] = idx.get('namespaces') if isinstance(idx, dict) else idx
s, me = call('/wp/v2/users/me?context=edit')
log['me'] = (s, {k: me.get(k) for k in ('id', 'username', 'name', 'roles')} if isinstance(me, dict) else me)
if isinstance(me, dict):
    caps = me.get('capabilities') or {}
    log['key_caps'] = {c: bool(caps.get(c)) for c in ('manage_options', 'activate_plugins', 'edit_pages', 'publish_posts', 'edit_theme_options', 'list_users', 'install_plugins')}
s, users = call('/wp/v2/users?context=edit&per_page=100')
log['users'] = (s, [{k: x.get(k) for k in ('id', 'username', 'roles', 'registered_date')} for x in users] if isinstance(users, list) else users)
s, pl = call('/wp/v2/plugins?per_page=100')
log['plugins'] = (s, [[x.get('plugin'), x.get('status'), x.get('version')] for x in pl] if isinstance(pl, list) else pl)
s, pg = call('/wp/v2/pages?per_page=1&context=edit'); log['pages_edit'] = s
s, pd = call('/wp/v2/posts?per_page=5&status=publish&orderby=date&_fields=id,date,title,author'); log['latest_posts'] = (s, pd)
os.makedirs('out', exist_ok=True); json.dump(log, open('out/access.json', 'w'), indent=1); print(json.dumps(log, indent=1)[:8000])

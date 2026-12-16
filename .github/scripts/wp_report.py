"""Read-only WordPress REST report: users, plugins, and spam-post candidates."""
import base64, csv, json, os, re, sys, urllib.request, urllib.error
BASE = 'https://notapetbottle.com/wp-json'
U, P = os.environ.get('WPU', ''), os.environ.get('WPP', '')
if not U or not P:
    sys.exit('No WP user/app-password secret found (tried WP_USER/WP_USERNAME/WP_ADMIN_USER and WP_APP_PASSWORD/WP_PASSWORD/WP_ADMIN_PASSWORD).')
AUTH = 'Basic ' + base64.b64encode(f'{U}:{P}'.encode()).decode()
def get(path):
    req = urllib.request.Request(BASE + path, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-audit'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r), r.headers
    except urllib.error.HTTPError as e:
        return {'error': e.code, 'body': e.read()[:300].decode('utf-8', 'replace')}, {}
os.makedirs('out', exist_ok=True)
me, _ = get('/wp/v2/users/me?context=edit')
print('AUTH as:', me.get('username') if isinstance(me, dict) else me, me.get('roles') if isinstance(me, dict) else '')
users, _ = get('/wp/v2/users?context=edit&per_page=100&roles=administrator,editor,author,contributor,subscriber,shop_manager')
if isinstance(users, dict):
    users, _ = get('/wp/v2/users?context=edit&per_page=100')
with open('out/users.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'username', 'name', 'email', 'roles', 'registered'])
    for u in (users if isinstance(users, list) else []):
        w.writerow([u['id'], u.get('username'), u.get('name'), u.get('email'), '|'.join(u.get('roles', [])), u.get('registered_date')])
print(open('out/users.csv').read())
plugins, _ = get('/wp/v2/plugins?context=edit')
with open('out/plugins.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['plugin', 'name', 'status', 'version', 'author'])
    for p in (plugins if isinstance(plugins, list) else []):
        w.writerow([p['plugin'], p['name'], p['status'], p['version'], re.sub('<[^>]+>', '', p.get('author', ''))])
print(open('out/plugins.csv').read())
SPAM = re.compile(r'casino|slot|gacor|togel|judi|poker|betting|\bbet\b|jackpot|roulette|blackjack|bonus|gambl|sportsbook|1win|mostbet|pin-?up|aviator|crypto casino|bookmaker|vavada|wager', re.I)
rows, page = [], 1
for status in ['publish', 'future', 'draft', 'pending', 'private']:
    page = 1
    while True:
        data, h = get(f'/wp/v2/posts?context=edit&status={status}&per_page=100&page={page}&_fields=id,date,modified,status,author,slug,link,title,content,sticky,categories')
        if not isinstance(data, list) or not data: break
        for p in data:
            t = p['title']['raw'] if isinstance(p['title'], dict) else p['title']
            c = p['content'].get('raw', '') if isinstance(p['content'], dict) else ''
            hits = sorted(set(m.lower() for m in SPAM.findall(t + ' ' + c[:20000])))
            rows.append([p['id'], p['date'], p['status'], p['author'], p['sticky'], p['slug'], p['link'], t, len(c), ' '.join(hits[:8])])
        if page >= int(h.get('X-WP-TotalPages', 1)): break
        page += 1
with open('out/posts.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'date', 'status', 'author', 'sticky', 'slug', 'link', 'title', 'content_len', 'spam_words'])
    for r in sorted(rows, key=lambda r: r[1]): w.writerow(r)
spam = [r for r in rows if r[9]]
print(f'posts: {len(rows)}  with gambling words: {len(spam)}')
pages, _ = get('/wp/v2/pages?context=edit&per_page=100&status=publish,draft,private&_fields=id,date,modified,status,author,slug,title')
with open('out/pages.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['id', 'date', 'modified', 'status', 'author', 'slug', 'title'])
    for p in (pages if isinstance(pages, list) else []):
        w.writerow([p['id'], p['date'], p['modified'], p['status'], p['author'], p['slug'], p['title'].get('raw', '')])
settings, _ = get('/wp/v2/settings')
json.dump({k: settings.get(k) for k in ['title', 'url', 'email', 'default_category', 'posts_per_page']} if isinstance(settings, dict) else settings, open('out/settings.json', 'w'), indent=1)

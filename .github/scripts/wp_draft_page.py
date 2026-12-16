"""Create or update a DRAFT WordPress page from a block-markup file. Never publishes, never touches existing pages."""
import base64, json, os, sys, urllib.request, urllib.error
BASE = 'https://notapetbottle.com/wp-json/wp/v2'
U, P = os.environ.get('WPU', ''), os.environ.get('WPP', '')
if not U or not P: sys.exit('No WP credentials secret found')
AUTH = 'Basic ' + base64.b64encode(f'{U}:{P}'.encode()).decode()
def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-rebuild', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'{method} {path} -> {e.code}: {e.read()[:500].decode("utf-8","replace")}')
src, slug, title = sys.argv[1], sys.argv[2], sys.argv[3]
content = open(src, encoding='utf-8').read()
found = call('GET', f'/pages?context=edit&status=draft&slug={slug}&_fields=id,status,slug')
body = {'title': title, 'content': content, 'status': 'draft', 'slug': slug, 'template': ''}
if found:
    pid = found[0]['id']; assert found[0]['status'] == 'draft'
    res = call('POST', f'/pages/{pid}', body)
else:
    res = call('POST', '/pages', body); pid = res['id']
chk = call('GET', f'/pages/{pid}?context=edit&_fields=id,status,slug,link,content,meta')
raw, rendered = chk['content']['raw'], chk['content']['rendered']
os.makedirs('out', exist_ok=True)
summary = {'id': pid, 'status': chk['status'], 'slug': chk['slug'], 'preview': f'https://www.notapetbottle.com/?page_id={pid}&preview=true',
           'edit': f'https://www.notapetbottle.com/wp-admin/post.php?post={pid}&action=edit',
           'raw_len': len(raw), 'sent_len': len(content), 'style_kept': '<style>' in raw, 'rendered_len': len(rendered),
           'gform_rendered': 'gform_wrapper' in rendered}
assert summary['status'] == 'draft'
json.dump(summary, open('out/summary.json', 'w'), indent=1)
open('out/rendered.html', 'w').write(rendered)
print(json.dumps(summary, indent=1))

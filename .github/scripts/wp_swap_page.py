"""Swap a rebuilt block page into an existing page ID. Backs up the full page first.
Usage: wp_swap_page.py <page_id> <content_file> <draft_id_to_trash>"""
import base64, json, os, sys, urllib.request, urllib.error, time
BASE = 'https://notapetbottle.com/wp-json/wp/v2'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def call(method, path, body=None, ok_fail=False):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-rebuild', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        msg = f'{method} {path} -> {e.code}: {e.read()[:600].decode("utf-8","replace")}'
        if ok_fail: return {'error': msg}
        sys.exit(msg)
pid, src, draft = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
os.makedirs('out', exist_ok=True)
before = call('GET', f'/pages/{pid}?context=edit')
json.dump(before, open(f'out/page-{pid}-before.json', 'w'), indent=1)
print('backup saved; edit_mode was', (before.get('meta') or {}).get('_elementor_edit_mode'))
content = open(src, encoding='utf-8').read()
res = call('POST', f'/pages/{pid}', {'content': content, 'meta': {'_elementor_edit_mode': ''}}, ok_fail=True)
if 'error' in res:
    print('meta write refused, retrying content only:', res['error'])
    res = call('POST', f'/pages/{pid}', {'content': content})
after = call('GET', f'/pages/{pid}?context=edit&_fields=id,status,link,meta,content')
em = (after.get('meta') or {}).get('_elementor_edit_mode')
print('status', after['status'], 'edit_mode now', repr(em), 'raw_len', len(after['content']['raw']))
if draft:
    tr = call('DELETE', f'/pages/{draft}', ok_fail=True)
    print('draft trashed:', tr.get('status') if isinstance(tr, dict) else tr)
time.sleep(5)
req = urllib.request.Request(after['link'] + f'?nocache={int(time.time())}', headers={'User-Agent': 'Mozilla/5.0'})
html = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace')
open(f'out/page-{pid}-live.html', 'w').write(html)
summary = {'id': pid, 'link': after['link'], 'edit_mode': em, 'live_has_new': ('napb-page' in html or 'napb-el' in html), 'live_has_elementor_page': f'data-elementor-id="{pid}"' in html,
           'rank_math_title': '<title>' + html.split('<title>')[1].split('</title>')[0] if '<title>' in html else None, 'h1_count': html.count('<h1'), 'html_len': len(html), 'has_napb_el': 'napb-el' in html}
json.dump(summary, open(f'out/summary-{pid}.json', 'w'), indent=1); print(json.dumps(summary, indent=1))

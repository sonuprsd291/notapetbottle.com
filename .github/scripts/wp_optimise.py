"""Apply an approved page optimisation: backup, guard on modified time, write content, set SEO title/meta, fetch live."""
import base64, json, os, sys, time, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(ROOT + path, data=data, method=method, headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        return {'error': f'{method} {path} -> {e.code}: {e.read()[:500].decode("utf-8","replace")}'}
def picture(path, alt):
    """Media id for a picture in the repo; uploads it once and finds it by its file name after that."""
    name = os.path.basename(path)
    for m in call('GET', f"/wp/v2/media?search={name.rsplit('.', 1)[0]}&per_page=50&_fields=id,source_url"):
        if m['source_url'].split('/')[-1] == name: return m['id']
    req = urllib.request.Request(ROOT + '/wp/v2/media', data=open(path, 'rb').read(), method='POST', headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo',
        'Content-Type': 'image/webp', 'Content-Disposition': f'attachment; filename="{name}"'})
    with urllib.request.urlopen(req, timeout=90) as r: mid = json.load(r)['id']
    call('POST', f'/wp/v2/media/{mid}', {'alt_text': alt, 'title': alt}); return mid
def run(cfg):
    pid = cfg['page_id']; kind = cfg.get('kind', 'pages'); log = {}
    os.makedirs('out', exist_ok=True)
    before = call('GET', f'/wp/v2/{kind}/{pid}?context=edit')
    json.dump(before, open(f'out/page-{pid}-before-{int(time.time())}.json', 'w'), indent=1)
    if cfg.get('src'):
        if before.get('modified') != cfg['expect_modified']: print(f"SKIP {pid}: page changed since review: {before.get('modified')}"); return
        body = {'content': open(cfg['src'], encoding='utf-8').read()}
        if cfg.get('post_title'): body['title'] = cfg['post_title']
        if cfg.get('image_file'): body['featured_media'] = picture(cfg['image_file'], cfg['image_alt'])
        r = call('POST', f'/wp/v2/{kind}/{pid}', body)
        log['content'] = r.get('error') or {'modified': r.get('modified'), 'raw_len': len(r['content']['raw'])} 
    if cfg.get('replace'):
        raw = before['content']['raw']
        for a, b in cfg['replace']:
            if raw.count(a) != 1: print(f"SKIP {pid}: replace text found {raw.count(a)} times: {a[:60]}"); return
            raw = raw.replace(a, b)
        r = call('POST', f'/wp/v2/{kind}/{pid}', {'content': raw})
        log['replace'] = r.get('error') or {'modified': r.get('modified'), 'raw_len': len(r['content']['raw'])}
    for f in ('title', 'meta'):
        if cfg.get(f): log[f] = call('POST', '/dbs-seo/v1/apply', {'url': cfg['url'], 'field': f, 'value': cfg[f]})
    time.sleep(5)
    html = urllib.request.urlopen(urllib.request.Request(cfg['url'] + f'?nc={int(time.time())}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8', 'replace')
    open(f'out/page-{pid}-live.html', 'w').write(html)
    import re
    log['live'] = {'title': re.findall(r'<title>(.*?)</title>', html), 'meta': re.findall(r'<meta name="description" content="(.*?)"', html), 'h1': re.findall(r'<h1[^>]*>(.*?)</h1>', html), 'spam': 'casino' in html.lower()}
    json.dump(log, open(f'out/result-{pid}.json', 'w'), indent=1); print(json.dumps(log, indent=1))


_c = json.load(open('optimise/apply.json'))
for _x in (_c if isinstance(_c, list) else [_c]):
    run(_x)

"""New articles on notapetbottle.com. Reads articles/run.json.
{"mode":"info"}  read-only: categories, recent posts, media list.
{"mode":"images","urls":[...]}  read-only: copies pictures from the media library to out/ for a visual check.
{"mode":"check","urls":[...]}  read-only: fetches public pages and their cache headers.
{"mode":"save","items":[{"id"?, "src","slug","title","seo_title","meta","excerpt","categories","featured_media","status"}]}
Matches an existing post by id or slug, so a rerun never makes a second copy. status "publish" goes live."""
import base64, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
ROOT = 'https://notapetbottle.com/wp-json'
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()

def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    for i in range(4):
        req = urllib.request.Request(ROOT + path, data=data, method=method, headers={
            'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo', 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            sys.exit(f'{method} {path} -> {e.code}: {e.read()[:400].decode("utf-8", "replace")}')
        except urllib.error.URLError as e:
            # A POST may have reached the site before the connection dropped: never resend it blindly.
            if method != 'GET' or i == 3:
                sys.exit(f'{method} {path}: {e}')
            time.sleep(20)

def info():
    cats = call('GET', '/wp/v2/categories?per_page=100&_fields=id,name,slug,count')
    posts = call('GET', '/wp/v2/posts?per_page=100&context=edit&status=publish,draft,future&_fields=id,slug,status,date,author,categories,tags,featured_media,template,title')
    media, page = [], 1
    while True:
        m = call('GET', f'/wp/v2/media?per_page=100&page={page}&media_type=image&_fields=id,source_url,alt_text,title,date,media_details')
        media += [{'id': x['id'], 'url': x['source_url'], 'alt': x['alt_text'], 'title': x['title']['rendered'], 'date': x['date'],
                   'size': [x['media_details'].get('width'), x['media_details'].get('height')]} for x in m]
        if len(m) < 100: break
        page += 1
    return {'categories': cats, 'posts': posts, 'media': media}

def images():
    for u in cfg['urls']:
        q = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        for i in range(4):
            try:
                with urllib.request.urlopen(q, timeout=30) as r:
                    open('out/' + u.split('/')[-1], 'wb').write(r.read())
                break
            except OSError as e:
                print(u, e)
                if i == 3: raise
                time.sleep(10)
    return cfg['urls']

def check():
    """Read-only: status, cache headers and body of public pages, saved to out/."""
    res = []
    for n, u in enumerate(cfg['urls']):
        q = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        for i in range(4):
            try:
                with urllib.request.urlopen(q, timeout=30) as r:
                    b = r.read()
                    open(f'out/check-{n}.txt', 'wb').write(b)
                    res.append({'url': u, 'status': r.status, 'headers': {k: v for k, v in r.headers.items() if k.lower() not in ('set-cookie',)}, 'bytes': len(b)})
                break
            except urllib.error.HTTPError as e:
                res.append({'url': u, 'status': e.code})
                break
            except OSError:
                if i == 3: raise
                time.sleep(10)
    return res

def picture(path, alt):
    """Media id for a picture in the repo; uploads it once and finds it by its file name after that."""
    name = os.path.basename(path)
    slug = name.rsplit('.', 1)[0]
    for m in call('GET', f'/wp/v2/media?search={slug}&per_page=50&_fields=id,source_url'):
        if m['source_url'].split('/')[-1] == name:
            return m['id']
    req = urllib.request.Request(ROOT + '/wp/v2/media', data=open(path, 'rb').read(), method='POST', headers={
        'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo', 'Content-Type': 'image/webp',
        'Content-Disposition': f'attachment; filename="{name}"'})
    with urllib.request.urlopen(req, timeout=90) as r:
        mid = json.load(r)['id']
    call('POST', f'/wp/v2/media/{mid}', {'alt_text': alt, 'title': alt})
    return mid

def save(x):
    if x.get('image_file'):
        x['featured_media'] = picture(x['image_file'], x['image_alt'])
    if x.get('id'):
        pid = x['id']
    else:
        found = call('GET', f"/wp/v2/posts?slug={x['slug']}&status=publish,draft,future,pending,private&context=edit&_fields=id,slug")
        pid = found[0]['id'] if found else None
    if pid:
        json.dump(call('GET', f'/wp/v2/posts/{pid}?context=edit'), open(f'out/post-{pid}-before.json', 'w'), indent=1)
    body = {'title': x['title'], 'slug': x['slug'], 'content': open(x['src'], encoding='utf-8').read(), 'status': 'draft' if not pid else None}
    body = {k: v for k, v in body.items() if v is not None}
    for k in ('excerpt', 'categories', 'featured_media'):
        if x.get(k): body[k] = x[k]
    r = call('POST', f'/wp/v2/posts/{pid}' if pid else '/wp/v2/posts', body)
    pid = r['id']
    call('POST', '/rankmath/v1/updateMeta', {'objectID': pid, 'objectType': 'post', 'meta': {
        'rank_math_title': x['seo_title'], 'rank_math_description': x['meta'], 'rank_math_focus_keyword': x['keyword']}})
    if x['status'] == 'publish' and r['status'] != 'publish':
        r = call('POST', f'/wp/v2/posts/{pid}', {'status': 'publish'})
    log = {'id': pid, 'status': r['status'], 'slug': r['slug'], 'link': r['link'], 'featured_media': r['featured_media'], 'modified': r['modified']}
    if r['status'] == 'publish':
        time.sleep(5)
        q = urllib.request.Request(r['link'] + f'?nc={int(time.time())}', headers={'User-Agent': 'Mozilla/5.0'})
        h = urllib.request.urlopen(q, timeout=60).read().decode('utf-8', 'replace')
        open(f'out/post-{pid}-live.html', 'w').write(h)
        log['live'] = {'title': re.findall(r'<title>(.*?)</title>', h), 'meta': re.findall(r'<meta name="description" content="(.*?)"', h),
                       'h1': re.findall(r'<h1[^>]*>(.*?)</h1>', h, re.S), 'robots': re.findall(r'<meta name="robots" content="(.*?)"', h)}
    return log

os.makedirs('out', exist_ok=True)
cfg = json.load(open('articles/run.json'))
out = {'info': info, 'images': images, 'check': check, 'save': lambda: [save(x) for x in cfg['items']]}[cfg['mode']]()
json.dump(out, open(f"out/{cfg['mode']}.json", 'w'), indent=1)
if cfg['mode'] == 'save': print(json.dumps(out, indent=1))

"""Set the Rank Math title and description of the Guide hub (page 1680), then print what the live page shows."""
import base64, json, os, re, sys, time, urllib.request, urllib.error
AUTH = 'Basic ' + base64.b64encode(f"{os.environ['WPU']}:{os.environ['WPP']}".encode()).decode()
x = next(p for p in json.load(open(sys.argv[1]))['posts'] if p['page_id'] == 1680)
body = {'objectID': 1680, 'objectType': 'post', 'meta': {'rank_math_title': x['title'], 'rank_math_description': x['meta']}}
req = urllib.request.Request('https://notapetbottle.com/wp-json/rankmath/v1/updateMeta', data=json.dumps(body).encode(), method='POST', headers={'Authorization': AUTH, 'User-Agent': 'Mozilla/5.0 site-seo', 'Content-Type': 'application/json'})
try: print(urllib.request.urlopen(req, timeout=60).read()[:300])
except urllib.error.HTTPError as e: print(e.code, e.read()[:300]); sys.exit(1)
time.sleep(4)
h = urllib.request.urlopen(urllib.request.Request(x['url'] + f'?nc={int(time.time())}', headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8', 'replace')
print(re.findall(r'<title>(.*?)</title>', h), re.findall(r'<meta name="description" content="(.*?)"', h))

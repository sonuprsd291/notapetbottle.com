"""Read-only checks on a staged batch: python3 daily/gen/check.py <batch.json> <prep dir>"""
import json, re, sys
b = json.load(open(sys.argv[1])); P = sys.argv[2]; S = 'https://www.notapetbottle.com'
rt = json.load(open(f'{P}/routes.json')); known = set(re.findall(r'https?://(?:www\.)?notapetbottle\.com(/[^"\\ ?#]*)', json.dumps(rt)))
BAN = r'(?i)\b(bulk|wholesale|distributors?|certified|BPA|12[- ]weeks?|back to soil|carbon negative|fully recyclable|zero plastic|\[VERIFY\]|preforms|home compostable|plastic-free|biodegradable water bottles)\b'
dead = [r['from'] for r in b.get('redirects', [])]; links = {}
for x in b['posts']:
    t = open(x['src']).read() if x.get('src') else ''
    i = x['page_id']
    if not t: continue
    o = len(re.findall(r'<!-- wp:[a-z/]+[^>]*?(?<!/)-->', t)); c = len(re.findall(r'<!-- /wp:', t)); sc = len(re.findall(r'<!-- wp:[^>]*?/-->', t))
    ld = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S): j = json.loads(m[1]); ld.append(j.get('@type') or [n['@type'] for n in j['@graph']]) if 'mainEntity' not in j else ld.append(f"FAQ{len(j['mainEntity'])}")
    tags = {k: t.count('<' + k + '>') + t.count('<' + k + ' ') - t.count('</' + k + '>') for k in ('p', 'h2', 'h3', 'ul', 'table', 'strong', 'a', 'div')}
    v = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S); v = re.sub(r'<[^>]+>', ' ', v)
    print(i, 'blocks', o, c, 'self', sc, 'ld', ld, 'unbalanced', {k: n for k, n in tags.items() if n}, 'words', len(v.split()))
    if i not in (1667,):
        for m in re.finditer(BAN, v): print('    ', m[0], '|', re.sub(r'\s+', ' ', v[max(0, m.start() - 45):m.end() + 40]))
    for l in re.findall(r'href="([^"]+)"', t): links.setdefault(l.replace(S, ''), set()).add(i)
for l in dead: assert l.replace(S, '') not in links, l
print('unknown links:', {k: v for k, v in links.items() if k not in known and not k.startswith('#')}); print(len(links), 'links')
print(json.dumps(sorted(k for k in links if k.startswith('/'))))

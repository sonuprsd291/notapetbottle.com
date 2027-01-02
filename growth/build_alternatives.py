"""Builds the 14 January alternatives article: python3 growth/build_alternatives.py <prep dir>"""
import json, re, sys, html
import md
sys.path.insert(0, 'articles'); from build import STYLE
from common import check, save, S
d = json.load(open(f'{sys.argv[1]}/posts-1665.json')); old = d['content']['raw']; assert json.load(open(f'{sys.argv[1]}/posts-2929.json'))['link'] in open('growth/src/alternatives.md').read()
a = old.rindex('<!-- wp:group', 0, old.index('[gravityform')); b = old.index('<!-- /wp:group -->', a) + len('<!-- /wp:group -->'); form = old[a:b]
blocks = [x.strip() for x in re.split(r'\n\s*\n', open('growth/src/alternatives.md', encoding='utf-8').read().strip())]
i = blocks.index('## Frequently asked questions')
qa = [(md.text(md.inline(q[4:])), md.text(md.inline(t))) for q, t in zip(blocks[i + 1:], blocks[i + 2:]) if q.startswith('### ')]
faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': t}} for q, t in qa]}
def blk(x):
    if x == '[[FORM]]': return form
    return md.block(x).replace('<figure class="wp-block-table">', '<figure class="wp-block-table responsive-table">').replace('"hasFixedLayout":false}', '"hasFixedLayout":false,"className":"responsive-table"}')
r = '\n\n'.join([STYLE] + [blk(x) for x in blocks] + [md.ld(faq)]) + '\n'
check(r, allow=('plastic-free', 'biodegradable')); assert r.count('[gravityform') == 1
known = json.dumps([json.load(open(f'{sys.argv[1]}/{f}.json'))['content']['raw'] for f in ('posts-2860', 'posts-1657', 'pages-10', 'pages-51', 'pages-1650', 'posts-2929', 'posts-1669')]) + old + json.load(open(f'{sys.argv[1]}/posts-2929.json'))['link']
for l in set(re.findall(r'href="(' + S + r'[^"]*)"', r)): print('ok ' if l in known else 'CHECK', l)
open('growth/2027-01-14/post-1665.html', 'w', encoding='utf-8').write(r)
save([{'page_id': 1665, 'kind': 'posts', 'src': 'growth/2027-01-14/post-1665.html', 'expect_modified': d['modified'], 'image_file': 'articles/img/hand-holding-water-bottle-sky.webp', 'image_alt': 'Hand holding a 1 litre Not A PET Bottle water bottle against a blue sky', 'post_title': '7 Alternatives to Plastic Water Bottles Compared', 'url': S + '/alternatives-to-plastic-water-bottles/',
  'title': '7 Alternatives to Plastic Water Bottles Compared', 'meta': 'Compare 7 alternatives to plastic water bottles: refill, steel, glass, aluminium, cartons, PLA and recycled PET. See which suits homes, hotels and events.'}], 'growth/2027-01-14/apply.json')

"""Turns articles/src/<n>.md (text copied from the approved draft doc) into WordPress blocks in articles/out/<slug>.html.
Source: "key: value" lines, "---", then markdown: ## and ### headings, lists, tables, **bold**, *italic*, [links](url).
Questions under "## Frequently asked questions" are ### headings and also become FAQPage schema."""
import html, json, pathlib, re, sys
HERE = pathlib.Path(__file__).parent
SITE = 'https://www.notapetbottle.com'
BANNED = ['biodegradable', 'home compost', 'preform', 'empty bottle', 'wholesale', 'kevala', '[verify']

def inline(t):
    t = html.escape(t, quote=False)
    def link(m):
        ext = '' if m[2].startswith(SITE) else ' target="_blank" rel="noopener"'
        return f'<a href="{m[2]}"{ext}>{m[1]}</a>'
    t = re.sub(r'\[([^\]]+)\]\((\S+?)\)', link, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', t)

def text(t): return html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
def ld(d): return '<!-- wp:html -->\n<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>\n<!-- /wp:html -->'

def block(b):
    m = re.match(r'(#{2,3}) (.+)$', b)
    if m:
        n = len(m[1])
        a = '' if n == 2 else ' {"level":3}'
        return f'<!-- wp:heading{a} -->\n<h{n} class="wp-block-heading">{inline(m[2])}</h{n}>\n<!-- /wp:heading -->'
    rows = b.split('\n')
    if rows[0].startswith('|'):
        cells = [[inline(c.strip()) for c in r.strip('|').split('|')] for r in rows if not re.match(r'^\|[-| ]+\|$', r)]
        tr = lambda r, t: '<tr>' + ''.join(f'<{t}>{c}</{t}>' for c in r) + '</tr>'
        return ('<!-- wp:table {"hasFixedLayout":false} -->\n<figure class="wp-block-table"><table><thead>' + tr(cells[0], 'th') + '</thead><tbody>'
                + ''.join(tr(r, 'td') for r in cells[1:]) + '</tbody></table></figure>\n<!-- /wp:table -->')
    m = re.match(r'(- |\d+\. )', rows[0])
    if m:
        tag, a = ('ul', '') if m[1] == '- ' else ('ol', ' {"ordered":true}')
        li = '\n\n'.join('<!-- wp:list-item -->\n<li>' + inline(re.sub(r'^(- |\d+\. )', '', r)) + '</li>\n<!-- /wp:list-item -->' for r in rows)
        return f'<!-- wp:list{a} -->\n<{tag} class="wp-block-list">{li}</{tag}>\n<!-- /wp:list -->'
    assert len(rows) == 1, rows
    return f'<!-- wp:paragraph -->\n<p>{inline(b)}</p>\n<!-- /wp:paragraph -->'

def build(n):
    head, body = (HERE / f'src/{n}.md').read_text(encoding='utf-8').split('\n---\n', 1)
    f = dict(l.split(': ', 1) for l in head.strip().split('\n'))
    bad = [w for w in BANNED if w in (head + body).lower()]
    assert not bad, bad
    assert len(f['seo_title']) <= 60 and len(f['meta']) <= 160, (len(f['seo_title']), len(f['meta']))
    blocks = [b.strip() for b in re.split(r'\n\s*\n', body.strip())]
    i = blocks.index('## Frequently asked questions')
    qa = [(text(inline(q[4:])), text(inline(a))) for q, a in zip(blocks[i + 1:], blocks[i + 2:]) if q.startswith('### ')]
    assert len(qa) >= 3
    u = f"{SITE}/{f['slug']}/"
    faq = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]}
    crumb = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', '@id': u + '#breadcrumb', 'itemListElement': [
        {'@type': 'ListItem', 'position': k + 1, 'name': a, 'item': b} for k, (a, b) in enumerate(
            [('Home', SITE + '/'), ('Guide', SITE + '/guide/'), (f['title'], u)])]}
    out = HERE / f"out/{f['slug']}.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text('\n\n'.join([block(b) for b in blocks] + [ld(faq), ld(crumb)]) + '\n', encoding='utf-8')
    return {**({'id': int(f['id'])} if f.get('id') else {}), 'src': f"articles/out/{f['slug']}.html", **{k: f[k] for k in ('slug', 'title', 'seo_title', 'meta', 'keyword', 'excerpt')},
            'categories': [1],
            'image_file': f"articles/img/{f['image']}", 'image_alt': f['image_alt']}

if __name__ == '__main__':
    # build.py <draft|publish> <n>...   writes articles/run.json; "publish" goes live once pushed
    status, ns = sys.argv[1], sys.argv[2:]
    assert status in ('draft', 'publish')
    items = [{**build(n), 'status': status} for n in ns]
    (HERE / 'run.json').write_text(json.dumps({'mode': 'save', 'items': items}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print([(x['slug'], status) for x in items])

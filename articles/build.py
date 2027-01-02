"""Turns articles/src/<n>.md (text copied from the approved draft doc) into WordPress blocks in articles/out/<slug>.html.
Source: "key: value" lines, "---", then markdown: ## and ### headings, lists, tables, **bold**, *italic*, [links](url).
Questions under "## Frequently asked questions" are ### headings and also become FAQPage schema."""
import html, json, pathlib, re, sys
HERE = pathlib.Path(__file__).parent
SITE = 'https://www.notapetbottle.com'
BANNED = ['biodegradable', 'home compost', 'preform', 'empty bottle', 'wholesale', 'kevala', '[verify']

# Calmer article layout: plain-font links, lighter headings, more space, a shallower picture. Loaded with the article, so the theme stays untouched.
_T = 'body.single-post .elementor-1800 .elementor-element.elementor-element-'
_C = _T + '934a56a '
STYLE = '<!-- wp:html -->\n<style>' + ''.join([
    _T + '9640f52 h1.elementor-heading-title{font-size:34px;font-weight:700;line-height:1.25;text-wrap:balance}',
    _T + '9b11b49 img{aspect-ratio:2/1;height:auto;object-fit:cover}',
    _C + '{color:#333;font-size:17px;line-height:1.7}',
    _C + 'p{margin:0 0 18px}',
    _C + 'h2{font-size:26px!important;font-weight:700;line-height:1.3;letter-spacing:-.01em;margin:44px 0 14px}',
    _C + 'h3{font-size:19px!important;font-weight:600;line-height:1.4;margin:26px 0 8px}',
    _C + 'strong{font-weight:600}',
    _C + ':is(p,li,td) a{font:inherit;font-weight:500;color:#1f6b2e;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}',
    _C + ':is(ul,ol).wp-block-list{margin:0 0 18px;padding-left:22px}',
    _C + '.wp-block-list li{margin-bottom:10px;padding-left:4px}',
    _C + '.wp-block-table{margin:0 0 22px;overflow-x:auto}',
    _C + '.wp-block-table table{width:100%;min-width:0!important;table-layout:auto;border-collapse:collapse;font-size:16px;line-height:1.55}',
    _C + '.wp-block-table :is(th,td){border:0;border-bottom:1px solid #d9d6cf;padding:12px 16px 12px 0;text-align:left;vertical-align:top;background:none}',
    _C + '.wp-block-table th{font-weight:600}',
    _C + '.wp-block-table td:first-child{font-weight:600;min-width:130px}',
    _C + 'p.napb-src{margin-top:44px;padding-top:18px;border-top:1px solid #d9d6cf;font-size:14px;line-height:1.7;color:#666}',
    _C + 'p.napb-src a{color:#555;font-weight:400}',
    '@media(max-width:767px){' + _C + '.wp-block-table table:has(th:nth-child(4)){min-width:640px!important}' + _T + '9640f52 h1.elementor-heading-title{font-size:28px}' + _T + '9b11b49 img{aspect-ratio:16/9}' + _C + '{font-size:16px}' + _C + 'h2{font-size:23px!important;margin-top:36px}' + _C + '.wp-block-table table{font-size:15px}' + _C + '.wp-block-table td:first-child{min-width:96px}}',
]) + '</style>\n<!-- /wp:html -->'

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
    if b.startswith('**Sources:**'):
        return f'<!-- wp:paragraph {{"className":"napb-src"}} -->\n<p class="napb-src">{inline(b)}</p>\n<!-- /wp:paragraph -->'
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
    out.write_text('\n\n'.join([STYLE] + [block(b) for b in blocks] + [ld(faq), ld(crumb)]) + '\n', encoding='utf-8')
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

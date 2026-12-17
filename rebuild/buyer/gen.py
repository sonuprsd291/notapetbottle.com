"""Build block-markup drafts for the buyer pages from pages.py, reusing the landing-page style block."""
import html, json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from pages import PAGES, IMG
ROOT = os.path.dirname(os.path.dirname(__file__))
style = re.search(r'<!-- wp:html -->\s*<style>.*?</style>\s*<!-- /wp:html -->', open(os.path.join(ROOT, 'compostable-bottle-in-india.html')).read(), re.S).group(0)
SITE = 'https://www.notapetbottle.com'
def inl(t):  # **bold** and [text](url)
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\[(.+?)\]\((.+?)\)', lambda m: f'<a href="{m.group(2) if m.group(2).startswith(("http","#")) else SITE+m.group(2)}">{m.group(1)}</a>', t)
    return t
def h(level, text, cls=None):
    a = {'level': level} if level != 2 else {}
    if cls: a['className'] = cls
    attrs = (' ' + json.dumps(a)) if a else ''
    c = 'wp-block-heading' + (f' {cls}' if cls else '')
    return f'<!-- wp:heading{attrs} -->\n<h{level} class="{c}">{inl(text)}</h{level}>\n<!-- /wp:heading -->'
def p(t): return f'<!-- wp:paragraph -->\n<p>{inl(t)}</p>\n<!-- /wp:paragraph -->'
def ul(items, cls=None):
    a = f' {json.dumps({"className": cls})}' if cls else ''
    li = '\n'.join(f'<!-- wp:list-item -->\n<li>{inl(i)}</li>\n<!-- /wp:list-item -->' for i in items)
    return f'<!-- wp:list{a} -->\n<ul class="wp-block-list{" "+cls if cls else ""}">{li}</ul>\n<!-- /wp:list -->'
def table(rows):
    hd = ''.join(f'<th>{inl(c)}</th>' for c in rows[0])
    bd = ''.join('<tr>' + ''.join(f'<td>{inl(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
    return f'<!-- wp:table {{"hasFixedLayout":true}} -->\n<figure class="wp-block-table"><table class="has-fixed-layout"><thead><tr>{hd}</tr></thead><tbody>{bd}</tbody></table></figure>\n<!-- /wp:table -->'
def btn(t, href='#form'):
    return f'<!-- wp:buttons -->\n<div class="wp-block-buttons"><!-- wp:button -->\n<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="{href}">{html.escape(t)}</a></div>\n<!-- /wp:button --></div>\n<!-- /wp:buttons -->'
SEP = '<!-- wp:separator -->\n<hr class="wp-block-separator has-alpha-channel-opacity"/>\n<!-- /wp:separator -->'
def imgs(ids):
    cols = []
    for i in ids:
        src, alt = IMG[i]
        cols.append(f'<!-- wp:column {{"width":"50%"}} -->\n<div class="wp-block-column" style="flex-basis:50%"><!-- wp:image {{"sizeSlug":"large","id":{i}}} -->\n<figure class="wp-block-image size-large"><img src="{src}" alt="{html.escape(alt)}" class="wp-image-{i}"/></figure>\n<!-- /wp:image --></div>\n<!-- /wp:column -->')
    return '<!-- wp:columns {"className":"napb-imgs"} -->\n<div class="wp-block-columns napb-imgs">' + '\n'.join(cols) + '</div>\n<!-- /wp:columns -->'
FORM = '<!-- wp:shortcode -->\n[gravityform id="1" title="false" description="false" ajax="true"]\n<!-- /wp:shortcode -->'
def section(s):
    out = []
    for kind, val in s:
        out.append({'h2': lambda v: h(2, v), 'h3': lambda v: h(3, v), 'p': p, 'ul': ul, 'table': table, 'btn': btn, 'imgs': imgs, 'sep': lambda v: SEP}[kind](val))
    return '\n\n'.join(out)
def build(pg):
    hero = '\n\n'.join([h(1, pg['h1']), h(3, pg['sub'], 'napb-faq-q')] + [p(x) for x in pg['intro']])
    form_card = f'<!-- wp:group {{"className":"napb-card napb-hero-form","layout":{{"type":"default"}}}} -->\n<div class="wp-block-group napb-card napb-hero-form">{h(3, pg["form_title"], "has-text-align-center")}\n\n{FORM}</div>\n<!-- /wp:group -->'
    body = '\n\n'.join(section(s) + '\n\n' + SEP for s in pg['sections'])
    faq = '\n\n'.join([h(2, 'Frequently Asked Questions')] + [h(3, q, 'napb-faq-q') + '\n\n' + p(a) for q, a in pg['faq']])
    body += '\n\n' + faq + '\n\n' + btn(pg['cta'])
    side = f'''<!-- wp:group {{"className":"napb-side","layout":{{"type":"default"}}}} -->
<div class="wp-block-group napb-side"><!-- wp:group {{"className":"napb-card","layout":{{"type":"default"}}}} -->
<div class="wp-block-group napb-card">{h(3, 'Related')}

{ul([f'[{t}]({u})' for t, u in pg['links']], 'napb-links')}</div>
<!-- /wp:group -->

<!-- wp:group {{"className":"napb-card","layout":{{"type":"default"}},"anchor":"form"}} -->
<div id="form" class="wp-block-group napb-card">{h(3, 'Get In Touch')}

{p(pg['side_text'])}

{FORM}</div>
<!-- /wp:group --></div>
<!-- /wp:group -->'''
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'\*\*|\[|\]\(.*?\)', '', a)}} for q, a in pg['faq']]}
    schema = '<!-- wp:html -->\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n<!-- /wp:html -->'
    return f'''{style}

{schema}

<!-- wp:group {{"className":"napb napb-page","layout":{{"type":"default"}}}} -->
<div class="wp-block-group napb napb-page"><!-- wp:columns {{"className":"napb-hero"}} -->
<div class="wp-block-columns napb-hero"><!-- wp:column {{"width":"60%"}} -->
<div class="wp-block-column" style="flex-basis:60%">{hero}</div>
<!-- /wp:column -->
<!-- wp:column {{"width":"40%"}} -->
<div class="wp-block-column" style="flex-basis:40%">{form_card}</div>
<!-- /wp:column --></div>
<!-- /wp:columns -->

{SEP}

<!-- wp:columns {{"className":"napb-body"}} -->
<div class="wp-block-columns napb-body"><!-- wp:column {{"width":"70%"}} -->
<div class="wp-block-column" style="flex-basis:70%">{body}</div>
<!-- /wp:column -->
<!-- wp:column {{"width":"30%"}} -->
<div class="wp-block-column" style="flex-basis:30%">{side}</div>
<!-- /wp:column --></div>
<!-- /wp:columns --></div>
<!-- /wp:group -->
'''
if __name__ == '__main__':
    queue = []
    for pg in PAGES:
        fn = f'rebuild/buyer/{pg["slug"]}.html'
        open(os.path.join(ROOT, 'buyer', pg['slug'] + '.html'), 'w').write(build(pg))
        queue.append({'src': fn, 'slug': pg['slug'], 'title': pg['title']})
        words = len(re.findall(r'\w+', ' '.join(pg['intro']) + json.dumps(pg['sections']) + json.dumps(pg['faq'])))
        print(pg['slug'], 'approx words', words)
    json.dump(queue, open(os.path.join(ROOT, 'buyer-drafts.json'), 'w'), indent=1)

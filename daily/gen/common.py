"""Shared helpers for the daily batches: exact edits, block builders, FAQ and breadcrumb schema."""
import html, json, re
SITE = 'https://www.notapetbottle.com'
FACTS = ('We supply packaged drinking water and natural mineral water filled and sealed in <strong>NPB-PLA™ bottles with 0% PET</strong>: 1 litre bottles, 12 per pack, '
         'delivered across India, with our label, your logo through <a href="' + SITE + '/white-label-water/">white-label water</a> or your own brand through '
         '<a href="' + SITE + '/private-label-water-in-pla-bottles/">private-label water</a>. We do not sell empty bottles or preforms.')
COMPOST = 'Our NPB-PLA™ bottles are industrially compostable: they need an industrial composting facility and are not home compostable.'
def p(t): return f'<!-- wp:paragraph -->\n<p>{t}</p>\n<!-- /wp:paragraph -->'
def h(t, n=2):
    a = '' if n == 2 else ' {"level":%d}' % n
    return f'<!-- wp:heading{a} -->\n<h{n} class="wp-block-heading">{t}</h{n}>\n<!-- /wp:heading -->'
def sub(raw, old, new):
    assert raw.count(old) == 1, (raw.count(old), old[:80])
    return raw.replace(old, new)
def text(t): return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', t))).strip()
def faq_schema(raw, start):
    """FAQPage built from the visible h3 + paragraph pairs between the FAQ heading and the next h2."""
    sec = raw[raw.index(start) + len(start):]; sec = sec[:sec.index('<h2')]
    qa = re.findall(r'<h3[^>]*>(.*?)</h3>\s*<!-- /wp:heading -->\s*<!-- wp:paragraph -->\s*<p>(.*?)</p>', sec, re.S)
    assert len(qa) == sec.count('<h3') > 0
    d = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': text(q), 'acceptedAnswer': {'@type': 'Answer', 'text': text(a)}} for q, a in qa]}
    return '<!-- wp:html -->\n<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>\n<!-- /wp:html -->', len(qa)
def crumb(slug, name):
    u = f'{SITE}/{slug}/'
    it = [('Home', SITE + '/'), ('Guide', SITE + '/guide/'), (name, u)]
    g = {'@type': 'BreadcrumbList', '@id': u + '#breadcrumb', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': l} for i, (n, l) in enumerate(it)]}
    return '<script type="application/ld+json">\n' + json.dumps({'@context': 'https://schema.org', '@graph': [g]}, indent=2, ensure_ascii=False) + '\n</script>\n'

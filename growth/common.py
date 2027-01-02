"""Helpers for the buyer pages with the .napb layout (hotels, corporate, weddings...)."""
import json, re
S = 'https://www.notapetbottle.com'
P = lambda t: f'<!-- wp:paragraph -->\n<p>{t}</p>\n<!-- /wp:paragraph -->\n\n'
H = lambda t: f'<!-- wp:heading -->\n<h2 class="wp-block-heading">{t}</h2>\n<!-- /wp:heading -->\n\n'
Q = lambda t: f'<!-- wp:heading {{"level":3,"className":"napb-faq-q"}} -->\n<h3 class="wp-block-heading napb-faq-q">{t}</h3>\n<!-- /wp:heading -->\n\n'
QUOTE = lambda t: f'<!-- wp:quote -->\n<blockquote class="wp-block-quote"><!-- wp:paragraph -->\n<p>{t}</p>\n<!-- /wp:paragraph --></blockquote>\n<!-- /wp:quote -->\n\n'
SEP = '<!-- wp:separator -->\n<hr class="wp-block-separator has-alpha-channel-opacity"/>\n<!-- /wp:separator -->\n\n'
def table(head, rows):
    return ('<!-- wp:table {"hasFixedLayout":true} -->\n<figure class="wp-block-table"><table class="has-fixed-layout"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>'
      + ''.join('<tr>' + ''.join(f'<td>{"<strong>" + c + "</strong>" if i == 0 else c}</td>' for i, c in enumerate(x)) + '</tr>' for x in rows) + '</tbody></table></figure>\n<!-- /wp:table -->\n\n')
def sub(r, a, b):
    assert r.count(a) == 1, (r.count(a), a[:80]); return r.replace(a, b)
LINKS = '.napb :is(p,td) a,.napb ul.wp-block-list:not(.napb-links) li a{font-family:inherit;font-size:inherit;font-weight:500;color:#1f6b2e;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}\n'
def one_h1(r):
    """The theme's page title becomes the one visible H1; the second H1 in the content goes."""
    r = sub(r, '.site-main:has(.napb-page) .page-header{display:none}', '.site-main:has(.napb-page) .page-header{max-width:1440px;width:100%;margin-inline:auto;padding:50px clamp(20px,4vw,60px) 0}\n.site-main:has(.napb-page) .page-header .entry-title{font-family:"Inter Tight",sans-serif;font-weight:800;color:#0a0a0a;font-size:52px;line-height:1.1;margin:0;max-width:none;text-align:left}')
    r = sub(r, '.napb .wp-block-buttons{', LINKS + '.napb .wp-block-buttons{')
    r = sub(r, '.napb .napb-hero{padding:50px 0 10px;', '.napb .napb-hero{padding:24px 0 10px;')
    r = sub(r, '.napb h1{font-size:36px}', '.napb h1,.site-main:has(.napb-page) .page-header .entry-title{font-size:36px}.site-main:has(.napb-page) .page-header{padding-top:30px}')
    r = sub(r, '.napb .napb-hero{padding:30px 0}', '.napb .napb-hero{padding:16px 0 30px}')
    r, n = re.subn(r'<!-- wp:heading \{"level":1\} -->.*?<!-- /wp:heading -->\n\n', '', r, flags=re.S); assert n == 1
    return r
def section(r, title, new):
    """Replace an H2 section, up to the separator that closes it."""
    a = r.index(f'<!-- wp:heading -->\n<h2 class="wp-block-heading">{title}</h2>'); return r[:a] + new + r[r.index('<!-- wp:separator -->', a):]
def add_faq(r, after_question, faq):
    """Add questions after a given one, in the text and in the FAQPage schema."""
    a = r.index(f'napb-faq-q">{after_question}</h3>'); a = r.index('<!-- /wp:paragraph -->\n\n', a) + len('<!-- /wp:paragraph -->\n\n')
    r = r[:a] + ''.join(Q(q) + P(t) for q, t in faq) + r[a:]
    g = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', r, re.S); j = json.loads(g[2]); assert j['@type'] == 'FAQPage'
    j['mainEntity'] += [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', t)}} for q, t in faq]
    return r[:g.start(2)] + json.dumps(j, ensure_ascii=False) + r[g.end(2):]
def check(r, allow=()):
    v = re.sub(r'<script.*?</script>|<style.*?</style>', '', r, flags=re.S); plain = re.sub(r'<[^>]+>', ' ', v)
    assert '<h1' not in r and len(re.findall(r'<!-- wp:(?![^>]*/-->)', r)) == len(re.findall(r'<!-- /wp:', r))
    for t in ('p', 'h2', 'h3', 'ul', 'ol', 'li', 'table', 'strong', 'a', 'div', 'figure', 'blockquote'): assert len(re.findall(f'<{t}[ >]', v)) == v.count(f'</{t}>'), t
    for m in re.finditer(r'ld\+json">(.*?)</script>', r, re.S):
        j = json.loads(m[1])
        if j.get('@type') == 'FAQPage':
            shown = {re.sub(r'<[^>]+>', '', x).strip().replace('&amp;', '&') for x in re.findall(r'<h3[^>]*>(.*?)</h3>', v)}; assert all(x['name'] in shown for x in j['mainEntity']); print(len(j['mainEntity']), 'questions')
    bad = [b for b in re.findall(r'(?i)\b(biodegradable|wholesale|bulk|preforms?|certified|plastic-free|BPA|weeks)\b', plain) if b.lower() not in allow]; assert not bad, bad
    print(len(plain.split()), 'words')
def save(items, path):
    for x in items: assert len(x.get('title', '')) <= 60 and len(x.get('meta', '')) <= 160, x['url']
    json.dump(items, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

"""Builds the 6 January white label page from the live copy: python3 growth/build_whitelabel.py <pages-3510.json>"""
import json, re, sys
S = 'https://www.notapetbottle.com'; d = json.load(open(sys.argv[1])); r = d['content']['raw']
def sub(a, b):
    global r
    assert r.count(a) == 1, (r.count(a), a[:70]); r = r.replace(a, b)
P = lambda t: f'<!-- wp:paragraph -->\n<p>{t}</p>\n<!-- /wp:paragraph -->\n\n'
H = lambda t: f'<!-- wp:heading -->\n<h2 class="wp-block-heading">{t}</h2>\n<!-- /wp:heading -->\n\n'
Q = lambda t: f'<!-- wp:heading {{"level":3,"className":"napb-faq-q"}} -->\n<h3 class="wp-block-heading napb-faq-q">{t}</h3>\n<!-- /wp:heading -->\n\n'
SEP = '<!-- wp:separator -->\n<hr class="wp-block-separator has-alpha-channel-opacity"/>\n<!-- /wp:separator -->\n\n'
def table(head, rows):
    return ('<!-- wp:table {"hasFixedLayout":true} -->\n<figure class="wp-block-table"><table class="has-fixed-layout"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>'
      + ''.join('<tr>' + ''.join(f'<td>{"<strong>" + c + "</strong>" if i == 0 else c}</td>' for i, c in enumerate(x)) + '</tr>' for x in rows) + '</tbody></table></figure>\n<!-- /wp:table -->\n\n')
def olist(items):
    return '<!-- wp:list {"ordered":true} -->\n<ol class="wp-block-list">' + '\n'.join(f'<!-- wp:list-item -->\n<li>{i}</li>\n<!-- /wp:list-item -->' for i in items) + '</ol>\n<!-- /wp:list -->\n\n'
# One H1: the theme's page title becomes the visible heading; the second one in the content goes.
sub('.site-main:has(.napb-page) .page-header{display:none}', '.site-main:has(.napb-page) .page-header{max-width:1440px;width:100%;margin-inline:auto;padding:50px clamp(20px,4vw,60px) 0}\n.site-main:has(.napb-page) .page-header .entry-title{font-family:"Inter Tight",sans-serif;font-weight:800;color:#0a0a0a;font-size:52px;line-height:1.1;margin:0;max-width:none;text-align:left}')
sub('.napb .napb-hero{padding:50px 0 10px;', '.napb .napb-hero{padding:24px 0 10px;')
sub('.napb h1{font-size:36px}', '.napb h1,.site-main:has(.napb-page) .page-header .entry-title{font-size:36px}.site-main:has(.napb-page) .page-header{padding-top:30px}')
sub('.napb .napb-hero{padding:30px 0}', '.napb .napb-hero{padding:16px 0 30px}')
r, n = re.subn(r'<!-- wp:heading \{"level":1\} -->.*?<!-- /wp:heading -->\n\n', '', r, flags=re.S); assert n == 1
a = r.index('<p>Put your name on the water you serve.'); a = r.rindex('<!-- wp:paragraph -->', 0, a); b = r.index('</div>\n<!-- /wp:column -->', a)
r = r[:a] + P('White label water bottles are filled bottles of drinking water that carry your logo instead of the supplier’s. Not A PET Bottle supplies packaged drinking water or natural mineral water, filled and sealed in PLA bottles with 0% PET, under your label.') \
  + P('You choose the water and approve the label. You don’t need a bottling plant. Tell us your water type, quantity and delivery city, and we will send a quote.').rstrip() + r[b:]
sub('>Custom label water bottles: your brand on filled drinking water or mineral water, in NPB-PLA™ bottles with 0% PET<', '>Your brand on filled drinking water or mineral water, in NPB-PLA™ bottles with 0% PET<')
# Order table replaces the definition section; pictures stay under it.
a = r.index('<!-- wp:heading -->\n<h2 class="wp-block-heading">What White-Label Water Means'); b = r.index('<!-- wp:columns {"className":"napb-imgs"} -->')
pdw, nmw = f'<a href="{S}/our-products/packaged-drinking-water/">packaged drinking water</a>', f'<a href="{S}/our-products/natural-mineral-water/">natural mineral water</a>'
r = r[:a] + H('Your Order at a Glance') + table(['What you decide', 'What we offer'], [
  ['Water', pdw.replace('>p', '>P') + ' or ' + nmw], ['Bottle', 'Plant-based NPB-PLA™, 0% PET, 1 litre'], ['Label', 'Your logo, colours and text'],
  ['Before production', 'Label proof, and a finished sample if you want one'], ['Delivery', 'Across India'], ['Order type', 'One-off or recurring'], ['Minimum order and lead time', 'Confirmed with your quote']]) \
  + P('We fill and seal the water and you supply the brand, so your <strong>custom label water bottles</strong> arrive ready to serve.') + r[b:]
# New sections before "Why Put Your Brand on a PLA Bottle".
new = H('White Label or Private Label?') + P(f'Choose white label if you want your logo on water you serve, such as in hotel rooms, meetings or at a wedding. Choose <a href="{S}/private-label-water-in-pla-bottles/">private label</a> if you want to build and sell your own water brand. Our guide to <a href="{S}/white-label-vs-private-label-bottled-water-key-differences-for-businesses/">white label vs private label</a> compares the two.') + SEP \
  + H('What Goes on the Label') + P('Your design has to leave room for the details food law requires. FSSAI’s <a href="https://www.fssai.gov.in/docs/food-law/regulations/Comp_Labelling_Display_Version_IX_04_12_2026.pdf" target="_blank" rel="noopener">labelling rules</a> include the name of the food, the brand owner’s name and address, FSSAI licence details, net quantity, retail price, batch number and dates. They also bar health claims on water labels.') \
  + P('Send us your logo file and brand colours, and check the final proof for spelling, contrast and these details.') + SEP \
  + H('How to Choose a White Label Water Supplier') + P('Ask any supplier these questions, including us:') + olist(['Is the price for filled, labelled and sealed bottles, or for empty ones?', 'Whose FSSAI licence covers the filling, and can you see it?', 'Will you approve a printed proof before production?', 'Can you check a finished sample, not only a picture?', 'What is the minimum order for your label, and does it change for repeat orders?', 'What does the supplier say about the bottle, and can they support it?']) + SEP
m = H('Why Put Your Brand on a PLA Bottle').rstrip(); sub(m, new + m)
# Three new questions, in the text and the schema.
faq = [('Can one order carry different labels?', 'Tell us how many designs you need when you ask for a quote. Each design needs its own proof.'),
  ('Can we call the bottle compostable on our label?', 'PLA is industrially compostable, which means it needs an industrial composting facility. We help you word the label so it says exactly that.'),
  ('Can you supply sparkling water?', 'Our current waters are packaged drinking water and natural mineral water.')]
m = P('Your logo, colours, brand name and contact details. We help you keep any environmental wording accurate.'); sub(m, m + ''.join(Q(q) + P(t) for q, t in faq))
g = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', r, re.S); j = json.loads(g[2])
j['mainEntity'] += [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': t}} for q, t in faq]
r = r[:g.start(2)] + json.dumps(j, ensure_ascii=False) + r[g.end(2):]
# Checks
v = re.sub(r'<script.*?</script>|<style.*?</style>', '', r, flags=re.S)
assert '<h1' not in r and len(re.findall(r'<!-- wp:', r)) == len(re.findall(r'<!-- /wp:', r))
for t in ('p', 'h2', 'h3', 'ul', 'ol', 'li', 'table', 'strong', 'a', 'div', 'figure'): assert len(re.findall(f'<{t}[ >]', v)) == v.count(f'</{t}>'), t
text = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'napb-faq-q">(.*?)</h3>', v)]; assert all(x['name'] in text for x in j['mainEntity'])
bad = re.findall(r'(?i)\b(biodegradable|wholesale|bulk|preforms?|certified|home compostable|plastic-free|weeks)\b', re.sub(r'<[^>]+>', ' ', v)); assert not bad, bad
open('growth/2027-01-06/page-3510.html', 'w', encoding='utf-8').write(r)
apply = [{'page_id': 3510, 'src': 'growth/2027-01-06/page-3510.html', 'expect_modified': d['modified'], 'post_title': 'White Label Water Bottles with Your Logo', 'url': S + '/white-label-water/',
   'title': 'White Label Water Bottles with Your Logo | Filled PLA Water', 'meta': 'White label water bottles with your logo. Drinking or mineral water, filled and sealed in PLA bottles for hotels, offices and events. Get a quote.'},
  {'page_id': 3130, 'kind': 'posts', 'url': S + '/white-label-vs-private-label-bottled-water-key-differences-for-businesses/', 'replace': [
   ['<p>Choosing between white-label and private-label bottled water can help', f'<p>Choosing between <a href="{S}/white-label-water/">white label water bottles</a> and private-label bottled water can help']]}]
for x in apply: assert len(x.get('title', '')) <= 60 and len(x.get('meta', '')) <= 160
json.dump(apply, open('growth/2027-01-06/apply.json', 'w'), indent=1, ensure_ascii=False); print('ok', len(re.sub(r'<[^>]+>', ' ', v).split()), 'words', len(j['mainEntity']), 'questions')

import json, sys
from common import *
P = sys.argv[1]; O = 'daily/batch-01/'
load = lambda k, i: json.load(open(f'{P}/{k}-{i}.json'))
sepr = '<!-- wp:separator -->'
A = lambda path, t: f'<a href="{SITE}{path}">{t}</a>'
# --- 2860 What does PLA stand for
d = load('posts', 2860); r = d['content']['raw']; m1 = d['modified']
a = r.index('<!-- wp:paragraph -->'); b = r.index(sepr)
r = r[:a] + '\n\n'.join([
    p('<strong>PLA stands for polylactic acid.</strong> The PLA full form is the name of a plastic polymer made from plant sugars, usually from corn or sugarcane, and used for bottles, food packaging, films and other products.'),
    p('The abbreviation tells you which polymer a product is made from. How it is produced, how it performs and what happens after use are separate questions, and they depend on the specific PLA material and product.'),
    p('On this page: the PLA full form, what PLA means in packaging, whether PLA is a plastic, and how it relates to terms such as bioplastic and plant-based.')]) + '\n\n' + r[b:]
r = sub(r, 'a bottle made using PLA-based materia</li>', 'a bottle made using PLA-based material</li>')
r = sub(r, 'see our <strong>complete guide to What Is PLA?</strong>.', f'see our {A("/what-is-pla/", "complete guide to what PLA is")}.')
r = sub(r, 'explore our <strong>PLA Packaging Solutions</strong> page.', f'see {A("/pla-packaging-in-india/", "PLA packaging in India")}.')
r = sub(r, 'see <strong>What Is PLA?</strong>.', f'see {A("/what-is-pla/", "what PLA is")}.')
r = sub(r, 'For businesses specifically exploring PLA water bottles, see our <strong>PLA Water Bottles</strong> page.', f'For water in PLA bottles, see {A("/pla-bottles-in-india/", "PLA bottles in India")}.')
s = r.index('<h2 class="wp-block-heading"><strong>PLA Terminology Explained'); s = r.rindex('<!-- wp:heading -->', 0, s)
r = r[:s] + '\n\n'.join([h('Drinking Water in PLA Bottles'), p('PLA is also the material we use. ' + FACTS), p(COMPOST + ' See how we supply ' + A('/hotels-restaurants/', 'hotels and restaurants') + ', ' + A('/weddings-events/', 'weddings and events') + ' and ' + A('/corporate-water-supply/', 'corporate offices') + ', or ' + A('/contact/', 'request a sample or quote') + '.')]) + '\n\n' + sepr + '\n<hr class="wp-block-separator has-alpha-channel-opacity"/>\n<!-- /wp:separator -->\n\n' + r[s:]
end = r.index('Want to Learn More About PLA?'); end = r.rindex(sepr, 0, end)
faqh = 'Frequently Asked Questions</strong></h2>'
tail = '\n\n'.join([h('Learn More About PLA'), p('For properties, production and end-of-life, read ' + A('/what-is-pla/', 'what is PLA') + '. For applications, read ' + A('/what-is-pla-used-for/', 'what PLA is used for') + '. For our own material, see ' + A('/material/', 'NPB-PLA™ bottle material') + '.')])
r = r[:end] + tail
sch, n1 = faq_schema(r, faqh)
i = r.index('Learn More About PLA</h2>'); i = r.rindex('<!-- wp:heading -->', 0, i)
r = r[:i] + sch + '\n\n' + r[i:]
open(O + 'post-2860.html', 'w').write(r)
S1 = 'what-does-pla-stand-for-polylactic-acid-explained'; open(O + 'snippet-18.html', 'w').write(crumb(S1, 'What Does PLA Stand For?'))
# --- 3164 Eco-friendly packaged drinking water
d = load('posts', 3164); r = d['content']['raw']; m2 = d['modified']
r = sub(r, 'This has created interest in <strong>eco friendly packaged drinking water</strong>, particularly', 'This has created interest in <strong>eco-friendly packaged drinking water</strong>, particularly')
r = sub(r, f'<a href="{SITE}/sustainable-water-bottle-in-india/"><strong>sustainable water packaging options</strong></a>', f'<a href="{SITE}/sustainable-water-bottles/"><strong>sustainable water bottle options</strong></a>')
r = sub(r, 'Businesses planning larger or recurring purchases can use this existing guide on', 'Businesses planning larger or recurring orders can use our guide on')
r = sub(r, '<strong>ordering PLA-bottled water in bulk</strong>', '<strong>how to order PLA bottled water</strong>')
r = sub(r, 'and reduce last-minute purchasing.</p>', f'and reduce last-minute purchasing. See how we supply {A("/corporate-water-supply/", "corporate offices")}.</p>')
r = sub(r, 'storage, service and purchasing arrangements.</p>', f'storage, service and purchasing arrangements. See {A("/hotels-restaurants/", "bottled water for hotels and restaurants")}.</p>')
r = sub(r, 'clear instructions for handling used packaging where relevant.</p>', f'clear instructions for handling used packaging where relevant. See {A("/weddings-events/", "bottled water for weddings and events")}.</p>')
r = sub(r, 'How Not A PET Bottle Approaches Alternative Water Packaging', 'Eco-Friendly Packaged Drinking Water from Not A PET Bottle')
r = sub(r, 'Not A PET Bottle offers packaged drinking water and natural mineral water in NPB-PLA™ packaging. Its approach focuses on using a PLA-based packaging platform as an alternative to conventional PET.', FACTS)
r = sub(r, 'Businesses interested in this approach can explore the', COMPOST + ' Explore the')
r = sub(r, 'When evaluating the range, buyers should confirm the current product specifications, pack sizes, delivery arrangements and commercial terms that apply to their requirements.', f'Tell us your intended use, estimated quantity, delivery locations and how often you need deliveries, and we confirm availability, pricing and the delivery schedule in a quote. {A("/contact/", "Request a sample or quote")}.')
r = sub(r, 'Conclusion</h2>', 'Choosing Your Supplier</h2>')
i = r.index('Choosing Your Supplier</h2>'); i = r.rindex('<!-- wp:heading -->', 0, i)
sch, n2 = faq_schema(r, 'Frequently Asked Questions</h2>')
r = r[:i] + sch + '\n\n' + r[i:]
open(O + 'post-3164.html', 'w').write(r)
S2 = 'eco-friendly-packaged-drinking-water-what-businesses-should-know-before-choosing-a-supplier'; open(O + 'snippet-55.html', 'w').write(crumb(S2, 'Eco-Friendly Packaged Drinking Water'))
rows = {x['script_id']: x['sha1'] for x in json.load(open(f'{P}/hfcm.json'))['rows']}; sha = lambda i: rows.get(i) or rows[str(i)]
T1 = 'PLA Full Form & Meaning: What Does PLA Stand For?'; M1 = 'PLA stands for polylactic acid, a plastic polymer made from plant sugars such as corn or sugarcane. See the PLA full form and what it means in packaging.'
M2 = 'How to choose eco-friendly packaged drinking water for your business: check the water type, bottle material, pack size, delivery and environmental claims.'
assert len(M1) <= 160 and len(M2) <= 160 and len(T1) <= 60, (len(M1), len(M2), len(T1))
json.dump({
 'posts': [
  {'page_id': 2860, 'kind': 'posts', 'src': O + 'post-2860.html', 'expect_modified': m1, 'url': f'{SITE}/{S1}/', 'title': T1, 'meta': M1},
  {'page_id': 3164, 'kind': 'posts', 'src': O + 'post-3164.html', 'expect_modified': m2, 'url': f'{SITE}/{S2}/', 'meta': M2}],
 'hfcm': {'apply': [{'id': 18, 'src': O + 'snippet-18.html', 'expect_sha1': sha(18)}, {'id': 55, 'src': O + 'snippet-55.html', 'expect_sha1': sha(55)}], 'check': [f'{SITE}/{S1}/', f'{SITE}/{S2}/']},
 'redirects': [
  {'id': 3094, 'kind': 'pages', 'from': f'{SITE}/biodegradable-water-bottle-in-india/', 'to': f'{SITE}/biodegradable-bottle-in-india/'},
  {'id': 3101, 'kind': 'pages', 'from': f'{SITE}/sustainable-water-bottle-in-india/', 'to': f'{SITE}/sustainable-water-bottles/'}]
}, open(O + 'batch.json', 'w'), indent=1)
print('FAQs', n1, n2, len(M1), len(M2), len(T1))

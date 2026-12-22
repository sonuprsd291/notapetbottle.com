"""Batches 2 to 8 in one go. Usage: python3 daily/gen/all.py <prep dir>  ->  daily/batch-all/ (batch 1 is merged in)."""
import json, os, re, sys
from common import *
P = sys.argv[1]; O = 'daily/batch-all/'; os.makedirs(O, exist_ok=True)
A = lambda path, t: f'<a href="{SITE}{path}">{t}</a>'
SEP = '<!-- wp:separator -->\n<hr class="wp-block-separator has-alpha-channel-opacity"/>\n<!-- /wp:separator -->'
OLD = {'/biodegradable-water-bottle/': '/biodegradable-bottle-in-india/', '/what-is-pla/compostable-water-bottle/': '/compostable-bottle-in-india/', '/what-is-pla/pla-water-bottle/': '/pla-bottles-in-india/',
       '/what-is-pla/plant-based-bottle/': '/plant-based-bottle-in-india/', '/what-is-pla/pla-packaging/': '/pla-packaging-in-india/'}
PARA = re.compile(r'<!-- wp:paragraph(?: \{[^\n]*?\})? -->\n<p[^>]*>(.*?)</p>\n<!-- /wp:paragraph -->', re.S)
posts, snips, checks = [], [], []
hf = {str(x['script_id']): x for x in json.load(open(f'{P}/hfcm.json'))['rows']}
def load(kind, i): d = json.load(open(f'{P}/{kind}-{i}.json')); return d, d['content']['raw']
def relink(r):
    for a, b in OLD.items(): r = r.replace(SITE + a, SITE + b)
    return r
def para(r, start, new, span=1):
    """Replace the one paragraph whose text begins with `start` (and the next span-1 paragraphs)."""
    m = [x for x in PARA.finditer(r) if text(x[1]).startswith(start)]
    assert len(m) == 1, (len(m), start)
    e = m[0]
    for _ in range(span - 1):
        n = PARA.match(r, e.end() + 2); assert n, start
        e = n
    return r[:m[0].start()] + new + r[e.end():]
def head(r, name):
    m = [x for x in re.finditer(r'<!-- wp:heading(?: \{[^\n]*?\})? -->\n<h[2-4][^>]*>(.*?)</h[2-4]>', r, re.S) if text(x[1]) == name]
    assert len(m) == 1, (len(m), name)
    return m[0]
def before(r, name, new): i = head(r, name).start(); return r[:i] + new + '\n\n' + SEP + '\n\n' + r[i:]
def rename(r, name, new): m = head(r, name); return r[:m.start(1)] + new + r[m.end(1):]
def faq(r, start='Frequently Asked Questions'):
    m = head(r, start); sch, n = faq_schema(r, r[m.start():m.end()])
    j = r.find('<h2', m.end()); j = r.rindex('<!-- wp:heading', 0, j) if j > 0 else len(r)
    return r[:j].rstrip() + '\n\n' + sch + '\n\n' + r[j:]
def table(rows):
    c = lambda x, t: ''.join(f'<{t}>{y}</{t}>' for y in x)
    return '<!-- wp:table -->\n<figure class="wp-block-table"><table class="has-fixed-layout"><thead><tr>' + c(rows[0], 'th') + '</tr></thead><tbody>' + ''.join('<tr>' + c(x, 'td') + '</tr>' for x in rows[1:]) + '</tbody></table></figure>\n<!-- /wp:table -->'
def ul(items): return '<!-- wp:list -->\n<ul class="wp-block-list">' + '\n'.join(f'<!-- wp:list-item -->\n<li>{x}</li>\n<!-- /wp:list-item -->' for x in items) + '</ul>\n<!-- /wp:list -->'
def qa(*pairs): return '\n\n'.join(h(q, 3) + '\n\n' + p(a) for q, a in pairs)
J = '\n\n'.join
SERVE = f'See how we supply {A("/hotels-restaurants/", "hotels and restaurants")}, {A("/weddings-events/", "weddings and events")} and {A("/corporate-water-supply/", "corporate offices")}, or {A("/contact/", "request a sample or quote")}.'
def product(title): return J([h(title), p(FACTS), p(COMPOST + ' ' + SERVE)])
def put(kind, i, d, r, slug, title=None, meta=None, h1=None, snip=None, name=None, clean=True):
    if clean: r = re.sub(r'\n*<!-- wp:paragraph -->\n<p></p>\n<!-- /wp:paragraph -->\s*$', '', r)
    f = f'{O}{kind[:-1]}-{i}.html'; open(f, 'w').write(r)
    x = {'page_id': i, 'kind': kind, 'src': f, 'expect_modified': d['modified'], 'url': f'{SITE}/{slug}/'}
    for k, v in (('post_title', h1), ('title', title), ('meta', meta)):
        if v: x[k] = v
    assert not title or len(title) <= 60, (len(title), title)
    assert not meta or 110 <= len(meta) <= 160, (len(meta), meta)
    posts.append(x)
    if snip: snippet(snip, crumb(slug, name), f'{SITE}/{slug}/')
def snippet(i, s, url):
    f = f'{O}snippet-{i}.html'; open(f, 'w').write(s); snips.append({'id': i, 'src': f, 'expect_sha1': hf[str(i)]['sha1']}); checks.append(url)
FAQH = 'Frequently Asked Questions'

# ---- What is PLA (page 1642)
d, r = load('pages', 1642); r = relink(r)
r = para(r, 'PLA is becoming increasingly', p('<strong>PLA (polylactic acid) is a plastic made from plant sugars, usually from corn or sugarcane.</strong> It is used for bottles, food packaging, films and 3D printing, and it is a different plastic from PET.'))
m = head(r, 'PLA Properties'); j = head(r, "PLA vs PET: What's the Difference?") if "PLA vs PET: What's the Difference?" in r else head(r, 'PLA vs PET: What’s the Difference?')
r = r[:m.end()] + '\n<!-- /wp:heading -->\n\n' + J([
    p('PLA is clear, stiff and light, and it is processed on heat like other thermoplastics. Its main limit is heat: it softens at a lower temperature than many conventional plastics.'),
    table([['Property', 'NPB-PLA™ value', 'What it means for a bottle'], ['Density', '1.24 g/cm³', 'Light compared with glass'], ['Tensile strength', '50 MPa', 'Rigid enough for a water bottle'], ['Glass transition', '60°C', 'Not for hot filling; store away from heat'], ['Melting point', '160°C', 'Can be moulded with standard plastic processes']]),
    p('These are the figures for our own ' + A('/material/', 'NPB-PLA™ bottle material') + '. Other PLA grades differ, so check the data for the product you are buying.'), SEP]) + '\n\n' + r[j.start():]
r = sub(r, 'End of lif</strong>', 'End of life</strong>')
r = sub(r, 'Can support certified industrially compostable products', 'Can process industrially compostable products')
r = sub(r, 'its specific material, product design and applicable certification.', 'evidence for that specific material and product.')
r = sub(r, 'specifically designed and certified for this pathway', 'specifically designed for this pathway')
r = sub(r, 'and, for suitable certified products,', 'and, for suitable products,')
r = sub(r, 'when designed and certified for that pathway', 'when designed for that pathway')
r = sub(r, 'Learn how PLA can be used specifically for water-bottle applications, including material performance, packaging requirements and its relationship with conventional PET.', 'See how PLA bottles compare with PET and how we supply drinking water in them.')
r = before(r, 'Frequently Asked Questions About PLA', product('Drinking Water in PLA Bottles'))
m = head(r, 'Frequently Asked Questions About PLA'); e = head(r, 'Understand PLA Before Choosing the Material')
sec = r[m.end():e.start()].replace('<!-- wp:heading -->\n<h2 class="wp-block-heading">', '<!-- wp:heading {"level":3} -->\n<h3 class="wp-block-heading">').replace('</h2>', '</h3>')
r = r[:m.end()] + sec + r[e.start():]
r = faq(r, 'Frequently Asked Questions About PLA')
put('pages', 1642, d, r, 'what-is-pla', 'What Is PLA Plastic? Polylactic Acid Explained', 'PLA (polylactic acid) is a plastic made from plant sugars such as corn or sugarcane. See how it is made, its properties, uses and limits, and PLA vs PET.', clean=False)
snippet(2, crumb('what-is-pla', 'What Is PLA?'), SITE + '/what-is-pla/')  # rewritten below without the Guide level

# ---- PLA vs PET (2929)
d, r = load('posts', 2929)
r = para(r, 'When businesses look for alternatives', p('<strong>PLA and PET are both plastics. PLA is made from plant sugars and PET mostly from fossil feedstock; PET has far wider recycling, while PLA is meant for industrial composting.</strong> Neither is better in every case.'))
r = para(r, 'At first, the choice may seem simple', p('PET is the best-known recyclable plastic, so comparing PLA with recyclable plastic usually means comparing PLA with PET.'))
r = before(r, 'What Is the Difference Between PLA and Recyclable Plastic?', J([h('PLA vs PET at a Glance'), table([['', 'PLA', 'PET'], ['Full name', 'Polylactic acid', 'Polyethylene terephthalate'], ['Usual raw material', 'Corn or sugarcane sugars', 'Fossil feedstock'], ['Is it a plastic?', 'Yes', 'Yes'], ['Recycling', 'Possible, but few dedicated systems', 'Established in many markets'], ['Composting', 'Suitable products, in industrial facilities only', 'No'], ['Heat', 'Not for hot filling', 'Standard bottles are also not for hot filling'], ['CO₂, cradle to gate*', '1.1 kg per kg (NPB-PLA™)', '3.4 kg per kg']]), p('* From our own NPB-PLA™ material data. Results for other PLA grades will differ.')]))
r = sub(r, 'depending on its formulation and certification.', 'depending on its formulation.')
r = para(r, 'At Not A PET Bottle, the focus is on', J([p(FACTS), p(COMPOST + ' ' + SERVE), p('Read more about ' + A('/pla-bottles-in-india/', 'PLA bottles in India') + ', ' + A('/npb-pla-vs-standard-pla/', 'NPB-PLA™ vs standard PLA') + ' and ' + A('/alternatives-to-plastic-water-bottles/', 'alternatives to plastic water bottles') + '.')]))
i = head(r, 'Is PLA better than recyclable plastic?').start()
r = r[:i] + qa(('What is the difference between PLA and PET?', 'They are different plastics. PLA is polylactic acid, usually made from plant sugars. PET is polyethylene terephthalate, mostly made from fossil feedstock. PET has wider recycling; suitable PLA products can be industrially composted.')) + '\n\n' + r[i:]
r = faq(r)
put('posts', 2929, d, r, 'pla-vs-recyclable-plastic', 'PLA vs PET: Is PLA Better Than Recyclable Plastic?', 'PLA vs PET compared: raw material, recycling, composting, heat and CO₂, and how to decide which plastic suits your bottled water or packaging.', 'PLA vs PET and Recyclable Plastic: Which Is Better?', 34, 'PLA vs PET')

# ---- PLA uses (2873)
d, r = load('posts', 2873); r = relink(r)
r = rename(r, 'What Is PLA Used For?', '<strong>PLA Uses and Applications</strong>')
r = para(r, 'For businesses looking specifically at this application', p('We use PLA for exactly this: see ' + A('/pla-bottles-in-india/', 'PLA bottles in India') + '.'))
r = para(r, "Not A PET Bottle's dedicated", J([p(FACTS), p(COMPOST + ' ' + SERVE)]))
r = r.replace('PLA Packaging Solutions', 'PLA Packaging in India').replace('What certifications or compliance documentation are required?', 'What compliance documents are required?')
r = faq(r)
put('posts', 2873, d, r, 'what-is-pla-used-for', 'PLA Uses: What Is PLA Used For? Common Applications', 'PLA uses explained: packaging, water bottles, food-service items, films, containers and 3D printing, with what to check for each application.', None, 19, 'PLA Uses')

# ---- PLA vs polyethylene (2884)
d, r = load('posts', 2884); r = relink(r)
r = rename(r, 'Is PLA the Same as Polyethylene?', '<strong>PLA and Polyethylene: The Short Answer</strong>')
r = para(r, 'No. PLA is not polyethylene.', p('<strong>No, PLA is not a polyethylene. PLA is polylactic acid, a polyester usually made from plant sugars. Polyethylene (PE) is a polyolefin usually made from fossil feedstock.</strong>'))
r = para(r, 'For businesses evaluating PLA packaging', p('For PLA in drinking water packaging, see ' + A('/pla-packaging-in-india/', 'PLA packaging in India') + ' and ' + A('/pla-vs-recyclable-plastic/', 'PLA vs PET') + '.'))
r = before(r, FAQH, product('Drinking Water in PLA Bottles'))
r = faq(r)
put('posts', 2884, d, r, 'is-pla-the-same-as-polyethylene', 'PLA vs Polyethylene (PE): Are They the Same?', 'PLA is not polyethylene. PLA is polylactic acid, usually made from plant sugars; polyethylene (PE) is usually fossil-based. See how the two plastics differ.', None, 20, 'PLA vs Polyethylene')

# ---- Alternatives (1665): small edits, the page already ranks
d, r = load('posts', 1665); r = relink(r)
r = para(r, "That's the space alternative polymers", J([p('That is where we fit. ' + FACTS), p(COMPOST + ' ' + SERVE)])) if "That's the space alternative polymers" in text(r) else para(r, 'That’s the space alternative polymers', J([p('That is where we fit. ' + FACTS), p(COMPOST + ' ' + SERVE)]))
r = faq(r, 'Frequently Asked Questions About Alternatives to Plastic Water Bottles')
put('posts', 1665, d, r, 'alternatives-to-plastic-water-bottles', None, None, None, 12, 'Alternatives to Plastic Water Bottles')

# ---- Plastic-free (1667): full rewrite for hotels
d, r = load('posts', 1667)
T = 'Plastic-Free and PET-Free Drinking Water Options for Luxury Hotels'
r = J([
 p('<strong>The main plastic-free drinking water options for luxury hotels are refillable glass bottles filled on site, returnable glass and metal bottles.</strong> If you need sealed, single-serve water without PET, PLA bottles are an option, but PLA is still a plastic, so they are PET-free rather than plastic-free.'),
 p('Most hotels end up with a mix: glass where staff can collect and wash it, and a sealed bottle where they cannot.'),
 h('Hotel Drinking Water Options Compared'),
 table([['Option', 'Plastic-free?', 'Works best for', 'Check first'],
  ['Refillable glass, filled on site', 'Bottle yes; check cap and seal', 'Rooms, restaurants, spas', 'Filtration, washing, staff time, breakage'],
  ['Returnable glass from a supplier', 'Bottle yes; check cap and liner', 'Fine dining, banquets', 'Weight, return trips, storage'],
  ['Aluminium bottles or cans', 'No; most have a polymer lining', 'Pool, gym, events', 'Lining, resealing, local recycling'],
  ['Cartons', 'No; usually layered with polymer', 'Grab-and-go', 'Local recycling for cartons'],
  ['PLA bottles', 'No; PET-free, plant-based plastic', 'Rooms, minibars, banquets, travel', 'Access to industrial composting']]),
 h('Plastic-Free vs PET-Free: The Difference Matters'),
 p('Plastic-free means there is no plastic anywhere in the pack, including the cap, seal, lining and label. PET-free means only that the bottle does not contain PET, the plastic used for most water bottles.'),
 p('If your sustainability policy says plastic-free, a PLA bottle does not meet it. If your goal is to stop buying single-use PET, it does. Use the exact term in guest communication, because guests and auditors may ask.'),
 h('Which Option Suits Each Part of a Hotel?'),
 h('Guest rooms', 3), p('Refillable glass looks premium and works when housekeeping can collect, wash and refill every day. Where guests expect a sealed bottle, choose returnable glass or a sealed PLA bottle.'),
 h('Restaurants and bars', 3), p('Glass is the natural fit: bottles stay on the property, staff handle them and breakage is easier to control.'),
 h('Banquets, weddings and conferences', 3), p('Numbers are high and turnaround is short. A light, sealed bottle is easier to place, move and clear than glass.'),
 h('Pool, gym and transfers', 3), p('Glass is a safety risk here. Use metal, refill points or a light bottle.'),
 h('What to Ask Before You Switch'),
 ul(['Does the claim cover the whole pack, or only the bottle body?', 'Who collects the empties, and where do they go?', 'How much staff time do washing, refilling or returns need?', 'Does the pack suit the room, the table and the banquet store?', 'Can the supplier confirm water type, pack size and delivery schedule in writing?']),
 h('PET-Free Bottled Water for Hotels from Not A PET Bottle'),
 p(FACTS), p(COMPOST + ' See ' + A('/hotels-restaurants/', 'bottled water for hotels and restaurants') + ', compare ' + A('/alternatives-to-plastic-water-bottles/', 'alternatives to plastic water bottles') + ', or ' + A('/contact/', 'request a sample or quote') + '.'),
 '<!-- wp:shortcode -->\n[gravityform id="1" title="true"]\n<!-- /wp:shortcode -->',
 h(FAQH),
 qa(('What are the best plastic-free drinking water options for luxury hotels?', 'Refillable glass filled on site and returnable glass are the strongest plastic-free options for rooms and restaurants. Check the cap, seal and label too, because these often contain plastic.'),
    ('Are PLA water bottles plastic-free?', 'No. PLA is a plastic made from plant sugars. PLA bottles are PET-free, not plastic-free.'),
    ('Are glass water bottles completely plastic-free?', 'The glass is, but the cap, liner, seal or label may not be. Ask the supplier what each part is made from.'),
    ('Are aluminium bottles plastic-free?', 'Usually not completely. Aluminium drinks packs normally have a thin polymer lining between the metal and the water.'),
    ('What should a hotel use for banquets and events?', 'A light, sealed bottle is usually the practical choice. If the aim is to avoid PET, consider PLA bottles and plan how the empties will be collected.'),
    ('Can a hotel put its own label on PET-free bottled water?', 'Yes. We supply drinking water in NPB-PLA™ bottles with your logo through our white-label water service.'))])
r = faq(r)
put('posts', 1667, d, r, 'plastic-free-water-bottles', 'Plastic-Free Drinking Water Options for Luxury Hotels', 'Compare plastic-free and PET-free drinking water options for luxury hotels: refillable glass, returnable glass, metal, cartons and PLA bottles.', T, 11, 'Plastic-Free Water Options for Hotels')

# ---- Compostable vs biodegradable vs recyclable (2889)
d, r = load('posts', 2889); r = relink(r)
r = para(r, 'When shopping for sustainable packaging', p('<strong>Compostable means a product breaks down under defined composting conditions. Biodegradable means microorganisms can break it down, but says nothing about where or how fast. Recyclable means it can be collected and made into new material.</strong>'))
r = para(r, 'Compostable. Biodegradable. Recyclable.', p('The three words are often used as if they mean the same thing. They do not.'))
r = para(r, 'They may sound similar', p('In more detail:'))
r = sub(r, 'visit Compostable Water Bottles.', 'visit ' + A('/compostable-bottle-in-india/', 'compostable water bottles') + '.') if r.count('visit Compostable Water Bottles.') == 1 else para(r, "If you're specifically researching compostable" if "If you're specifically researching compostable" in text(r) else 'If you’re specifically researching compostable', p('For bottles, see ' + A('/compostable-bottle-in-india/', 'compostable water bottles in India') + '.'))
r = sub(r, 'formulation, design, applicable certification and disposal conditions', 'formulation, design and disposal conditions')
r = before(r, FAQH, product('Which Term Applies to Our Bottles?'))
r = faq(r)
put('posts', 2889, d, r, 'compostable-vs-biodegradable-vs-recyclable', 'Compostable vs Biodegradable vs Recyclable: The Difference', None, None, 21, 'Compostable vs Biodegradable vs Recyclable')

# ---- Disposal (2935)
d, r = load('posts', 2935)
r = para(r, 'A PLA bottle may look similar', p('<strong>What happens to a PLA bottle after you throw it away depends on where it goes. In an industrial composting facility it can break down as intended. In general waste, a home compost bin or the open it should not be expected to.</strong>'))
r = sub(r, 'a certified compostable product', 'a suitable compostable product')
r = para(r, 'At Not A PET Bottle, NPB-PLA™ is positioned', J([p(FACTS), p(COMPOST + ' Tell guests and staff not to put them in PET recycling unless the local recycler accepts PLA.'), p('Read more about ' + A('/compostable-bottle-in-india/', 'compostable water bottles in India') + ', ' + A('/compostable-vs-biodegradable-vs-recyclable/', 'compostable vs biodegradable vs recyclable') + ' and ' + A('/material/', 'NPB-PLA™ bottle material') + '. ' + SERVE)]))
r = faq(r)
put('posts', 2935, d, r, 'what-happens-to-a-pla-bottle-after-you-throw-it-away', None, 'What happens to a PLA bottle after use? How industrial composting, general waste, home compost and recycling differ, and how to dispose of it properly.', None, 32, 'What Happens to a PLA Bottle After Disposal')

# ---- Sustainable water packaging (3220, classic editor)
d, _ = load('posts', 3220); s = 'sustainable-water-packaging-in-india-not-a-pet-bottle'
P_ = lambda t: f'<p>{t}</p>'; H_ = lambda t, n=2: f'<h{n}>{t}</h{n}>'; U_ = lambda x: '<ul>\n' + '\n'.join(f'<li>{y}</li>' for y in x) + '\n</ul>'
q = [('What is sustainable water packaging?', 'It is packaging chosen to cut the impact of serving water, for example by reusing bottles, recycling them, or replacing fossil-based plastic with a plant-based material. The result depends on what happens after use.'),
     ('Is PLA zero plastic water packaging?', 'No. PLA is a plant-based plastic. Our bottles contain 0% PET, but we do not call them zero plastic.'),
     ('Can PLA bottles be recycled or composted?', 'NPB-PLA™ bottles are intended for industrial composting. They are not home compostable and should not go into PET recycling unless the local recycler accepts PLA.'),
     ('What is the difference between white-label and private-label water?', 'With white-label water, our finished water carries your logo or label. With private-label water, you build your own water brand around the product.'),
     ('Do you deliver in Kerala and other states?', 'Yes. We deliver across India. Share your location and quantity and we confirm the schedule in your quote.')]
t = lambda rows: '<table>\n<thead>\n<tr>' + ''.join(f'<th>{c}</th>' for c in rows[0]) + '</tr>\n</thead>\n<tbody>\n' + '\n'.join('<tr>' + ''.join(f'<td>{c}</td>' for c in x) + '</tr>' for x in rows[1:]) + '\n</tbody>\n</table>'
ld = lambda o: '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'
body = '\n'.join([
 P_('<strong>Sustainable water packaging in India comes down to four choices: reusable glass, recyclable PET or aluminium, cartons, and plant-based PLA.</strong> The right one depends on where the water is served and what happens to the empty bottle.'),
 H_('Sustainable Water Packaging Options Compared'),
 t([['Option', 'Made from', 'After use', 'Suits'], ['Reusable glass', 'Glass', 'Washed and refilled', 'Restaurants, hotel rooms'], ['PET', 'Mostly fossil feedstock', 'Recycled where collected', 'General retail'], ['Aluminium', 'Metal, usually with a polymer lining', 'Recycled where collected', 'Events, outdoor use'], ['Carton', 'Fibre with polymer layers', 'Recycled where facilities exist', 'Grab-and-go'], ['NPB-PLA™ bottle', 'Corn and sugarcane, 0% PET', 'Industrial composting where available', 'Hotels, events, offices']]),
 H_('What Are PLA Bottles?'),
 P_('PLA is polylactic acid, a plastic made from plant sugars such as corn or sugarcane. A PLA bottle looks and handles much like a PET bottle but contains no PET. Read ' + A('/what-is-pla/', 'what PLA is') + ' or see ' + A('/pla-bottles-in-india/', 'PLA bottles in India') + '.'),
 P_(COMPOST),
 H_('What Does Zero Plastic Water Packaging Mean?'),
 P_('Zero plastic means no plastic in any part of the pack, which in practice points to refill systems and glass. PLA is a plant-based plastic, so it is a way to avoid PET, not a way to avoid all plastic. If a hotel or event policy, in Kerala or anywhere else, asks for zero plastic, check the cap, seal and label as well as the bottle.'),
 H_('Sustainable Bottled Water for Your Business'),
 P_(FACTS),
 U_([A('/hotels-restaurants/', 'Hotels and restaurants') + ': rooms, dining and banquets', A('/weddings-events/', 'Weddings and events') + ': labelled bottles for guests', A('/corporate-water-supply/', 'Corporate offices') + ': meetings, visitors and daily supply']),
 H_('How to Choose'),
 U_(['Decide what you want to change: PET use, single use, or both.', 'Check which recycling or composting service your location can use.', 'Ask what every part of the pack is made from.', 'Confirm water type, pack size and delivery schedule in the quote.']),
 H_('Frequently Asked Questions'),
 '\n'.join(H_(a, 3) + '\n' + P_(b) for a, b in q),
 H_('Request a Sample or Quote'),
 P_('Tell us your intended use, estimated quantity and delivery location. ' + A('/contact/', 'Contact us') + ' and we confirm availability, pricing and delivery.'),
 ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in q]}),
 ld(json.loads(re.search(r'>\s*(\{.*\})\s*<', crumb(s, 'Sustainable Water Packaging in India'), re.S)[1]))])
put('posts', 3220, d, body, s, 'Sustainable Water Packaging in India: Options Compared', 'Sustainable water packaging in India compared: reusable glass, PET, aluminium, cartons and PLA bottles, with what suits hotels, events and offices.', 'Sustainable Water Packaging in India: Options for Businesses')

# ---- PLA vs glass vs aluminium vs carton (2925)
d, r = load('posts', 2925)
r = para(r, "Choosing packaging for bottled water isn", p('<strong>Glass suits reuse and premium service, aluminium suits places with good recycling, cartons suit light grab-and-go packs, and PLA suits businesses that want a light, clear bottle without PET.</strong> No single material wins on everything.'))
r = para(r, 'At Not A PET Bottle, the focus is on', J([p(FACTS), p(COMPOST + ' ' + SERVE), p('Read more: ' + A('/pla-vs-recyclable-plastic/', 'PLA vs PET') + ', ' + A('/alternatives-to-plastic-water-bottles/', 'alternatives to plastic water bottles') + ' and ' + A('/material/', 'NPB-PLA™ bottle material') + '.')]))
r = para(r, 'This is why environmental comparisons should', p('Our own material data puts NPB-PLA™ at 1.1 kg CO₂ per kg against 3.4 kg for PET, cradle to gate. That covers making the material, not transport or disposal, and it is not a comparison with glass, aluminium or cartons.'))
r = faq(r)
put('posts', 2925, d, r, 'pla-vs-glass-vs-aluminium-vs-carton', None, None, None, 36, 'PLA vs Glass vs Aluminium vs Carton')

# ---- India's bottled water problem (2938)
d, r = load('posts', 2938)
r = para(r, "India's bottled-water market is growing" if "India's bottled-water market is growing" in text(r) else 'India’s bottled-water market is growing', p("<strong>India's bottled water problem is mainly a packaging problem: most bottled water is sold in single-use PET, and a bottle that is not collected and recycled becomes waste.</strong>"))
r = para(r, 'Not A PET Bottle focuses on plant-based', J([p(FACTS), p(COMPOST + ' ' + SERVE), p('Read more: ' + A('/alternatives-to-plastic-water-bottles/', 'alternatives to plastic water bottles') + ' and ' + A('/pla-vs-recyclable-plastic/', 'PLA vs PET') + '.')]))
r = sub(r, 'Certifications where relevant', 'Evidence for each claim')
r = faq(r)
put('posts', 2938, d, r, 'indias-bottled-water-problem', "India's Bottled Water Problem: Plastic Waste Explained", "India's bottled water problem explained: why single-use PET becomes waste, why recycling alone is not enough, and what hotels, events and offices can change.", 'India’s Bottled Water Problem: Plastic Waste and What Businesses Can Do', 31, "India's Bottled Water Problem")

# ---- Greenwashing (2908)
d, r = load('posts', 2908)
r = before(r, 'Is "Eco-Friendly" Bottled Water Actually Eco-Friendly?' if 'Is "Eco-Friendly" Bottled' in text(r) else 'Is “Eco-Friendly” Bottled Water Actually Eco-Friendly?', J([h('Greenwashing Examples in Bottled Water'), p('These are typical patterns, not claims by a named brand.'),
 table([['Claim on the bottle', 'Why it can mislead', 'A clearer version'], ['“Eco-friendly bottle”', 'Does not say what is better, or than what', 'Names the material and the specific benefit'], ['“100% biodegradable”', 'Leaves out where and under what conditions', 'States the conditions needed'], ['“Compostable”', 'Buyers assume a home compost bin', 'Says industrial or home composting'], ['“Recyclable”', 'Says nothing about local collection', 'Explains where it is accepted'], ['“Plant-based, so plastic-free”', 'PLA is plant-based and still a plastic', 'Says plant-based plastic with 0% PET'], ['“Carbon neutral”', 'Hides what was counted or offset', 'Links to the method and scope']])]))
r = para(r, 'The goal is to give customers something more useful', J([p('In plain terms: our bottles are plant-based plastic with 0% PET. ' + COMPOST + ' We do not call them plastic-free.'), p(FACTS), p('For a step-by-step check, read ' + A('/how-businesses-can-verify-environmental-claims-about-bottled-water-packaging/', 'how businesses can verify environmental claims') + '.')]))
r = r.rstrip() + '\n\n' + SEP + '\n\n' + h(FAQH) + '\n\n' + qa(
 ('What is an example of greenwashing in bottled water?', 'Calling a bottle “eco-friendly” or “biodegradable” without saying what it is made from, what conditions it needs or what evidence supports the claim.'),
 ('Is plant-based packaging greenwashing?', 'Not if the claim is exact. Plant-based describes the raw material. It becomes misleading when it is used to suggest the bottle is plastic-free or will break down anywhere.'),
 ('How can a business avoid greenwashing?', 'Use specific claims, state their limits and conditions, and repeat only what the supplier can support with documents.'))
r = faq(r)
put('posts', 2908, d, r, 'greenwashing-in-bottled-water', 'Greenwashing Examples in Bottled Water: How to Spot It', 'Greenwashing examples in bottled water, from vague “eco-friendly” labels to unclear compostable and carbon claims, and the questions that expose them.', None, 25, 'Greenwashing in Bottled Water')

# ---- Verify claims (3189)
d, r = load('posts', 3189)
r = para(r, 'Choosing sustainable bottled water packaging requires', p('<strong>To verify an environmental claim about bottled water packaging, identify the exact claim, ask for evidence that covers the actual product, and check that the disposal route it depends on exists where you are.</strong> Labels such as eco-friendly, plant-based, biodegradable or compostable are not proof on their own.'))
r = para(r, 'Businesses exploring alternatives to conventional packaging', p(FACTS))
r = para(r, 'Review the available material and product information', p(COMPOST + ' They are plant-based plastic, so we do not describe them as plastic-free.'))
r = para(r, 'Visit Not A PET Bottle to learn more', p(SERVE + ' For warning signs in marketing copy, read our ' + A('/greenwashing-in-bottled-water/', 'greenwashing examples in bottled water') + '.'))
r = r.replace('recognized certification', 'recognised certification').replace('issuing organization', 'issuing organisation')
put('posts', 3189, d, r, 'how-businesses-can-verify-environmental-claims-about-bottled-water-packaging', None, 'How to verify sustainable bottled water packaging claims: check the exact claim, the material, the evidence and the disposal route, with a buyer checklist.', None, 61, 'How to Verify Environmental Claims')

# ---- Trees (2906)
d, r = load('posts', 2906)
r = para(r, 'Planting a tree sounds simple.', p('<strong>Every Not A PET Bottle carton has a QR code. Scan it and a tree is planted through Grow Billion Trees, with a geo-tagged location and a Certificate of Contribution in your name.</strong> This page explains what that record shows, and what it does not.'))
r = para(r, 'Proving that the tree was actually planted', p('Planting a tree sounds simple. Proving it was planted is harder.'))
r = para(r, 'To learn more about how Not A PET Bottle approaches', J([p('See how it works, step by step, on ' + A('/impact/', 'Our Impact') + '.'), p(FACTS), p(SERVE)]))
r = faq(r)
put('posts', 2906, d, r, 'we-tracked-every-tree-we-planted', None, None, None, 24, 'How We Track Every Tree')

# ---- Material (page 42): claims only
d, r = load('pages', 42); r = relink(r)
C = '<p class="elementor-heading-title elementor-size-default">'
r = sub(r, 'Current product claim for return to soil through commercial/industrial composting.', 'Glass transition temperature: keep bottles away from high heat and do not hot-fill.')
r = sub(r, '<div class="elementor-counter-title">Compost time</div>', '<div class="elementor-counter-title">Heat limit</div>')
r = sub(r, 'data-to-value="12">12</span>\n<span class="elementor-counter-number-suffix"> weeks</span>', 'data-to-value="60">60</span>\n<span class="elementor-counter-number-suffix">°C</span>')
r = sub(r, C + '12 weeks (industrial)</p>', C + 'Industrial conditions only</p>')
r = sub(r, 'After use, PLA is collected and industrially composted — back to soil in 12 weeks.', 'After use, PLA goes to industrial composting where a facility is available. It is not home compostable.')
r = sub(r, 'Same clarity as PET. None of the consequences.', 'Clear like PET, with 0% PET.')
r = sub(r, C + 'Yesa</p>', C + 'Yes</p>')
r = sub(r, C + '~450 years</p>', C + 'No</p>'); r = sub(r, C + '12 weeks industrial*</p>', C + 'Industrial only*</p>')
r = sub(r, C + 'Sheds continuously</p>', C + 'No</p>'); r = sub(r, C + 'None</p>', C + 'No</p>')
for a, b in (('Decomposition', 'Compostable'), ('Microplastics', 'Home compostable')):
    assert r.count(C + a + '</p>') == 2, (a, r.count(C + a + '</p>')); r = r.replace(C + a + '</p>', C + b + '</p>')
k = 'Under the current material specification, the claimed industrial biodegradation period is 12 weeks.'
assert r.count(k) == 2; r = r.replace(k, 'It needs an industrial composting facility and is not home compostable.')
m = re.search(r'The current specification states a <strong>12-week industrial biodegradation</strong> claim\. This applies to the stated industrial conditions and should not be interpreted as rapid breakdown in every environment\.', r)
r = r[:m.start()] + 'Only under industrial composting conditions. It should not be expected to break down in a home compost bin, in general waste or in the open.' + r[m.end():]
put('pages', 42, d, r, 'material', clean=False)
s41 = json.loads(re.search(r'<script[^>]*>(.*?)</script>', html.unescape(hf['41']['snippet']), re.S)[1])
for n in s41['@graph']:
    if 'additionalProperty' in n: n['additionalProperty'] = [x for x in n['additionalProperty'] if x['name'] != 'Industrial biodegradation']
snippet(41, '<script type="application/ld+json">\n' + json.dumps(s41, indent=2, ensure_ascii=False) + '\n</script>\n', SITE + '/material/')

# ---- Guide hub (page 1680, automatic post list): title and meta
posts.append({'page_id': 1680, 'kind': 'pages', 'url': SITE + '/guide/', 'title': 'Eco-Friendly Packaging Guide: PLA and Bottled Water', 'meta': 'Our eco-friendly packaging guide for businesses: what PLA is, PLA vs PET, compostable claims, and how to order bottled water for hotels, events and offices.'})
def crumb2(slug, name):
    s = json.loads(re.search(r'>\s*(\{.*\})\s*<', crumb(slug, name), re.S)[1]); it = s['@graph'][0]['itemListElement']; del it[1]; it[1]['position'] = 2
    return '<script type="application/ld+json">\n' + json.dumps(s, indent=2, ensure_ascii=False) + '\n</script>\n'
snippet(40, crumb2('guide', 'Guide'), SITE + '/guide/')
open(O + 'snippet-2.html', 'w').write(crumb2('what-is-pla', 'What Is PLA?'))

# ---- Link fixes on pages already optimised (exact replacements)
def fix(kind, i, slug, pairs):
    raw = load(kind, i)[1]
    for a, b in pairs: assert raw.count(a) == 1, (i, raw.count(a), a)
    posts.append({'page_id': i, 'kind': kind, 'url': f'{SITE}/{slug}', 'replace': pairs})
H = lambda a: f'href="{SITE}{a}"'
fix('pages', 10, '', [[H('/what-is-pla/pla-water-bottle/'), H('/pla-bottles-in-india/')]])
fix('posts', 1669, 'sustainable-water-bottles/', [[H(a), H(OLD[a])] for a in ('/biodegradable-water-bottle/', '/what-is-pla/compostable-water-bottle/')])
fix('pages', 1650, 'plant-based-bottle-in-india/', [[H('/what-is-pla/compostable-water-bottle/'), H('/compostable-bottle-in-india/')], [H('/plastic-free-water-bottles/') + '>Plastic-Free Water Bottles<', H('/plastic-free-water-bottles/') + '>Plastic-Free and PET-Free Options<']])

# ---- merge batch 1, write batch.json
b1 = json.load(open('daily/batch-01/batch.json'))
red = b1['redirects'] + [
 {'id': 1673, 'kind': 'posts', 'from': SITE + '/is-bottled-water-bpa-free/', 'to': SITE + '/alternatives-to-plastic-water-bottles/'},
 {'id': 2894, 'kind': 'posts', 'from': SITE + '/how-to-choose-a-pla-bottle-supplier-7-questions-to-ask/', 'to': SITE + '/finding-pla-bottle-manufacturers-in-india-a-comprehensive-guide/'}]
json.dump({'posts': b1['posts'] + posts, 'hfcm': {'apply': b1['hfcm']['apply'] + snips, 'check': b1['hfcm']['check'] + checks}, 'redirects': red}, open(O + 'batch.json', 'w'), indent=1, ensure_ascii=False)
for x in b1['posts'] + posts:
    print(x['page_id'], len(x.get('title', '')), len(x.get('meta', '')), x['url'].replace(SITE, ''))

"""Builds the 12 January hotels page from fresh copies: python3 growth/build_hotels.py <prep dir>"""
import json, sys
from common import *
D = sys.argv[1]; d = json.load(open(f'{D}/pages-3511.json')); r = one_h1(d['content']['raw'])
a = r.index('<p>Guests notice the water bottle on the bedside'); a = r.rindex('<!-- wp:paragraph -->', 0, a); b = r.index('</div>\n<!-- /wp:column -->', a)
r = r[:a] + P('Not A PET Bottle supplies <strong>bottled water for hotels and restaurants</strong>, filled and sealed in PLA bottles with 0% PET. Choose packaged drinking water or natural mineral water, under our label or with your own logo.') \
  + P('Tell us your room count or covers, how often you restock and your city, and we will send a quote.').rstrip() + r[b:]
pdw, nmw = f'<a href="{S}/our-products/packaged-drinking-water/">Packaged drinking water</a>', f'<a href="{S}/our-products/natural-mineral-water/">natural mineral water</a>'
order = H('Your Order at a Glance') + table(['What you decide', 'What we offer'], [['Water', f'{pdw} or {nmw}'], ['Bottle', 'Plant-based NPB-PLA™, 0% PET, 1 litre'], ['Pack', '12 bottles'], ['Label', 'Ours, or your hotel or restaurant logo'],
  ['Before production', 'Label proof, and a finished sample if you want one'], ['Supply', 'One-off or a regular schedule for each property'], ['Delivery', 'Across India'], ['Minimum order and lead time', 'Confirmed with your quote']]) + SEP
use = H('Where Hotels Use It') + table(['Area', 'How it works', 'What to plan'], [
  ['Guest rooms', 'Complimentary water with your logo beside the bed or minibar', 'Bottles per occupied room, and the restock day'], ['Restaurants and cafés', 'Sealed table water opened in front of the diner', 'Covers per day, and chiller space for 1 litre bottles'],
  ['Banquets and weddings', 'Water on tables or at serving points', 'Guest count, and a label for the event if you want one'], ['Conferences', 'One bottle per table or per delegate', 'Number of halls and sessions'], ['Spa and gym', 'Chilled water at reception', 'Daily footfall']])
a = r.index('<!-- wp:heading -->\n<h2 class="wp-block-heading">Where It Fits in Your Property</h2>'); b = r.index('<!-- wp:columns {"className":"napb-imgs"} -->')
r = r[:a] + order + use + r[b:]
est = H('How to Estimate Your Monthly Quantity') + P('Multiply your rooms by your average occupancy, by the bottles you place in each room per night, and by 30. A 60-room hotel at 70% occupancy that places one bottle a night needs about 1,260 bottles a month, or 105 packs of 12. Add restaurant and banquet use separately.') \
  + P(f'Our <a href="{S}/how-to-calculate-your-businesss-bottled-water-requirements/">bottled water calculator guide</a> covers offices and events too.') + SEP
m = H('Your Brand on the Bottle').rstrip(); r = sub(r, m, est + m)
guest = H('What to Tell Guests') + P('Keep the wording short and exact. You can use this on a room card:') + QUOTE('This water comes in a plant-based PLA bottle with 0% PET. PLA is industrially compostable and needs an industrial composting facility. Please leave the empty bottle in your room so our team can sort it.') \
  + P('Use the last line only if your housekeeping team keeps PLA separate from PET. The two should not be mixed.') + SEP
m = H('Supply and Ordering').rstrip(); r = sub(r, m, guest + m)
r = add_faq(r, 'Can a hotel group order for several properties?', [
  ('How many water bottles does a hotel need per room?', 'It depends on your service standard. Start with the number you place per occupied room each night, then multiply it by occupied rooms for the month.'),
  ('Can each property in a group have its own label?', 'Tell us how many designs you need when you ask for a quote. Each design needs its own proof.'),
  ('Can a banquet or wedding have its own label?', f'Yes, through our <a href="{S}/white-label-water/">white label service</a>. Share the event date early so there is time for the proof.')])
check(r); open('growth/2027-01-12/page-3511.html', 'w', encoding='utf-8').write(r)
links = [(51, 'pages', '/our-products/', [[f'<a href="{S}/hotels-restaurants/">Water for hotels →</a>', f'<a href="{S}/hotels-restaurants/">Bottled water for hotels →</a>']]),
  (3127, 'posts', '/private-label-pla-bottled-water-how-businesses-can-build-their-own-brand/', [['<p>Hotels may explore branded bottled water as part of the guest experience.', f'<p>Hotels may explore branded bottled water as part of the guest experience. We supply <a href="{S}/hotels-restaurants/">hotel water bottles with your logo</a>.']])]
for i, k, u, rep in links:
    for x, _ in rep: assert json.load(open(f'{D}/{k}-{i}.json'))['content']['raw'].count(x) == 1, (i, x)
save([{'page_id': 3511, 'src': 'growth/2027-01-12/page-3511.html', 'expect_modified': d['modified'], 'post_title': 'Bottled Water for Hotels and Restaurants, with Your Logo', 'url': S + '/hotels-restaurants/'}]
  + [{'page_id': i, 'kind': k, 'url': S + u, 'replace': rep} for i, k, u, rep in links], 'growth/2027-01-12/apply.json')

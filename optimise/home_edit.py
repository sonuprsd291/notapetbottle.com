import json,re,sys
c=json.load(open('/home/claude/audit/raw/page-10.json'))['content']['raw']
orig=c
def rep(old,new,count=1):
    global c
    n=c.count(old); assert n==count,(old[:60],n); c=c.replace(old,new)
# 1 spam link block
s=c.find('<!-- wp:group {"className":"elementor-element elementor-element-adaab5c8')
e=c.find('<!-- /wp:group -->',c.find('casinotest2.com'))+len('<!-- /wp:group -->')
assert 0<s<e; c=c[:s]+c[e:].lstrip('\n')
# 3 H1 + subline
rep('Not A PET Bottle — Sustainable PLA Water Packaging</h1>','Eco-Friendly Bottled Water in PLA Bottles, Labelled for Your Business</h1>')
rep('Because the Earth matters more. <br/>Pure water in plant-based, fully recyclable packaging —<br/> designed to leave nothing behind.',
    'Packaged drinking water and natural mineral water in plant-based, industrially compostable PLA bottles, carrying your label.<br/> For hotels, restaurants, weddings, events and offices across India.')
# 4 buttons + eyebrow
rep('href="https://www.notapetbottle.com/our-products/">\n<span class="elementor-button-content-wrapper">\n<span class="elementor-button-text">Shop the bottle</span>',
    'href="https://www.notapetbottle.com/contact/">\n<span class="elementor-button-content-wrapper">\n<span class="elementor-button-text">Request a sample</span>')
rep('href="https://www.notapetbottle.com/impact/">\n<span class="elementor-button-content-wrapper">\n<span class="elementor-button-text">Our impact</span>',
    'href="https://www.notapetbottle.com/white-label-water/">\n<span class="elementor-button-content-wrapper">\n<span class="elementor-button-text">How white-label works</span>')
rep('[Shop] / 02 products','[Range] / 02 waters')
# 5 marquee
c,n1=re.subn(r'(\s*)Carbon Negative Bottling(\s*)',r'\1Industrially Compostable\2',c)
c,n2=re.subn(r'(\s*)100% Compostable(\s*)',r'\1Your Label on Every Bottle\2',c)
assert n1==2 and n2==2,(n1,n2)
# 8 product cards
rep('Everyday drinking water in NPB-PLA™ packaging with 0% PET.</p>',
    'Everyday drinking water in NPB-PLA™ packaging with 0% PET, filled and labelled with your brand. <a href="https://www.notapetbottle.com/our-products/packaged-drinking-water/">Packaged drinking water supplier →</a></p>')
rep('Natural mineral water in NPB-PLA™ packaging with 0% PET.</p>',
    'Natural mineral water in NPB-PLA™ packaging with 0% PET, filled and labelled with your brand. <a href="https://www.notapetbottle.com/our-products/natural-mineral-water/">Natural mineral water supplier →</a></p>')
# 7 plastic-free card -> PLA bottles
rep('<h4 class="wp-block-heading">Plastic-Free Water Bottles</h4>','<h4 class="wp-block-heading">PLA Bottles in India</h4>')
rep('<p>Understand what “plastic-free” actually means — and why PET-free and plastic-free aren’t the same claim.</p>',
    '<p>How PLA bottles compare with PET for filled water, and what “industrially compostable” really means.</p>')
rep('<p><a href="https://www.notapetbottle.com/plastic-free-water-bottles/"><strong>Explore Plastic-Free Water Bottles →</strong>&nbsp;</a></p>',
    '<p><a href="https://www.notapetbottle.com/pla-bottles-in-india/"><strong>Explore PLA Bottles →</strong>&nbsp;</a></p>')
# 6 Who we supply: copy of section 5148942 placed before it
s=c.find('<!-- wp:group {"className":"elementor-element elementor-element-5148942')
nx=c.find('<!-- wp:group {"className":"elementor-element elementor-element-962f477')
sec=c[s:nx]
assert sec.count('Explore Water Packaging Differently')==1
t0=sec.find('<!-- wp:heading {"level":5} -->'); t1=sec.find('</div>',sec.find('Compare Alternatives'))
cards=[('White-Label Water','Your brand on packaged drinking water or mineral water in PLA bottles, from artwork approval to delivery.','/white-label-water/','Explore white-label water →'),
 ('Hotels &amp; Restaurants','Room, restaurant and banquet water in your own labelled PLA bottles instead of PET.','/hotels-restaurants/','Water for hotels →'),
 ('Weddings &amp; Events','Personalised bottled water for weddings, conferences and brand activations.','/weddings-events/','Water for events →'),
 ('Corporate Offices','Sealed, branded bottled water for meetings, reception and corporate events.','/corporate-water-supply/','Water for offices →')]
body=''
for i,(h,p,u,l) in enumerate(cards):
    body+=f'<!-- wp:heading {{"level":4}} -->\n<h4 class="wp-block-heading">{h}</h4>\n<!-- /wp:heading -->\n\n<!-- wp:paragraph -->\n<p>{p}</p>\n<!-- /wp:paragraph -->\n\n<!-- wp:paragraph -->\n<p><a href="https://www.notapetbottle.com{u}"><strong>{l}</strong>&nbsp;</a></p>\n<!-- /wp:paragraph -->'+('\n\n' if i<3 else '')
new=sec[:t0]+body+sec[t1:]
new=new.replace('Explore Water Packaging Differently','Who We Supply')
new=new.replace('Not-A-Pet-Bottle-Natural-Mineral-Water-1000ml-Holding-in-Air','Not-A-Pet-Bottle-Natural-Mineral-Water-1000ml-On-Shelf-e1787382326538')
new=re.sub(r'alt="Not A Pet Bottle - Natural Mineral Water 1000ml - Holding in Air - PLA Water Bottle"','alt="Labelled natural mineral water in a PLA bottle for hotels and events"',new)
new=re.sub(r' srcset="[^"]*"','',new)
c=c[:s]+new+c[s:]
assert 'casinotest2' not in c and c.count('Who We Supply')==1
open('page-10-new.html','w').write(c)
print(len(orig),len(c))

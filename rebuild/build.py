import json, html, sys
out=[]
def b(name, inner, attrs=None):
    a=(' '+json.dumps(attrs,separators=(',',':'))) if attrs else ''
    return f'<!-- wp:{name}{a} -->\n{inner}\n<!-- /wp:{name} -->'
def h(level, text, cls=None):
    attrs={'level':level} if level!=2 else {}
    if cls: attrs['className']=cls
    c=f' class="wp-block-heading{(" "+cls) if cls else ""}"'
    return b('heading', f'<h{level}{c}>{text}</h{level}>', attrs or None)
def p(t): return b('paragraph', f'<p>{t}</p>')
def ul(items):
    lis='\n'.join(b('list-item', f'<li>{i}</li>') for i in items)
    return b('list', f'<ul class="wp-block-list">{lis}</ul>')
def table(head, rows):
    th=''.join(f'<th>{x}</th>' for x in head)
    tr=''.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>' for r in rows)
    return b('table', f'<figure class="wp-block-table"><table class="has-fixed-layout"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></figure>', {'hasFixedLayout':True})
def btn(text, href='#form'):
    inner=b('button', f'<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="{href}">{text}</a></div>')
    return b('buttons', f'<div class="wp-block-buttons">{inner}</div>')
def sep(): return b('separator', '<hr class="wp-block-separator has-alpha-channel-opacity"/>')
def group(inner, cls, anchor=None, tag='div'):
    attrs={'className':cls,'layout':{'type':'default'}}
    if anchor: attrs['anchor']=anchor
    if tag!='div': attrs['tagName']=tag
    idattr=f' id="{anchor}"' if anchor else ''
    return b('group', f'<{tag}{idattr} class="wp-block-group {cls}">{inner}</{tag}>', attrs)
def cols(parts, cls=None):
    inner='\n'.join(b('column', f'<div class="wp-block-column" style="flex-basis:{w}">{c}</div>', {'width':w}) for w,c in parts)
    attrs={'className':cls} if cls else None
    return b('columns', f'<div class="wp-block-columns{(" "+cls) if cls else ""}">{inner}</div>', attrs)
def img(src, alt):
    return b('image', f'<figure class="wp-block-image size-large"><img src="{src}" alt="{html.escape(alt)}"/></figure>', {'sizeSlug':'large'})
def sc(s): return b('shortcode', s)
def raw(s): return b('html', s)
J='\n\n'.join
FORM='[gravityform id="1" title="false" description="false" ajax="true"]'
U='https://www.notapetbottle.com/wp-content/uploads/2026/08/'
css=open(sys.argv[1]).read()

hero=cols([('60%', J([
  h(1,'PLA Bottles in India for Businesses'),
  h(2,'PLA Bottle Supplier for Bulk, Custom &amp; Private-Label Requirements','napb-sub'),
  p('Looking for <strong>PLA bottles for commercial use</strong>? Not A PET Bottle provides PLA-based bottle solutions for businesses sourcing packaging for packaged drinking water, hospitality, events, retail and private-label applications.'),
  p('Requirements can be evaluated around <strong>bottle capacity, format, quantity, branding, application and delivery</strong>.'),
  p('Whether you need a standard bottle or a customised format, share your requirements and we can evaluate the appropriate solution for your project.'),
  ])),
  ('40%', group(J([h(3,'Looking for a PLA Water Bottle Solution?','has-text-align-center'), sc(FORM)]),'napb-card napb-hero-form'))
], 'napb-hero')

secs=[]
secs.append(J([h(2,'Need PLA Bottles for a Commercial Order?'),
  cols([('50%',img(U+'Not-A-Pet-Bottle-Natural-Mineral-Water-1000ml-In-Ice-1024x1024.webp','Not A Pet Bottle - Natural Mineral Water 1000ml - In Ice - PLA Water Bottle')),
        ('50%',img(U+'Not-A-Pet-Bottle-Natural-Mineral-Water-1000ml-at-Beach.webp','Not A Pet Bottle - Natural Mineral Water 1000ml - at Beach - PLA Bottle'))],'napb-imgs'),
  p('A commercial bottle requirement starts with the application, required quantity and final bottle specification.'),
  table(['Requirement','Details'],[['<strong>Bottle Format</strong>','Standard or customised'],['<strong>Capacity</strong>','Required volume'],['<strong>Quantity</strong>','Initial or recurring order'],['<strong>Application</strong>','Water, beverage, hospitality, events or retail'],['<strong>Branding</strong>','Label or private-label requirement'],['<strong>Closure</strong>','Required configuration'],['<strong>Packaging</strong>','Commercial packing requirement'],['<strong>Delivery</strong>','Destination and required timeline']]),
  p('The more complete the requirement, the easier it is to evaluate the appropriate bottle specification and commercial route.'),
  p('For recurring orders, you can also provide your expected monthly or annual requirement for supply planning.'),
  btn('Share Your Requirement')]))
secs.append(J([h(2,'Which PLA Bottle Fits Your Application?'),
  p('PLA bottles can be evaluated for a range of commercial environments, including <strong>packaged drinking water, hotels, resorts, restaurants, cafés, corporate requirements, conferences, exhibitions, weddings, retail and private-label products</strong>.'),
  p('The application can influence the bottle specification.'),
  p('For example, a hospitality requirement may focus on presentation, capacity and branding, while a large event may place greater emphasis on volume, delivery scheduling and distribution.'),
  p('For retail products, bottle design, labelling and brand presentation can become more important. Private-label projects may require the bottle and branding to be developed together.'),
  p('The finished bottle should therefore be evaluated according to the <strong>actual product, filling process, storage conditions and intended market</strong>.')]))
secs.append(J([h(2,'Want a Custom PLA Bottle for Your Brand?'),
  p('A custom bottle can be considered when an existing format does not match your required capacity, shape or brand presentation.'),
  p('Depending on production capability, customisation may include:'),
  ul(['Bottle capacity','Bottle shape','Dimensions','Bottle weight','Closure configuration','Branding','Labelling','Packaging']),
  p('A typical development route can follow:'),
  p('<strong>Requirement → Specification → Design → Sample → Approval → Production</strong>'),
  p('Where applicable, a sample can be reviewed before committing to production. Custom projects may require tooling or additional development, which can influence the final <strong>MOQ, unit cost and production timeline</strong>.'),
  p('If you already have a packaging brief, bottle design or target specification, provide it with your enquiry.'),
  btn('Discuss a Custom PLA Bottle')]))
secs.append(J([h(2,'Building a Private-Label Water Brand?'),
  p('Private-label projects bring the bottle and brand requirements together as one commercial specification.'),
  p('A typical structure is:'),
  p('<strong>Bottle → Water/Beverage → Branding → Label → Packaging</strong>'),
  table(['Component','Requirement'],[['<strong>Product</strong>','Water or beverage'],['<strong>Bottle</strong>','Capacity and format'],['<strong>Brand</strong>','Logo and visual identity'],['<strong>Label</strong>','Product information and design'],['<strong>Quantity</strong>','Initial or recurring volume'],['<strong>Packaging</strong>','Required commercial format']]),
  p('This is suitable for businesses developing branded bottled-water or beverage products around their own identity.'),
  btn('Discuss Private-Label Requirements')]))
secs.append(J([h(2,'What PLA Bottle Sizes &amp; Specifications Can You Order?'),
  p('Available bottle sizes depend on the current production range and the requirements of the project.'),
  p('The specification may include:'),
  ul(['Capacity','Bottle format','Shape','Dimensions','Weight','Closure','Branding','Labelling','Packaging']),
  p('For a specific requirement, provide the desired capacity and application so the appropriate format can be evaluated.'),
  p('If you already have a technical specification or reference bottle, that information can also be shared during the enquiry.')]))
secs.append(J([h(2,'What Will Your PLA Bottle Order Cost?'),
  p('PLA bottle pricing depends on the finished specification and order requirements rather than one fixed price.'),
  p('Factors that can affect the quotation include:'),
  p('<strong>Bottle capacity → Bottle weight → Design → Quantity → Customisation → Branding → Closure → Packaging → Delivery</strong>'),
  p('MOQ can also vary according to the bottle format, production requirements and whether the project requires custom tooling or development.'),
  p('For a useful quotation, provide your <strong>capacity, quantity, application, customisation requirements and delivery location</strong>.'),
  p('For recurring supply, include your expected monthly or annual volume.'),
  btn('Get PLA Bottle Pricing')]))
secs.append(J([h(2,'Need Samples, Production &amp; Delivery Before Placing the Order?'),
  p('For commercial projects, the process can be planned from the initial requirement through to delivery.'),
  p('A typical route is:'),
  p('<strong>Requirement → Specification → Sample, where applicable → Approval → Production → Delivery</strong>'),
  p('Sample availability depends on the selected bottle and project requirements.'),
  p('Production lead time depends on factors such as <strong>bottle specification, quantity, customisation, tooling and production scheduling</strong>.'),
  p('The final timeline should therefore be confirmed against the actual bottle requirement rather than using a generic lead time.')]))
secs.append(J([h(2,'Is the Bottle Suitable for Your Water Product?'),
  p('A PLA bottle intended for drinking water needs to be evaluated against the <strong>specific material formulation, finished-bottle design, filling conditions and intended market</strong>.'),
  p('For businesses selling packaged drinking water, relevant considerations can include:'),
  ul(['Finished-bottle specification','Food-contact requirements','Filling conditions','Storage conditions','Distribution environment','Required shelf life','Applicable product documentation']),
  p('Natural mineral water applications may have additional requirements, so suitability should be confirmed for the specific finished product rather than assumed from the material name alone.'),
  p('Hot-fill applications also require separate evaluation because heat performance depends on the specific PLA formulation and bottle design.')]))
secs.append(J([h(2,'PLA or PET: Which Bottle Material Fits Your Requirement?'),
  p('PLA and PET are different polymers with different material characteristics.'),
  table(['Factor','PLA','PET'],[['<strong>Polymer</strong>','Polylactic acid','Polyethylene terephthalate'],['<strong>Category</strong>','Commonly classified as bioplastic','Conventional plastic'],['<strong>Feedstock</strong>','Can be derived from renewable biological sources','Commonly fossil-derived'],['<strong>Performance</strong>','Grade and design dependent','Established across many applications'],['<strong>Recycling</strong>','Depends on material and available infrastructure','Established in many recycling systems'],['<strong>Composting</strong>','Product and conditions dependent','Not generally compostable']]),
  p('The appropriate material depends on the intended application, performance requirements, commercial considerations and available end-of-life pathway.'),
  p('For the broader material explanation, see <strong><a href="https://www.notapetbottle.com/what-is-pla/">What Is PLA?</a></strong>.')]))
faq=[('Who supplies PLA bottles for commercial orders?','PLA bottle supply depends on the required bottle specification, quantity, application and production requirements. Not A PET Bottle provides PLA-based bottle solutions for commercial requirements.'),
('Do you manufacture PLA bottles?','Not A PET Bottle provides PLA-based water bottle solutions for commercial applications. Manufacturing and supply arrangements depend on the specific bottle, quantity and production requirements.'),
('Can I buy PLA bottles in bulk or wholesale?','Yes. Bulk and wholesale requirements can be evaluated according to the bottle specification, quantity, customisation and delivery requirements.'),
('What is the MOQ for PLA bottles?','MOQ depends on the bottle format, production requirements and whether the order uses a standard or customised configuration. The applicable MOQ can be confirmed for the specific requirement.'),
('What is the price of a PLA bottle?','Pricing depends on factors including capacity, weight, design, quantity, branding, closure, packaging and delivery. A quotation based on your required specification provides the relevant commercial price.'),
('Can I get a PLA bottle sample before ordering?','Sample availability depends on the bottle specification and project requirements. Sample evaluation can be discussed before proceeding with a larger order where applicable.'),
('Can PLA bottles be customised or made private label?','Customisation may include bottle format, capacity, shape, branding, labelling and closure configuration, subject to production capability. Private-label requirements can be evaluated according to the complete bottle and branding specification.'),
('Are PLA bottles suitable for drinking water and natural mineral water?','Suitability depends on the finished bottle, material formulation, intended product, filling conditions and applicable requirements. Natural mineral water applications should be evaluated against the requirements of the specific finished product.'),
('What is the lead time and shelf life of a PLA water bottle?','Lead time depends on the bottle specification, order quantity, customisation, tooling and production schedule. Shelf life depends on the finished bottle, closure, water product, storage conditions and distribution environment and should be validated for the specific product.')]
secs.append(J([h(2,'Questions Businesses Ask Before Ordering PLA Bottles')]+[J([h(3,q,'napb-faq-q'),p(a)]) for q,a in faq]))
secs.append(J([h(2,'Ready to Source PLA Bottles for Your Business?'),
  h(3,'Share Your Requirement With Not A PET Bottle','napb-faq-q'),
  p('Whether you need <strong>bulk PLA bottles, custom bottle development, private-label packaging or recurring commercial supply</strong>, start with your actual requirement.'),
  p('Send us the <strong>bottle capacity, quantity, application, customisation requirements, delivery location and expected timeline</strong>.'),
  p('Our team can then evaluate the appropriate bottle specification and commercial supply arrangement for your project.'),
  btn('Request a PLA Bottle Quote')]))
main=J([J([s, sep()]) for s in secs])
links=[('What is PLA?','what-is-pla'),('PLA Bottles in India','pla-bottles-in-india'),('PLA Packaging in India','pla-packaging-in-india'),('Bioplastic Bottles in India','bioplastic-bottles-in-india'),('Plant Based Bottle In India','plant-based-bottle-in-india'),('Compostable Bottles in India','compostable-bottle-in-india')]
side=group(J([
  group(J([h(3,'Information'), ul([f'<a href="https://www.notapetbottle.com/{s}/">{t}</a>' for t,s in links]).replace('<!-- wp:list -->','<!-- wp:list {"className":"napb-links"} -->').replace('class="wp-block-list"','class="wp-block-list napb-links"')]),'napb-card'),
  group(J([h(3,'Get In Touch'), p('Tell us your application and requirements to discuss the right packaging approach.'), sc(FORM)]),'napb-card','form'),
]),'napb-side')
body=cols([('70%',main),('30%',side)],'napb-body')
page=J([raw('<style>\n'+css+'\n</style>'), group(J([hero, sep(), body]),'napb napb-page')])
print(page)

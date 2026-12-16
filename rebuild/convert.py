"""Convert an Elementor page (REST context=edit JSON) of the NAPB landing template into core block markup."""
import json, sys, re, html as H
from bs4 import BeautifulSoup, NavigableString, Comment
def b(name, inner, attrs=None):
    a=(' '+json.dumps(attrs,separators=(',',':'),ensure_ascii=False)) if attrs else ''
    return f'<!-- wp:{name}{a} -->\n{inner}\n<!-- /wp:{name} -->'
def h(level, text, cls=None):
    attrs={'level':level} if level!=2 else {}
    if cls: attrs['className']=cls
    c=f' class="wp-block-heading{(" "+cls) if cls else ""}"'
    return b('heading', f'<h{level}{c}>{text}</h{level}>', attrs or None)
def p(t): return b('paragraph', f'<p>{t}</p>')
def lst(items, ordered=False, cls=None):
    tag='ol' if ordered else 'ul'
    lis='\n'.join(b('list-item', f'<li>{i}</li>') for i in items)
    attrs={}
    if ordered: attrs['ordered']=True
    if cls: attrs['className']=cls
    return b('list', f'<{tag} class="wp-block-list{(" "+cls) if cls else ""}">{lis}</{tag}>', attrs or None)
def table_html(t):
    return b('table', f'<figure class="wp-block-table"><table class="has-fixed-layout">{t}</table></figure>', {'hasFixedLayout':True})
def btn(text, href):
    inner=b('button', f'<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="{H.escape(href)}">{text}</a></div>')
    return b('buttons', f'<div class="wp-block-buttons">{inner}</div>')
def sep(): return b('separator', '<hr class="wp-block-separator has-alpha-channel-opacity"/>')
def group(inner, cls, anchor=None):
    attrs={'className':cls,'layout':{'type':'default'}}
    if anchor: attrs['anchor']=anchor
    idattr=f' id="{anchor}"' if anchor else ''
    return b('group', f'<div{idattr} class="wp-block-group {cls}">{inner}</div>', attrs)
def cols(parts, cls=None):
    inner='\n'.join(b('column', f'<div class="wp-block-column" style="flex-basis:{w}">{c}</div>', {'width':w}) for w,c in parts)
    return b('columns', f'<div class="wp-block-columns{(" "+cls) if cls else ""}">{inner}</div>', {'className':cls} if cls else None)
def img(src, alt, iid=None):
    attrs={'sizeSlug':'large'}
    cls=''
    if iid: attrs['id']=iid; cls=f' class="wp-image-{iid}"'
    return b('image', f'<figure class="wp-block-image size-large"><img src="{src}" alt="{H.escape(alt or "")}"{cls}/></figure>', attrs)
def sc(s): return b('shortcode', s)
def raw(s): return b('html', s)
J='\n\n'.join
REDIR={'/what-is-pla/plant-based-bottle/':'https://www.notapetbottle.com/plant-based-bottle-in-india/','/what-is-pla/bioplastic-bottle/':'https://www.notapetbottle.com/bioplastic-bottles-in-india/'}
FORM='[gravityform id="1" title="false" description="false" ajax="true"]'
INFO=[('What is PLA?','what-is-pla'),('PLA Bottles in India','pla-bottles-in-india'),('PLA Packaging in India','pla-packaging-in-india'),('Bioplastic Bottles in India','bioplastic-bottles-in-india'),('Plant Based Bottle In India','plant-based-bottle-in-india'),('Compostable Bottles in India','compostable-bottle-in-india')]

def clean_inline(el):
    for t in el.find_all(True):
        keep={k:v for k,v in t.attrs.items() if k in ('href','target','rel','src','alt','colspan','rowspan')}
        t.attrs=keep
    for c in el.find_all(string=lambda s:isinstance(s,Comment)): c.extract()
    s=el.decode_contents().strip()
    s=s.replace('\xa0',' ').strip()
    return s
def html_to_blocks(htm, faq=False):
    soup=BeautifulSoup(htm,'html.parser'); out=[]
    def handle(node):
        if isinstance(node,NavigableString):
            if node.strip(): out.append(p(H.escape(node.strip(),quote=False)))
            return
        tag=node.name
        if tag=='p':
            s=clean_inline(node)
            if s and s not in ('&nbsp;',): out.append(p(s))
        elif tag in ('h1','h2','h3','h4','h5','h6'):
            s=clean_inline(node); s=re.sub(r'^<strong>(.*)</strong>$',r'\1',s)
            lvl=int(tag[1]);
            if s: out.append(h(lvl,s,'napb-faq-q' if lvl>=3 else None))
        elif tag in ('ul','ol'):
            items=[clean_inline(li) for li in node.find_all('li',recursive=False)]
            out.append(lst([i for i in items if i], tag=='ol'))
        elif tag=='table':
            for t in node.find_all(True): t.attrs={k:v for k,v in t.attrs.items() if k in ('colspan','rowspan','href')}
            out.append(table_html(node.decode_contents()))
        elif tag in ('div','section','figure','span'):
            for c in node.children: handle(c)
        elif tag=='br': pass
        else:
            s=clean_inline(node)
            if s: out.append(p(s))
    for c in soup.children: handle(c)
    return out

def widget_blocks(w):
    t=w['widgetType']; s=w['settings']
    if t=='heading':
        lvl=int(str(s.get('header_size','h2')).lstrip('h') or 2) if str(s.get('header_size','h2')).startswith('h') else 2
        return [h(lvl, H.escape(s.get('title',''),quote=False))]
    if t=='text-editor': return html_to_blocks(s.get('editor',''))
    if t=='button':
        url=(s.get('link') or {}).get('url') or '#form'
        if url.startswith('#elementor-action') or not url: url='#form'
        url=REDIR.get(url.replace('https://www.notapetbottle.com','').replace('https://notapetbottle.com',''), url)
        return [btn(H.escape(s.get('text',''),quote=False), url)]
    if t=='image':
        im=s.get('image') or {}
        return [img(im.get('url'), im.get('alt'), im.get('id'))] if im.get('url') else []
    if t=='divider': return [sep()]
    if t=='shortcode': return [sc(FORM)]
    if t=='nav-menu':
        return [lst([f'<a href="https://www.notapetbottle.com/{sl}/">{tx}</a>' for tx,sl in INFO], cls='napb-links')]
    print('UNHANDLED', t, file=sys.stderr); return []

def walk(n):
    """Flatten a container into blocks; containers holding only images become an image row."""
    if n.get('elType')=='widget': return widget_blocks(n)
    kids=n.get('elements',[])
    if kids and all(k.get('widgetType')=='image' for k in kids):
        return [cols([(f'{100/len(kids):g}%', widget_blocks(k)[0]) for k in kids],'napb-imgs')]
    out=[]
    for k in kids: out+=walk(k)
    return out

def has_form(n): return 'gravityform' in json.dumps(n)
def convert(page):
    d=json.loads(page['meta']['_elementor_data'])
    hero, body = d[0], d[1]
    hk=hero['elements']
    form_c=[k for k in hk if has_form(k)][0]; text_c=[k for k in hk if not has_form(k)][0]
    form_blocks=walk(form_c)
    form_blocks=[x.replace('<!-- wp:heading {"level":3} -->\n<h3 class="wp-block-heading">','<!-- wp:heading {"level":3,"className":"has-text-align-center"} -->\n<h3 class="wp-block-heading has-text-align-center">',1) for x in form_blocks]
    text_blocks=walk(text_c)
    if text_blocks and 'wp:separator' in text_blocks[-1]: text_blocks=text_blocks[:-1]
    heroB=cols([('60%',J(text_blocks)),('40%',group(J(form_blocks),'napb-card napb-hero-form'))],'napb-hero')
    bk=body['elements']
    side_c=[k for k in bk if 'nav-menu' in json.dumps(k)][0]; main_cs=[k for k in bk if k is not side_c]
    main=[]
    for mc in main_cs:
        for sect in mc['elements']:
            bl=walk(sect)
            if not bl: continue
            main.append(J(bl))
            if 'wp:separator' not in bl[-1] and 'wp:heading' in J(bl): main.append(sep())
    cards=[]
    for card in side_c['elements']:
        bl=walk(card)
        anchor='form' if has_form(card) else None
        cards.append(group(J(bl),'napb-card',anchor))
    side=group(J(cards),'napb-side')
    bodyB=cols([('70%',J(main)),('30%',side)],'napb-body')
    css=open(sys.argv[2]).read()
    return J([raw('<style>\n'+css+'\n</style>'), group(J([heroB, sep(), bodyB]),'napb napb-page')])
if __name__=='__main__':
    page=json.load(open(sys.argv[1])); print(convert(page))

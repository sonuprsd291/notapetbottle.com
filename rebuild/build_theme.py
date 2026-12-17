"""Build the Elementor-free theme parts (header, footer, popup, single, archive) for notapetbottle.com.
Frozen markup comes from the public Elementor HTML; CSS is filtered to the classes used."""
import re, os, sys, json
from bs4 import BeautifulSoup
import tinycss2
H2='/home/claude/html2'; CSSD=H2+'/css'; OUT='/home/claude/gen/mu/napb-theme'
os.makedirs(OUT, exist_ok=True)
post=open(H2+'/post.html').read(); guide=open(H2+'/guide.html').read()
def cut(h, start_pat, end_pat):
    a=h.find(start_pat); b=h.find(end_pat, a+10); assert a>0 and b>a, start_pat; return h[a:b]
hd=cut(post,'<header data-elementor-type="header"','</header>')+'</header>'
ft=cut(post,'<footer data-elementor-type="footer"','</footer>')+'</footer>'
sp=post[post.find('<div data-elementor-type="single-post"'):post.find('<footer data-elementor-type="footer"')]
ar=guide[guide.find('<div data-elementor-type="archive"'):guide.find('<footer data-elementor-type="footer"')]
pp_start=post.find('<div data-elementor-type="popup"'); pp=post[pp_start:post.find('<div class="joinchat', pp_start)]
def clean(s):
    s=re.sub(r' data-(settings|id|element_type|e-type|widget_type|elementor-settings|elementor-post-type)="[^"]*"','',s)
    s=re.sub(r" data-settings='[^']*'",'',s)
    s=re.sub(r'\b(wcf-starter-animations-none|wcf-t-animation-none|wcf-repeat-no|wcf-t-animation-text_reveal)\b ?','',s)
    return s
POPUP_HREF='#elementor-action%3Aaction%3Dpopup%3Aopen%26settings%3DeyJpZCI6IjEzMDUiLCJ0b2dnbGUiOmZhbHNlfQ%3D%3D'
def menus(s):
    # replace each <ul id="menu-N-xxx" class="elementor-nav-menu[ sm-vertical]">...</ul> by a placeholder
    def r(m):
        ul=m.group(0); first=re.search(r'menu-item-(\d+)"',ul).group(1)
        return '{{MENU:%s:%s:%s:%s}}'%(m.group(1), m.group(2).strip(), first, 'tab' if 'tabindex="-1"' in ul else '')
    return re.sub(r'<ul id="(menu-\d-[0-9a-f]+)" class="(elementor-nav-menu[^"]*)">.*?</ul>', r, s, flags=re.S)
hd_raw=clean(hd); ft_raw=clean(ft)
hd=menus(clean(hd)).replace(POPUP_HREF,'#napb-lead')
ft=menus(clean(ft))
# popup: keep heading markup, replace rendered form with shortcode placeholder
pp=clean(pp)
i=pp.find('<div class="elementor-shortcode">'); j=pp.find('</div>', pp.find('</form>',i))  # end of gform wrapper
k=pp.find('</div>', j+6)
pp=pp[:i]+'<div class="elementor-shortcode">{{GFORM_POPUP}}</div>'+pp[k+6:]
pp=re.sub(r"<iframe[^>]*gform_ajax_frame_1.*?</iframe>",'',pp,flags=re.S)
pp=re.sub(r'<script.*?</script>','',pp,flags=re.S)
pp=pp.strip()
# balance check
for name,s in [('header',hd),('footer',ft),('popup',pp)]:
    o=len(re.findall(r'<div\b',s)); c=s.count('</div>'); print(name,'div open/close',o,c,len(s))
open(OUT+'/header.html','w').write(hd); open(OUT+'/footer.html','w').write(ft); open(OUT+'/popup.html','w').write(pp)
# icons for single
svgs=re.findall(r'<svg.*?</svg>', sp, flags=re.S)
icons={'author':svgs[0],'date':svgs[1],'time':svgs[2],'comments':svgs[3]}
nav_svgs=[s for s in svgs if 'post-navigation' in s or 'angle' in s or 'arrow' in s]
pi=sp.find('post-navigation__arrow-prev'); icons['prev']=re.search(r'<svg.*?</svg>',sp[pi:],re.S).group(0)
ni=sp.find('post-navigation__arrow-next'); icons['next']=re.search(r'<svg.*?</svg>',sp[ni:],re.S).group(0)
li=ar.find('e-load-more-spinner'); icons['spinner']=re.search(r'<svg.*?</svg>',ar[li:],re.S).group(0)
json.dump(icons, open(OUT+'/icons.json','w'))
# ---------------- CSS
frag=hd_raw+ft_raw+pp+clean(sp)+clean(ar)
soup=BeautifulSoup(frag,'html.parser'); used=set()
for t in soup.find_all(True): used.update(t.get('class',[]))
used |= {'elementor-kit-32','elementor','e-con-inner','elementor-item','elementor-item-active','current-menu-item','menu-item','sub-menu',
         'elementor-active','elementor-menu-toggle__icon--open','elementor-menu-toggle__icon--close','e-load-more-pagination-loading',
         'e-load-more-pagination-end','elementor-nav-menu--dropdown','highlighted','has-submenu','sub-arrow','e-font-icon-svg',
         'elementor-post__thumbnail','elementor-post__text','elementor-post__title','elementor-post__meta-data','elementor-post-date',
         'elementor-grid-item','elementor-post','elementor-section-wrap','comment-respond','comments-area','elementor-post-navigation__link'}
srcs=[]
for f in sorted(os.listdir(CSSD)):
    if re.search(r'(elementor|animation-addons)', f) and 'font-awesome' not in f and 'motion-fx' not in f and 'apple-webkit' not in f:
        srcs.append(open(os.path.join(CSSD,f),encoding='utf-8').read())
def inline_css(h):
    return '\n'.join(m.group(1) for m in re.finditer(r'<style id="elementor-frontend-inline-css">(.*?)</style>',h,re.S))
srcs += [inline_css(post), inline_css(guide)]
CLS=re.compile(r'\.(-?[_a-zA-Z][_a-zA-Z0-9-]*)')
BAD=re.compile(r'elementor-editor|elementor-edit-|e-con-select|elementor-element-overlay|elementor-sticky|e-route|elementor-lightbox|elementor-motion|dialog-|e-n-menu|elementor-popup-modal|e-loading|elementor-device-|elementor-html|\.rtl\b|body\.rtl|elementor-widget-empty')
def split_top(s):
    out,d,cur=[],0,''
    for ch in s:
        if ch in '([': d+=1
        elif ch in ')]': d-=1
        if ch==',' and d==0: out.append(cur.strip()); cur=''
        else: cur+=ch
    if cur.strip(): out.append(cur.strip())
    return out
def keep(sel):
    s2=re.sub(r':not\((?:[^()]|\([^()]*\))*\)','',sel)
    if BAD.search(s2): return False
    s2=re.sub(r'body:not\(\.rtl\)','',s2)
    return all(c in used for c in CLS.findall(s2))
def filt(rules):
    out=[]
    for r in rules:
        if r.type=='qualified-rule':
            ks=[s for s in split_top(tinycss2.serialize(r.prelude)) if keep(s)]
            if ks: out.append(', '.join(ks)+'{'+tinycss2.serialize(r.content).strip()+'}')
        elif r.type=='at-rule':
            kw=r.lower_at_keyword
            if kw in ('media','supports','container') and r.content is not None:
                inner=filt(tinycss2.parse_rule_list(r.content,skip_comments=True,skip_whitespace=True))
                if inner: out.append(f'@{kw} {tinycss2.serialize(r.prelude).strip()}{{{"".join(inner)}}}')
            elif kw=='keyframes': out.append(tinycss2.serialize([r]))
    return out
rules=[]
for c in srcs: rules+=filt(tinycss2.parse_stylesheet(c,skip_comments=True,skip_whitespace=True))
seen=set(); css=[]
for r in rules:
    if r not in seen: seen.add(r); css.append(r)
allt='\n'.join(css)
css=[r for r in css if not r.startswith('@keyframes') or re.search(r'animation[^;]*'+re.escape(re.match(r'@keyframes\s+([\w-]+)',r).group(1)),allt)]
fonts=sorted(set(re.findall(r'font-family:\s*"?(Inter Tight|JetBrains Mono|Inter|Roboto Slab|Roboto)"?',allt)))
imp="@import url('https://fonts.googleapis.com/css2?"+'&'.join('family='+f.replace(' ','+')+':wght@300;400;500;600;700;800;900' for f in fonts)+"&display=swap');\n"
extra=open('/home/claude/gen/theme-extra.css').read()
open(OUT+'/napb-theme.css','w').write(imp+'\n'.join(css)+'\n'+extra)
print('css rules',len(css),'bytes',len(imp)+len(allt),'fonts',fonts)

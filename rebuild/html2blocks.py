"""Faithful Elementor -> core blocks converter.
Keeps Elementor's container/widget class names on core/group blocks and inlines exactly the CSS rules
those classes need (from the downloaded Elementor/addon stylesheets + inline post/kit CSS), so the page
looks the same with the Elementor plugin switched off.
Usage: html2blocks.py <page.html> <css_dir> <page_json> <out.html>"""
import sys, json, re, html as H, os
from bs4 import BeautifulSoup, NavigableString, Comment, Tag
import tinycss2

src, css_dir, page_json, out = sys.argv[1:5]
soup = BeautifulSoup(open(src, encoding='utf-8').read(), 'lxml')
page = soup.select_one('[data-elementor-type="wp-page"], [data-elementor-type="wp-post"]')
PID = page['data-elementor-id']
edata = json.loads(json.load(open(page_json))['meta']['_elementor_data'])
def find_settings(eid, nodes=edata):
    for n in nodes:
        if n.get('id') == eid: return n
        r = find_settings(eid, n.get('elements', []))
        if r: return r

# ---------- blocks helpers
def blk(name, inner, attrs=None):
    a = (' ' + json.dumps(attrs, separators=(',', ':'), ensure_ascii=False)) if attrs else ''
    return f'<!-- wp:{name}{a} -->\n{inner}\n<!-- /wp:{name} -->'
def J(xs): return '\n\n'.join(x for x in xs if x)
DROP_CLS = re.compile(r'^(elementor-invisible|animated.*|wcf-t-animation.*|wcf-starter-animations.*|wcf-repeat.*|e-lazyloaded)$')
def keep_classes(t):
    return [c for c in t.get('class', []) if not DROP_CLS.match(c)]
def group(classes, inner, tag='div'):
    cls = ' '.join(classes)
    attrs = {'className': cls, 'layout': {'type': 'default'}}
    if tag != 'div': attrs['tagName'] = tag
    return blk('group', f'<{tag} class="wp-block-group {cls}">{inner}</{tag}>', attrs)
def html_block(s): return blk('html', s)

ALLOWED_ATTR = {'href', 'target', 'rel', 'src', 'srcset', 'sizes', 'alt', 'width', 'height', 'colspan', 'rowspan', 'class', 'id', 'aria-hidden', 'aria-label', 'role', 'viewBox', 'xmlns', 'd', 'fill', 'loading', 'decoding', 'open', 'type', 'data-to-value'}
def scrub(t):
    """Remove Elementor runtime attributes and animation classes inside raw HTML."""
    for el in [t] + t.find_all(True):
        for a in list(el.attrs):
            if a.startswith('data-') and a != 'data-to-value' or a == 'style' and 'opacity' in el.get('style', '') or a.startswith('on'):
                del el[a]
        if el.get('class'):
            el['class'] = keep_classes(el)
            if not el['class']: del el['class']
    return t

def inline_html(t):
    s = t.decode_contents().strip().replace('\xa0', '&nbsp;')
    return s
def text_children_to_blocks(container):
    out = []
    for c in container.children:
        if isinstance(c, Comment): continue
        if isinstance(c, NavigableString):
            if c.strip(): out.append(blk('paragraph', f'<p>{H.escape(c.strip(), quote=False)}</p>'))
            continue
        scrub(c)
        n = c.name
        if n == 'p':
            s = inline_html(c)
            if not s and '\xa0' in c.get_text(): s = '&nbsp;'
            if s: out.append(blk('paragraph', f'<p>{s}</p>'))
        elif n in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            lvl = int(n[1]); a = {'level': lvl} if lvl != 2 else None
            out.append(blk('heading', f'<{n} class="wp-block-heading">{inline_html(c)}</{n}>', a))
        elif n in ('ul', 'ol'):
            lis = '\n'.join(blk('list-item', f'<li>{inline_html(li)}</li>') for li in c.find_all('li', recursive=False))
            a = {'ordered': True} if n == 'ol' else None
            out.append(blk('list', f'<{n} class="wp-block-list">{lis}</{n}>', a))
        elif n in ('div', 'section') and c.find(['p', 'table', 'ul', 'ol', 'h2', 'h3']) and not c.find('table'):
            out += text_children_to_blocks(c)
        else:
            out.append(html_block(str(c)))
    return out

FORM_RE = re.compile(r'\[gravityform[^\]]*\]')
def widget(w):
    wt = (w.get('data-widget_type') or '').split('.')[0]
    eid = w.get('data-id')
    classes = keep_classes(w)
    if wt == 'heading':
        h = w.find(class_='elementor-heading-title') or w.find(re.compile('^h[1-6]$|^p$|^span$|^div$'))
        tag = h.name
        text = h.get('aria-label') or inline_html(scrub(h))
        hcls = ' '.join(keep_classes(h))
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            lvl = int(tag[1]); a = {'className': hcls}
            if lvl != 2: a['level'] = lvl
            inner = blk('heading', f'<{tag} class="wp-block-heading {hcls}">{text}</{tag}>', a)
        else:
            inner = html_block(f'<{tag} class="{hcls}">{text}</{tag}>')
        return group(classes, inner)
    if wt == 'text-editor':
        return group(classes, J(text_children_to_blocks(w)))
    if wt == 'shortcode':
        st = (find_settings(eid) or {}).get('settings', {})
        code = st.get('shortcode', '')
        return group(classes, J([blk('shortcode', c) for c in FORM_RE.findall(code)]))
    if wt == 'counter':
        for num in w.select('.elementor-counter-number'):
            num.string = str(num.get('data-to-value', num.text))
    if wt in ('button', 'wcf--button'):
        for a in w.find_all('a'):
            if (a.get('href') or '').startswith('#elementor-action'): a['href'] = '/contact/'
    # default: keep widget markup as an HTML block inside the widget wrapper
    return group(classes, html_block(''.join(str(scrub(c)) for c in w.children if isinstance(c, Tag))))

def node(n):
    cls = n.get('class', [])
    if 'elementor-widget' in cls: return widget(n)
    if 'e-con' in cls:
        inner = n.find(class_='e-con-inner', recursive=False)
        kids = (inner or n).find_all(class_='elementor-element', recursive=False)
        body = J([node(k) for k in kids])
        if inner is not None: body = group(['e-con-inner'], body)
        return group(keep_classes(n), body)
    return ''
sections = [node(k) for k in page.find_all(class_='elementor-element', recursive=False)]
used = set()
for t in [page] + page.find_all(True): used.update(t.get('class', []))
used |= {'elementor', f'elementor-{PID}', 'napb-kit', 'napb-el', 'e-con-inner', 'wp-block-group'}
KIT = 'elementor-kit-32'

# ---------- CSS: keep only rules whose selectors use classes present on this page
css_sources = []
for f in sorted(os.listdir(css_dir)):
    if re.search(r'(elementor|animation-addons|marquee)', f) and 'font-awesome' not in f and 'nav-menu' not in f and 'popup' not in f:
        css_sources.append(open(os.path.join(css_dir, f), encoding='utf-8').read())
inline = soup.find('style', id='elementor-frontend-inline-css')
if inline: css_sources.append(inline.string or inline.text)
for st in page.find_all('style'): css_sources.append(st.text)
CLS_RE = re.compile(r'\.(-?[_a-zA-Z][_a-zA-Z0-9-]*)')
BAD = re.compile(r'elementor-editor|elementor-edit-|e-con-select|elementor-element-overlay|elementor-sticky|e-route|elementor-lightbox|elementor-motion|dialog-|e-n-menu|elementor-nav-menu|elementor-popup|body\.|\.elementor-location-|e-loading|elementor-device-|:root|html|elementor-html')
def split_top(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch in '([': depth += 1
        elif ch in ')]': depth -= 1
        if ch == ',' and depth == 0: out.append(cur.strip()); cur = ''
        else: cur += ch
    if cur.strip(): out.append(cur.strip())
    return out
def keep_selector(sel):
    sel2 = sel.replace('.' + KIT, '')
    sel2 = re.sub(r':not\((?:[^()]|\([^()]*\))*\)', '', sel2)
    if BAD.search(sel2): return False
    return all(c in used for c in CLS_RE.findall(sel2))
def rewrite(sel):
    sel = sel.replace('.' + KIT, '.napb-kit')
    return sel
def filter_rules(rules, depth=0):
    out = []
    for r in rules:
        if r.type == 'qualified-rule':
            sels = split_top(tinycss2.serialize(r.prelude))
            keep = [rewrite(s) for s in sels if keep_selector(s)]
            if keep: out.append(', '.join(keep) + '{' + tinycss2.serialize(r.content).strip() + '}')
        elif r.type == 'at-rule':
            kw = r.lower_at_keyword
            if kw in ('media', 'supports', 'container') and r.content is not None:
                inner = filter_rules(tinycss2.parse_rule_list(r.content, skip_comments=True, skip_whitespace=True), depth + 1)
                if inner: out.append(f'@{kw} {tinycss2.serialize(r.prelude).strip()}{{{"".join(inner)}}}')
            elif kw == 'keyframes':
                out.append(tinycss2.serialize([r]))
    return out
rules = []
for c in css_sources:
    rules += filter_rules(tinycss2.parse_stylesheet(c, skip_comments=True, skip_whitespace=True))
# de-duplicate while keeping order
seen = set(); css = []
for r in rules:
    if r not in seen: seen.add(r); css.append(r)
# drop keyframes never referenced
alltext = '\n'.join(css)
css = [r for r in css if not r.startswith('@keyframes') or re.search(r'animation[^;]*' + re.escape(re.match(r'@keyframes\s+([\w-]+)', r).group(1)), alltext)]
fonts = sorted(set(re.findall(r'font-family:\s*"?(Inter Tight|JetBrains Mono|Inter|Roboto Slab|Roboto)"?', alltext)))
font_import = ("@import url('https://fonts.googleapis.com/css2?" + '&'.join('family=' + f.replace(' ', '+') + ':wght@300;400;500;600;700;800;900' for f in fonts) + "&display=swap');\n") if fonts else ''
reset = """.site-main:has(.napb-el) .page-header{display:none}
.site-main:has(.napb-el),.site-main:has(.napb-el) .page-content{max-width:none!important;width:100%!important;padding:0!important;margin:0!important}
.napb-el .wp-block-group{box-sizing:border-box}
.napb-el>.e-con{--margin-left:auto;--margin-right:auto;max-width:min(100%,var(--width))}
.napb-el .is-layout-flow>*{margin-block-start:0}
.napb-el .is-layout-flow>.e-con{margin-block-start:var(--margin-block-start)}
.napb-el .is-layout-flow>p{margin-block-end:.9rem}
.napb-el .is-layout-flow>:is(h1,h2,h3,h4,h5,h6){margin-block:.5rem 1rem}
.napb-el .is-layout-flow>.elementor-heading-title{margin:0}
.napb-el .is-layout-flow>table{margin-block-end:15px}
.napb-el figure.wp-block-image{margin:0}
"""
style = '<style>\n' + font_import + reset + '\n'.join(css) + '\n</style>'
markup = J([html_block(style), group(['elementor', f'elementor-{PID}', 'napb-kit', 'napb-el'], J(sections))])
open(out, 'w', encoding='utf-8').write(markup)
print(f'sections={len(sections)} css_rules={len(css)} css_bytes={len(style)} markup_bytes={len(markup)} fonts={fonts}', file=sys.stderr)

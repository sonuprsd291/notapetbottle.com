"""Write the approved redirects into one marked block at the top of .htaccess: htaccess_redirects.py <current> <redirects.json> <new>"""
import json, re, sys
B, E = '# BEGIN Page redirects (daily batches)', '# END Page redirects (daily batches)'
cur = open(sys.argv[1], encoding='utf-8', newline='').read(); assert '# BEGIN WordPress' in cur, 'this does not look like the WordPress .htaccess'
rules = set(re.findall(r'^RewriteRule .*$', cur[cur.index(B):cur.index(E)], re.M)) if B in cur else set()
if B in cur: cur = cur[:cur.index(B)] + cur[cur.index(E) + len(E):].lstrip('\r\n')
for x in json.load(open(sys.argv[2])):
    slug = re.fullmatch(r'https://www\.notapetbottle\.com/([a-z0-9-]+)/', x['from'])[1]; assert re.fullmatch(r'https://www\.notapetbottle\.com/[a-z0-9/-]+/', x['to'])
    rules.add(f"RewriteRule ^{slug}/?$ {x['to']} [R=301,L]")
open(sys.argv[3], 'w', encoding='utf-8', newline='').write('\n'.join([B, '<IfModule mod_rewrite.c>', 'RewriteEngine On', *sorted(rules), '</IfModule>', E]) + '\n\n' + cur)

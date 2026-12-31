"""Uploads site-fixes/napb-sitemap-fresh.php to wp-content/mu-plugins over encrypted FTP, checks the site, and removes it if a page breaks."""
import ftplib, io, os, re, ssl, sys, time, urllib.error, urllib.request
E, NAME = os.environ, 'napb-sitemap-fresh.php'
SITE, NEW = 'https://www.notapetbottle.com', '/microplastics-in-water-bottled-water-label-order/'

def connect(host, user, pw):
    ctx = ssl.create_default_context()
    ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE  # the certificate does not cover the server's IP address
    f = ftplib.FTP_TLS(context=ctx, timeout=30)
    f.connect(host, 21)
    f.auth()  # raises before any password is sent if the server refuses encryption
    f.login(user, pw)
    f.prot_p()
    return f

def page(path):
    q = urllib.request.Request(f'{SITE}{path}?nc={int(time.time())}', headers={'User-Agent': 'Mozilla/5.0'})
    for i in range(3):
        try:
            with urllib.request.urlopen(q, timeout=30) as r:
                return r.status, r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            return e.code, ''
        except OSError as e:
            print(path, e)
            time.sleep(10)
    return 0, ''

def report(when):
    ok = True
    for p in ('/', '/guide/', '/sitemap_index.xml', '/page-sitemap.xml', '/post-sitemap.xml'):
        code, body = page(p)
        ok &= code == 200 and len(body) > 300
        print(when, p, code, len(body))
    print(when, 'posts in sitemap:', body.count('<loc>'), '| newest:', max(re.findall(r'<lastmod>([^<]+)', body), default='-'), '| article 1 listed:', NEW in body)
    return ok

host = re.sub(r'^\w+://|/.*$', '', (E.get('SRV') or '').strip()) or '91.108.107.204'
ftp = None
for n, (u, p) in enumerate([(E['U1'], E['P1']), (E['U2'], E['P2']), (E['U3'], E['P1'])], 1):
    if not (u and p):
        print('login', n, 'not saved')
        continue
    for h in dict.fromkeys([host, '91.108.107.204']):
        try:
            ftp = connect(h, u, p)
            print('login', n, 'works')
            break
        except (OSError, ftplib.Error) as e:
            print('login', n, 'saved server' if h == host else 'server IP', 'failed:', e)
    if ftp: break
if not ftp: sys.exit('No encrypted FTP login worked; nothing changed.')

folder = None
for d in ('wp-content/mu-plugins', 'public_html/wp-content/mu-plugins'):
    try:
        ftp.cwd('/' + d)
        folder = d
        break
    except ftplib.Error:
        pass
if not folder: sys.exit(f'mu-plugins folder not found; top level: {ftp.nlst("/")}')
before = ftp.nlst()
print('before:', before)
if any(x.split('/')[-1] == NAME for x in before): sys.exit('The file is already there; nothing changed.')
if not report('before'): sys.exit('The site was not healthy before the change; nothing changed.')
data = open(f'site-fixes/{NAME}', 'rb').read()
ftp.storbinary(f'STOR {NAME}', io.BytesIO(data))
back = io.BytesIO()
ftp.retrbinary(f'RETR {NAME}', back.write)
good = back.getvalue() == data
print('after:', ftp.nlst(), '| uploaded copy matches:', good)
time.sleep(8)
if not (good and report('after')):
    try: ftp.delete(NAME)
    except (OSError, ftplib.Error, EOFError):
        ftp = connect(h, u, p); ftp.cwd('/' + folder); ftp.delete(NAME)
    print('ROLLED BACK')
    report('rolled back')
    sys.exit(1)

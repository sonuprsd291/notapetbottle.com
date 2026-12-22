"""Mac fallback for the redirects of an approved batch. From the repo root: python3 daily/mac_redirects.py <env file> <batch.json>
Backs up .htaccess, adds one marked redirect block, restores the original if a key page breaks, then unpublishes the old pages. Never prints passwords."""
import json, os, pathlib, shlex, subprocess, sys, time
env = {}
for l in open(os.path.expanduser(sys.argv[1]), encoding='utf-8'):
    l = l.strip().removeprefix('export ')
    if '=' in l and not l.startswith('#'): k, v = l.split('=', 1); env[k.strip()] = ' '.join(shlex.split(v))
miss = [k for k in ('FTP_SERVER', 'FTP_USER', 'FTP_PASSWORD', 'WP_USER', 'WP_APP_PASSWORD') if not env.get(k)]
if miss: sys.exit(f'Missing in the env file: {miss}')
host = env['FTP_SERVER'].replace('ftp://', '').strip('/'); q = lambda s: s.replace('\\', '\\\\').replace('"', '\\"')
def ftp(*args):
    cfg = f'user = "{q(env["FTP_USER"])}:{q(env["FTP_PASSWORD"])}"\n'
    r = subprocess.run(['curl', '-sS', '--ssl-reqd', '-k', '--connect-timeout', '25', '--max-time', '90', '-K', '-', *args], input=cfg, text=True, capture_output=True)
    if r.returncode: sys.exit(f'FTP failed ({r.returncode}): {r.stderr.strip()}')
out = pathlib.Path('out'); out.mkdir(exist_ok=True); url = f'ftp://{host}/.htaccess'; before = out / f'htaccess-before-{int(time.time())}.txt'
json.dump(json.load(open(sys.argv[2]))['redirects'], open('daily/redirects.json', 'w'), indent=1)
ftp('-o', str(before), url)
subprocess.run([sys.executable, '.github/scripts/htaccess_redirects.py', str(before), 'daily/redirects.json', 'out/htaccess-new.txt'], check=True)
subprocess.run(['diff', str(before), 'out/htaccess-new.txt'])
ftp('-T', 'out/htaccess-new.txt', url); time.sleep(5); ok = True
for u in ('/', '/pla-bottles-in-india/', '/guide/', '/contact/', '/wp-json/'):
    c = subprocess.run(['curl', '-s', '-m', '40', '-o', '/dev/null', '-w', '%{http_code}', '-A', 'Mozilla/5.0', f'https://www.notapetbottle.com{u}?nc={int(time.time())}'], text=True, capture_output=True).stdout
    print(u, c); ok &= c == '200'
if not ok: ftp('-T', str(before), url); sys.exit('A key page broke: original .htaccess restored, nothing unpublished')
sys.exit(subprocess.run([sys.executable, '.github/scripts/wp_redirect.py'], env={**os.environ, 'WPU': env['WP_USER'], 'WPP': env['WP_APP_PASSWORD']}).returncode)

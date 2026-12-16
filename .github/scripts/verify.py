"""Compare live core/plugin files (from FTP listings) against clean wordpress.org copies.
Reads listings in work/, writes report + list of files to fetch."""
import io, json, os, re, sys, urllib.request, zipfile, datetime

W = 'work'
def ls_parse(path):
    out = {}
    for line in open(path, errors='replace'):
        m = re.match(r'^([-dl])\S+\s+\S+\s+(\d+)\s+(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\s+(.+)$', line.rstrip('\n'))
        if m and m.group(1) == '-':
            out[m.group(4).removeprefix('./')] = (int(m.group(2)), m.group(3))
    return out

def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'site-verify'})
    return urllib.request.urlopen(req, timeout=120).read()

def zip_sizes(data, strip_prefix, add_prefix):
    z = zipfile.ZipFile(io.BytesIO(data)); out = {}
    for i in z.infolist():
        if i.is_dir() or not i.filename.startswith(strip_prefix): continue
        out[add_prefix + i.filename[len(strip_prefix):]] = (i.file_size, z.read(i))
    return out

report, fetch_list = [], []
live = ls_parse(f'{W}/core.txt')
ver = re.search(r"\$wp_version\s*=\s*'([^']+)'", open(f'{W}/version.php').read()).group(1)
report.append(f'# WordPress core {ver}')
clean = zip_sizes(fetch(f'https://wordpress.org/wordpress-{ver}.zip'), 'wordpress/', '')
for p, (sz, ts) in sorted(live.items()):
    if p.startswith('wp-content/'): continue
    if p not in clean:
        report.append(f'EXTRA    {p} {sz} {ts}'); fetch_list.append(p)
    elif clean[p][0] != sz:
        report.append(f'CHANGED  {p} live={sz} clean={clean[p][0]} {ts}'); fetch_list.append(p)
for p in clean:
    if (p.startswith('wp-admin/') or p.startswith('wp-includes/')) and p not in live:
        report.append(f'MISSING  {p}')

plugins = json.load(open(f'{W}/plugins.json'))
for slug, info in sorted(plugins.items()):
    lv = ls_parse(f'{W}/pl-{slug}.txt')
    pre = f'wp-content/plugins/{slug}/'
    lv = {k: v for k, v in lv.items() if k.startswith(pre)}
    recent = [k for k, (s, t) in lv.items() if t >= '2026-07-01' and re.search(r'\.(php|phtml|phar|inc|js|htaccess|ico|suspected)$|\.htaccess$', k)]
    version = info.get('version')
    try:
        data = fetch(f'https://downloads.wordpress.org/plugin/{slug}.{version}.zip') if version else None
    except Exception as e:
        data = None
    if not data:
        report.append(f'# {slug} {version}: no clean copy (premium/unknown). {len(lv)} files; PHP/JS changed since 1 Jul: {len(recent)}')
        for k in sorted(recent)[:200]:
            report.append(f'RECENT   {k} {lv[k][0]} {lv[k][1]}')
        fetch_list += [k for k in recent if k.endswith(('.php', '.phtml', '.phar', '.inc', '.ico', '.htaccess'))][:400]
        continue
    cl = zip_sizes(data, f'{slug}/', pre)
    n0 = len(report)
    report.append(f'# {slug} {version}: compared {len(lv)} live files with wordpress.org copy')
    for p, (sz, ts) in sorted(lv.items()):
        if p not in cl:
            report.append(f'EXTRA    {p} {sz} {ts}')
            if re.search(r'\.(php|phtml|phar|inc|ico|js)$|\.htaccess$', p): fetch_list.append(p)
        elif cl[p][0] != sz:
            report.append(f'CHANGED  {p} live={sz} clean={cl[p][0]} {ts}'); fetch_list.append(p)

open(f'{W}/report.txt', 'w').write('\n'.join(report) + '\n')
open(f'{W}/fetch.txt', 'w').write('\n'.join(dict.fromkeys(fetch_list)) + '\n')
print('\n'.join(report[:400]))
print('files to fetch:', len(set(fetch_list)))

"""Builds the 11 January internal links: python3 growth/build_links.py <prep dir>. Each edit must match exactly once."""
import json, sys
S = 'https://www.notapetbottle.com'; ST = ' style="font:inherit;font-weight:500;color:#1f6b2e"'
A = lambda u, t: f'<a href="{S}{u}"{ST}>{t}</a>'
E = [
 ('pages', 1650, '/plant-based-bottle-in-india/', [('with our label or yours, delivered across India.', 'with our label or ' + A('/white-label-water/', 'your own logo') + ', delivered across India.')]),
 ('posts', 1657, '/biodegradable-bottle-in-india/', [('It is not home compostable.', 'It is not home compostable. See our ' + A('/pla-bottles-in-india/', 'PLA water bottles') + ' for sizes and ordering.')]),
 ('posts', 1669, '/sustainable-water-bottles/', [('or other plant-based materials?', 'or other plant-based materials? If you need filled bottles for guests or staff, see our ' + A('/pla-bottles-in-india/', 'PLA water bottles') + '.')]),
 ('posts', 2860, '/what-does-pla-stand-for-polylactic-acid-explained/', [('and used for bottles, food packaging, films and other products.', 'and used for ' + A('/pla-bottles-in-india/', 'water bottles') + ', food packaging, films and other products.')]),
]
out = []
for kind, pid, url, reps in E:
    d = json.load(open(f'{sys.argv[1]}/{kind}-{pid}.json')); raw = d['content']['raw']
    for a, b in reps:
        n = raw.count(a); i = raw.find(a); print(pid, n, '|', raw[max(0, i - 260):i + len(a) + 90].replace('\n', ' '), '\n')
    reps = [r for r in reps if r[1]]
    if reps: out.append({'page_id': pid, 'kind': kind, 'url': S + url, 'replace': reps})
json.dump(out, open('growth/2027-01-11/apply.json', 'w'), indent=1, ensure_ascii=False)

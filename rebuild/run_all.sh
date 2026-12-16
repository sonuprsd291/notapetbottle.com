#!/bin/bash
# usage: run_all.sh name:pid ...
for np in "$@"; do n=${np%%:*}; pid=${np#*:}
  (cd /home/claude/html && python3 /home/claude/gen/html2blocks.py $n.html css /home/claude/pages/$pid.json /tmp/$n.blocks.html)
  for w in 1440 390; do
    (cd /home/claude/gen && node compare.js /home/claude/html/$n.html /tmp/$n.blocks.html /home/claude/html/css /tmp/cmp$w-$n $w >/dev/null 2>&1)
    python3 - "$n" "$w" <<'PY'
import sys
from PIL import Image, ImageChops
n,w=sys.argv[1:3]
a=Image.open(f'/tmp/cmp{w}-{n}-orig.png').convert('RGB'); b=Image.open(f'/tmp/cmp{w}-{n}-conv.png').convert('RGB')
h=min(a.height,b.height); d=ImageChops.difference(a.crop((0,0,a.width,h)),b.crop((0,0,b.width,h))).convert('L').point(lambda x:255 if x>40 else 0)
bad=sum(1 for p in d.getdata() if p)
print(f'{n} w={w} orig_h={a.height} conv_h={b.height} diff_px={bad/(a.width*h)*100:.2f}%')
PY
  done
done

#!/usr/bin/env python3
"""Render a hexagram's Jicheng main-text lines unsegmented, side by side (right to left).

  python3 -I jclines.py MW_SEQ OUT.png [--notes] [--dpi 160]
"""
import os, sys, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv, argv = sys.argv[:1], sys.argv[1:]
__file__ = os.path.join(HERE, 'jcread.py')
exec(open(__file__).read().split('def segment')[0])
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('seq', type=int); ap.add_argument('out')
ap.add_argument('--notes', action='store_true'); ap.add_argument('--dpi', type=int, default=160)
a = ap.parse_args(argv)
ims = []
lines = section_lines(a.seq, a.notes)
if not a.notes and lines:
    # also show the column right after the last main line: a short final column
    # (e.g. a lone 吉 plus the column marker) is narrower and gets classed as notes
    rest = section_lines(a.seq, True)
    after = [l for l in rest if (l[0], -l[1]) > (lines[-1][0], -lines[-1][1])]
    if after: lines = lines + [after[0]]; print('extra column (check it):', after[0])
for p, x0, x1 in lines:
    im = render(p, a.dpi); W, H = im.size
    ims.append(im.crop((int(x0 * W) - 3, int(H * .12), int(x1 * W) + 3, int(H * .97))))
if not ims: sys.exit('no lines')
c = Image.new('L', (sum(i.width + 12 for i in ims), max(i.height for i in ims)), 255); x = 0
for i in ims: c.paste(i, (x, 0)); x += i.width + 12
c.save(a.out); print(a.out, c.size, [(p, round(x0, 3)) for p, x0, _ in section_lines(a.seq, a.notes)])

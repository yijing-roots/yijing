#!/usr/bin/env python3
"""Stack the 異文 crops (crops/PART-IDX-K.png) into pages of about 1900 px, labelled, for reading.
usage: montage.py PART FIRST LAST -> mont/PART-FIRST-N.png"""
import sys, os, glob
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'srcmat', 'variants'); part, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
OUT = os.path.join(R, 'mont', f'{part}-{a:03d}-{b:03d}'); os.makedirs(OUT, exist_ok=True)
fs = [f for f in sorted(glob.glob(os.path.join(R, 'crops', f'{part}-*.png'))) if a <= int(os.path.basename(f).split('-')[1]) <= b]
W = 1250; out = []; cur = []; hh = 0
for f in fs:
    im = Image.open(f); im = im.resize((W, int(im.height * W / im.width)))
    if hh + im.height + 30 > 1900 and cur: out.append(cur); cur = []; hh = 0
    cur.append((os.path.basename(f)[:-4], im)); hh += im.height + 30
if cur: out.append(cur)
for n, grp in enumerate(out):
    H = sum(im.height + 30 for _, im in grp); M = Image.new('L', (W, H), 255); d = ImageDraw.Draw(M); y = 0
    for name, im in grp:
        d.text((5, y + 5), name, fill=0); y += 30; M.paste(im, (0, y)); y += im.height
    M.save(os.path.join(OUT, f'{n}.png'))
print(len(out))

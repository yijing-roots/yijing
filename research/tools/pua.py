#!/usr/bin/env python3
"""Render Shaughnessy PUA glyph images (content/chinese/pict/<char>-wbg.{png,svg}) side by side.

  python3 -I pua.py OUT.png EA4F EA50 ...
"""
import os, sys
import pymupdf
from PIL import Image, ImageDraw
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content', 'chinese', 'pict')
out = sys.argv[1]; ims = []
for h in sys.argv[2:]:
    ch = chr(int(h, 16)); im = None
    for ext in ('png', 'svg'):
        f = os.path.join(P, f'{ch}-wbg.{ext}')
        if not os.path.exists(f): continue
        if ext == 'svg':
            pix = pymupdf.open(f)[0].get_pixmap(dpi=300)
            im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples).convert('RGBA')
        else:
            im = Image.open(f).convert('RGBA')
        bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg.convert('L'); break
    if im is None: im = Image.new('L', (60, 80), 230)
    im = im.resize((max(1, round(im.width * 80 / im.height)), 80))
    c = Image.new('L', (im.width + 10, 100), 255); c.paste(im, (0, 20)); ImageDraw.Draw(c).text((0, 0), h, fill=0)
    ims.append(c)
sheet = Image.new('L', (sum(i.width for i in ims), 100), 255); x = 0
for i in ims: sheet.paste(i, (x, 0)); x += i.width
sheet.save(out)

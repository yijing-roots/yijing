#!/usr/bin/env python3
"""Crop a region of a PDF page, trim to the ink and save as a white-background PNG.

  python3 -I glyph.py PDF PAGE X0 Y0 X1 Y1 OUT [--dpi 600] [--pad 6] [--notrim] [--height 120]

X0..Y1 are page fractions (0..1).  --height scales the result to that many pixels high.
"""
import argparse
import pymupdf
from PIL import Image, ImageOps

ap = argparse.ArgumentParser()
ap.add_argument('pdf'); ap.add_argument('page', type=int)
for k in ('x0', 'y0', 'x1', 'y1'): ap.add_argument(k, type=float)
ap.add_argument('out')
ap.add_argument('--dpi', type=int, default=600)
ap.add_argument('--pad', type=int, default=6)
ap.add_argument('--notrim', action='store_true')
ap.add_argument('--height', type=int, default=0)
ap.add_argument('--ink', type=int, default=195, help='pixels darker than this count as ink when trimming (lower for bamboo/silk photos)')
ap.add_argument('--gray', action='store_true', help='save grayscale (printed text); default keeps colour')
a = ap.parse_args()
pg = pymupdf.open(a.pdf)[a.page - 1]
r = pg.rect
clip = pymupdf.Rect(r.x0 + a.x0 * r.width, r.y0 + a.y0 * r.height, r.x0 + a.x1 * r.width, r.y0 + a.y1 * r.height)
pix = pg.get_pixmap(dpi=a.dpi, clip=clip, colorspace=pymupdf.csRGB)
rgb = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)  # output keeps colour
im = rgb.convert('L')  # analysis only
box = None
if not a.notrim:
    bbox = im.point(lambda v: 255 if v < a.ink else 0).getbbox()
    if bbox:
        box = (max(0, bbox[0] - a.pad), max(0, bbox[1] - a.pad),
               min(im.width, bbox[2] + a.pad), min(im.height, bbox[3] + a.pad))
im = im if a.gray else rgb
if box: im = im.crop(box)
if a.height:
    im = im.resize((max(1, round(im.width * a.height / im.height)), a.height), Image.LANCZOS)
im.save(a.out)
print(a.out, im.size)

# ---------------------------------------------------------------------------
# Segment mode is in segment.py

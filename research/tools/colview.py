#!/usr/bin/env python3
"""Render a vertical text column of a PDF page as N side-by-side chunks (read right to left).

  python3 -I colview.py PDF PAGE X0 X1 Y0 Y1 OUT.png [--chunks 3] [--dpi 300] [--gray]
Chunk 1 is the rightmost (top of the column).
"""
import argparse, pymupdf
from PIL import Image
ap = argparse.ArgumentParser()
for a in ('pdf', 'page', 'x0', 'x1', 'y0', 'y1', 'out'): ap.add_argument(a)
ap.add_argument('--chunks', type=int, default=3); ap.add_argument('--dpi', type=int, default=300)
ap.add_argument('--gray', action='store_true')
a = ap.parse_args()
pg = pymupdf.open(a.pdf)[int(a.page) - 1]; r = pg.rect
x0, x1, y0, y1 = (float(v) for v in (a.x0, a.x1, a.y0, a.y1))
cs = pymupdf.csGRAY if a.gray else pymupdf.csRGB
ims = []
for i in range(a.chunks):
    ya = y0 + (y1 - y0) * i / a.chunks; yb = y0 + (y1 - y0) * (i + 1) / a.chunks
    pix = pg.get_pixmap(dpi=a.dpi, colorspace=cs, clip=pymupdf.Rect(r.width * x0, r.height * ya, r.width * x1, r.height * yb))
    ims.append(Image.frombytes('L' if a.gray else 'RGB', (pix.width, pix.height), pix.samples))
W = sum(i.width + 15 for i in ims); H = max(i.height for i in ims)
c = Image.new(ims[0].mode, (W, H), 'white'); x = W
for i in ims: x -= i.width + 15; c.paste(i, (x, 0))
c.save(a.out); print(a.out, c.size)

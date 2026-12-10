#!/usr/bin/env python3
"""Split a vertical text strip of a PDF page into glyphs.

  python3 -I segment.py PDF PAGE X0 Y0 X1 Y1 SHEET.png [--dpi 600] [--gap 3] [--save N:OUT.png ...]

Writes a numbered contact sheet of the glyphs found (top to bottom).  With
--save N:file.png the N-th glyph is written trimmed (repeatable).
"""
import argparse
import pymupdf
from PIL import Image, ImageOps, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('pdf'); ap.add_argument('page', type=int)
for k in ('x0', 'y0', 'x1', 'y1'): ap.add_argument(k, type=float)
ap.add_argument('sheet')
ap.add_argument('--dpi', type=int, default=600)
ap.add_argument('--gap', type=int, default=3, help='min blank rows (at 100dpi scale) between glyphs')
ap.add_argument('--thr', type=int, default=110)
ap.add_argument('--save', nargs='*', default=[])
ap.add_argument('--height', type=int, default=0)
ap.add_argument('--ink', type=int, default=195, help='trim threshold (lower for bamboo/silk photos)')
ap.add_argument('--gray', action='store_true', help='save grayscale (printed text); default keeps colour')
a = ap.parse_args()
pg = pymupdf.open(a.pdf)[a.page - 1]
r = pg.rect
clip = pymupdf.Rect(r.x0 + a.x0 * r.width, r.y0 + a.y0 * r.height, r.x0 + a.x1 * r.width, r.y0 + a.y1 * r.height)
pix = pg.get_pixmap(dpi=a.dpi, clip=clip, colorspace=pymupdf.csRGB)
rgb = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)  # output keeps colour
im = rgb.convert('L')  # analysis only
W, H = im.size
px = im.load()
rows = [sum(1 for x in range(W) if px[x, y] < a.thr) for y in range(H)]
gap = max(1, a.gap * a.dpi // 100)
segs = []; y = 0
while y < H:
    if rows[y] > 0:
        s = y; blank = 0
        while y < H and blank < gap:
            blank = blank + 1 if rows[y] == 0 else 0
            y += 1
        segs.append((s, y - blank))
    else:
        y += 1
segs = [s for s in segs if s[1] - s[0] > a.dpi // 40]
glyphs = []
boxes = []
for s, e in segs:
    g = im.crop((0, s, W, e))
    bb = g.point(lambda v: 255 if v < a.ink else 0).getbbox()
    box = (0, s, W, e) if not bb else (max(0, bb[0] - 6), s + max(0, bb[1] - 6), min(W, bb[2] + 6), s + min(g.height, bb[3] + 6))
    boxes.append(box); glyphs.append(im.crop(box))
th = 70
cells = []
for i, g in enumerate(glyphs):
    t = g.resize((max(1, round(g.width * th / max(g.height, 1))), th)) if g.height > th else g
    c = Image.new('L', (t.width + 4, th + 16), 255); c.paste(t, (2, 14))
    ImageDraw.Draw(c).text((2, 0), str(i), fill=0); cells.append(c)
cols = 12
if cells:
    cw = max(c.width for c in cells); rows_n = (len(cells) + cols - 1) // cols
    sheet = Image.new('L', (cw * cols, (th + 16) * rows_n), 255)
    for i, c in enumerate(cells): sheet.paste(c, ((i % cols) * cw, (i // cols) * (th + 16)))
    sheet.save(a.sheet)
print(a.sheet, len(glyphs), 'glyphs')
for spec in a.save:
    n, out = spec.split(':', 1)
    g = (im if a.gray else rgb).crop(boxes[int(n)])
    if a.height: g = g.resize((max(1, round(g.width * a.height / g.height)), a.height), Image.LANCZOS)
    g.save(out)
    bx = boxes[int(n)]
    print(out, g.size, 'page-frac y %.4f-%.4f' % (a.y0 + (a.y1 - a.y0) * bx[1] / H, a.y0 + (a.y1 - a.y0) * bx[3] / H))

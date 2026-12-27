#!/usr/bin/env python3
"""Compose a character svg from glyph outlines of the site font (LXGW WenKai TC).
usage: compose_svg.py [--stroke=W] OUT.svg PART [PART...]
PART = CHAR:x0,y0,x1,y1[:clip=cy0,cy1[,cx0,cx1]]  (target box in a 1000x1000 em, y down;
clip keeps only the glyph's band cy0..cy1 (top=0) and, if given, cx0..cx1 (left=0), as fractions
of its bbox: e.g. the left half of 卯 is 卯:...:clip=0,1,0,0.5).
--stroke=W adds an outline of width W (em units) to every part, to bring the strokes of shrunk parts
back to the weight of the font's own characters (e.g. --stroke=14 for two parts side by side).
Needs fontTools (unzip the py3-none-any wheel and set FT_PATH to it)."""
import sys, os
sys.path.insert(0, os.environ.get('FT_PATH', ''))
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
FONT = os.path.join(os.path.dirname(__file__), '../../content/assets/LXGWWenKaiMonoTC-Regular.ttf')
f = TTFont(FONT); gs = f.getGlyphSet(); cm = f.getBestCmap()
args = sys.argv[1:]; stroke = 0
if args and args[0].startswith('--stroke='):
    stroke = float(args.pop(0)[9:])
out = args[0]; paths = []; defs = []
for n, part in enumerate(args[1:]):
    bits = part.split(':'); ch = bits[0]; x0, y0, x1, y1 = map(float, bits[1].split(','))
    clip = None
    if len(bits) > 2 and bits[2].startswith('clip='):
        clip = tuple(map(float, bits[2][5:].split(',')))
    g = gs[cm[ord(ch)]]
    bp = BoundsPen(gs); g.draw(bp); bx0, by0, bx1, by1 = bp.bounds  # font units, y up
    if clip:  # keep band from top (and from the left)
        top = by1 - clip[0] * (by1 - by0); bot = by1 - clip[1] * (by1 - by0)
        by0, by1 = bot, top
        if len(clip) == 4:
            bx0, bx1 = bx0 + clip[2] * (bx1 - bx0), bx0 + clip[3] * (bx1 - bx0)
    sx = (x1 - x0) / (bx1 - bx0); sy = (y1 - y0) / (by1 - by0)
    # map font (x,y) -> svg (x0 + (x-bx0)*sx, y0 + (by1-y)*sy)
    sp = SVGPathPen(gs)
    tp = TransformPen(sp, (sx, 0, 0, -sy, x0 - bx0 * sx, y0 + by1 * sy))
    g.draw(tp)
    attr = ''
    if clip:
        defs.append(f'<clipPath id="c{n}"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"/></clipPath>')
        attr = f' clip-path="url(#c{n})"'
    paths.append(f'<path d="{sp.getCommands()}"{attr}/>')
svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-40 -40 1080 1080" width="1em" height="1em">'
       + (f'<g stroke="#000" stroke-width="{stroke:g}" stroke-linejoin="round">' if stroke else '')
       + (f'<defs>{"".join(defs)}</defs>' if defs else '') + ''.join(paths) + ('</g>' if stroke else '') + '</svg>\n')
open(out, 'w').write(svg); print(out)

#!/usr/bin/env python3
"""Compose a character svg from an IDS string, with glyphs of the site font (LXGW WenKai Mono TC).

usage: compose_ids.py IDS OUT.svg [key=value ...]
  e.g. compose_ids.py ⿰扌賣 content/chinese/pict/𢷺-mw.svg
  options: r=0.4 (share of the first part in ⿰/⿱; default from the parts' proportions),
           in=x0,y0,x1,y1 (box of the inner part of a surround, fractions of the whole, y down)

The svg is drawn in font units (viewBox "0 -880 1000 1000", baseline at y=0, as the font's em box), so an
<img> of height 1em with `vertical-align: -0.12em` sits on the line like a character of the font.
Parts missing from the font are expanded with EXPAND (IDS of other usage pages); if one is still
missing, the script fails (exit 2) and the character must stay a png.
Needs fontTools: set FT_PATH to an unzipped fonttools wheel."""
import sys, os
sys.path.insert(0, os.environ.get('FT_PATH', ''))
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

FONT = os.path.join(os.path.dirname(__file__), '../../content/assets/LXGWWenKaiMonoTC-Regular.ttf')
f = TTFont(FONT); gs = f.getGlyphSet(); cm = f.getBestCmap()

# parts that the font lacks, written as IDS (from their usage pages)
EXPAND = {'𫵖': '⿸尸示', '𡰥': '⿸尸二', '𠤕': '⿱匕矢', '㞷': '⿱屮王', '𤳳': '⿱⿰田田⿰田田', '𦎫': '⿱亯羊'}
BIN = '⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻'; TRI = '⿲⿳'
# the box of a whole character, in font units (y up)
BOX = (70, 815, 930, -95)  # x0, ytop, x1, ybottom

def parse(s, i=0):
    c = s[i]
    if c in BIN:
        a, i = parse(s, i + 1); b, i = parse(s, i); return (c, a, b), i
    if c in TRI:
        a, i = parse(s, i + 1); b, i = parse(s, i); d, i = parse(s, i); return (c, a, b, d), i
    if ord(c) not in cm:
        if c in EXPAND: return parse(EXPAND[c])[0], i + 1
        raise KeyError(c)
    return c, i + 1

def bounds(ch):
    bp = BoundsPen(gs); gs[cm[ord(ch)]].draw(bp); return bp.bounds

def aspect(t):
    """width / height of a part (1 for a compound)"""
    if isinstance(t, str):
        x0, y0, x1, y1 = bounds(t); return (x1 - x0) / max(1, y1 - y0)
    if t[0] == '⿰': return aspect(t[1]) + aspect(t[2])
    if t[0] == '⿲': return aspect(t[1]) + aspect(t[2]) + aspect(t[3])
    if t[0] == '⿱': return 1 / (1 / aspect(t[1]) + 1 / aspect(t[2]))
    if t[0] == '⿳': return 1 / (1 / aspect(t[1]) + 1 / aspect(t[2]) + 1 / aspect(t[3]))
    return 1.0

def clamp(x, a, b): return max(a, min(b, x))

# inner box of the surrounds (fractions of the box, x0, y0, x1, y1 with y DOWN)
INNER = {'⿸': (.32, .3, 1, 1), '⿺': (.3, 0, 1, .72), '⿹': (0, .28, .72, 1), '⿵': (.2, .3, .8, 1),
         '⿶': (.22, 0, .78, .7), '⿷': (.28, .22, 1, .78), '⿴': (.24, .24, .76, .76), '⿻': (0, 0, 1, 1)}

def lay(t, box, opts, out, top=True):
    """box = (x0, ytop, x1, ybottom) in font units with y up (ytop > ybottom)"""
    x0, yt, x1, yb = box
    if isinstance(t, str):
        out.append((t, box)); return
    op = t[0]; W = x1 - x0; H = yt - yb; g = 0.03  # gap between parts
    if op in '⿰⿲':
        ws = [aspect(p) for p in t[1:]]
        shares = [w / sum(ws) for w in ws]
        if top and 'r' in opts and op == '⿰': shares = [float(opts['r']), 1 - float(opts['r'])]
        shares = [clamp(s, .22, .78) for s in shares]; tot = sum(shares); shares = [s / tot for s in shares]
        x = x0
        for p, s in zip(t[1:], shares):
            lay(p, (x, yt, x + W * s - W * g / 2, yb), opts, out, False); x += W * s
        return
    if op in '⿱⿳':
        hs = [1 / aspect(p) for p in t[1:]]
        shares = [h / sum(hs) for h in hs]
        if top and 'r' in opts and op == '⿱': shares = [float(opts['r']), 1 - float(opts['r'])]
        shares = [clamp(s, .2, .8) for s in shares]; tot = sum(shares); shares = [s / tot for s in shares]
        y = yt
        for p, s in zip(t[1:], shares):
            lay(p, (x0, y, x1, y - H * s + H * g / 2), opts, out, False); y -= H * s
        return
    # surrounds: the outer part fills the box, the inner part goes in its opening
    fx0, fy0, fx1, fy1 = INNER[op]
    if top and 'in' in opts: fx0, fy0, fx1, fy1 = map(float, opts['in'].split(','))
    lay(t[1], box, opts, out, False)
    lay(t[2], (x0 + W * fx0, yt - H * fy0, x0 + W * fx1, yt - H * fy1), opts, out, False)

def main():
    ids, outp = sys.argv[1], sys.argv[2]
    opts = dict(a.split('=', 1) for a in sys.argv[3:])
    try:
        tree, _ = parse(ids)
    except KeyError as e:
        print('missing from the font:', e, file=sys.stderr); sys.exit(2)
    parts = []; lay(tree, BOX, opts, parts)
    paths = []
    for ch, (x0, yt, x1, yb) in parts:
        bx0, by0, bx1, by1 = bounds(ch)
        sx = (x1 - x0) / (bx1 - bx0); sy = (yt - yb) / (by1 - by0)
        sp = SVGPathPen(gs)
        # font (x, y) -> svg (x', -y'): the svg y axis goes down
        tp = TransformPen(sp, (sx, 0, 0, -sy, x0 - bx0 * sx, -(yb - by0 * sy)))
        gs[cm[ord(ch)]].draw(tp)
        paths.append(f'<path d="{sp.getCommands()}"/>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 -880 1000 1000" width="1em" height="1em">'
           + ''.join(paths) + '</svg>\n')
    open(outp, 'w').write(svg); print(outp)

main()

#!/usr/bin/env python3
"""Crop one hexagram's section (main text + notes) from mawangdui-jicheng.pdf.

  python3 -I jicheng.py MW_SEQ [--dpi 160] [--out prefix] [--main N]

Writes <prefix>_a.png (and <prefix>_b.png when the section continues on the
next page).  --main N keeps only the N rightmost text lines of the section
(the main text in large font comes first; notes follow).
Glyph positions: jicheng_glyphs.json (found by hexdet.py; 大畜 added by hand).
"""
import os, json, argparse
import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(os.path.join(os.path.dirname(HERE), '..', 'srcmat'), 'mawangdui-jicheng.pdf')
G = json.load(open(os.path.join(HERE, 'jicheng_glyphs.json')))  # [(page, x_frac)] in mw order


def render(pno, dpi):
    pix = pymupdf.open(PDF)[pno - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    return Image.frombytes('L', (pix.width, pix.height), pix.samples)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('seq', type=int)
    ap.add_argument('--dpi', type=int, default=160)
    ap.add_argument('--out', default=None)
    ap.add_argument('--width', type=float, default=None, help='max width as page fraction')
    a = ap.parse_args()
    out = a.out or f'jc{a.seq:02d}'
    pno, x = G[a.seq - 1]
    nxt = G[a.seq] if a.seq < 64 else None
    im = render(pno, a.dpi); W, H = im.size
    right = min(1.0, x + 0.035)
    left = nxt[1] + 0.035 if nxt and nxt[0] == pno else 0.06
    if a.width: left = max(left, right - a.width)
    im.crop((int(left * W), int(0.10 * H), int(right * W), int(0.90 * H))).save(out + '_a.png')
    print(out + '_a.png', 'page', pno)
    if not (nxt and nxt[0] == pno) and pno < 41 or (nxt and nxt[0] > pno + 0):
        if nxt is None or nxt[0] != pno:
            p2 = pno + 1
            im2 = render(p2, a.dpi); W2, H2 = im2.size
            l2 = nxt[1] + 0.035 if nxt and nxt[0] == p2 else 0.06
            r2 = 0.95
            if a.width: l2 = max(l2, r2 - a.width)
            im2.crop((int(l2 * W2), int(0.10 * H2), int(r2 * W2), int(0.90 * H2))).save(out + '_b.png')
            print(out + '_b.png', 'page', p2)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Make a glyph sheet of Jicheng's main text for one hexagram (MW sequence number).

  python3 -I jcread.py MW_SEQ OUT.png [--notes] [--dpi 400]

Finds text lines (columns) on the page from the vertical ink profile, keeps the
section between this hexagram's glyph and the next one (continuing on the next
page if needed), keeps only main-text lines (wide; use --notes for the notes),
segments each line into glyphs and writes a sheet: one row group per line,
glyphs numbered L.N (line, index).  Also writes OUT.json with glyph boxes so
that a glyph can be saved later with:  jcread.py MW_SEQ OUT.png --save L.N:file.png
"""
import os, json, argparse
import pymupdf
from PIL import Image, ImageOps, ImageDraw
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(os.path.join(os.path.dirname(HERE), '..', 'srcmat'), 'mawangdui-jicheng.pdf')
G = json.load(open(os.path.join(HERE, 'jicheng_glyphs.json')))
DOC = pymupdf.open(PDF)


def render(pno, dpi):
    pix = DOC[pno - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    return Image.frombytes('L', (pix.width, pix.height), pix.samples)


def text_lines(pno):
    """[(x0, x1)] page-fraction ranges of text columns, right to left."""
    im = render(pno, 100)
    a = np.asarray(im) < 140
    H, W = a.shape
    prof = a[int(H * .10):int(H * .90), :].sum(axis=0)
    ink = prof > 0
    runs = []; x = 0
    while x < W:
        if ink[x]:
            s = x
            while x < W and ink[x]: x += 1
            runs.append([s, x])
        else: x += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] <= 3: merged[-1][1] = r[1]
        else: merged.append(r)
    # a short final column (one glyph + column marker) has little ink: keep runs
    # that are wide enough and carry some ink, not just those with a dense profile
    merged = [r for r in merged if r[1] - r[0] >= 6 and prof[r[0]:r[1]].sum() >= 25]
    return [(r[0] / W, r[1] / W) for r in sorted(merged, key=lambda r: -r[0])]


def section_lines(seq, notes=False):
    pno, gx = G[seq - 1]
    nxt = G[seq] if seq < 64 else None
    out = []
    pages = [pno] + ([pno + 1] if not (nxt and nxt[0] == pno) and pno < 41 else [])
    for p in pages:
        ls = text_lines(p)
        for x0, x1 in ls:
            c = (x0 + x1) / 2
            if p == pno and c > gx + 0.02: continue          # right of our glyph
            if nxt and nxt[0] == p and c <= nxt[1] + 0.02: continue  # next hexagram
            if c < 0.05 or c > 0.97: continue                # page furniture
            out.append((p, x0, x1))
    if not out: return out
    wmax = max(x1 - x0 for _, x0, x1 in out)
    main = [l for l in out if (l[2] - l[1]) >= 0.68 * wmax]
    if notes: return [l for l in out if l not in main]
    # main text comes first; stop at the first narrow line after main lines started
    res = []
    for l in out:
        if l in main: res.append(l)
        elif res: break
    return res


def segment(img, dpi, gap=1, thr=110):
    W, H = img.size
    a = np.asarray(img) < thr
    rows = a.sum(axis=1)
    g = max(1, gap * dpi // 100)
    segs = []; y = 0
    while y < H:
        if rows[y] > 0:
            s = y; blank = 0
            while y < H and blank < g:
                blank = blank + 1 if rows[y] == 0 else 0
                y += 1
            segs.append((s, y - blank))
        else: y += 1
    return [s for s in segs if s[1] - s[0] > dpi // 40]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('seq', type=int); ap.add_argument('out')
    ap.add_argument('--notes', action='store_true')
    ap.add_argument('--dpi', type=int, default=400)
    ap.add_argument('--save', nargs='*', default=[])
    ap.add_argument('--height', type=int, default=64)
    a = ap.parse_args()
    lines = section_lines(a.seq, a.notes)
    th = 56
    rows = []; boxes = {}
    pages = {}
    for li, (p, x0, x1) in enumerate(lines):
        if p not in pages: pages[p] = render(p, a.dpi)
        im = pages[p]; W, H = im.size
        pad = (x1 - x0) * 0.08
        X0, X1 = int((x0 - pad) * W), int((x1 + (x1 - x0) * 0.45) * W)  # ditto marks (=) sit right of a char
        col = im.crop((X0, int(.08 * H), X1, int(.93 * H)))
        cells = []
        for gi, (s, e) in enumerate(segment(col, a.dpi)):
            gimg = col.crop((0, s, col.width, e))
            bb = ImageOps.invert(gimg).point(lambda v: 255 if v > 60 else 0).getbbox()
            if bb: gimg = gimg.crop((max(0, bb[0] - 4), max(0, bb[1] - 4), min(gimg.width, bb[2] + 4), min(gimg.height, bb[3] + 4)))
            key = f'{li}.{gi}'
            boxes[key] = [p, X0, int(.08 * H) + s, X1, int(.08 * H) + e]
            if key in [s_.split(':')[0] for s_ in a.save]:
                out = [s_.split(':', 1)[1] for s_ in a.save if s_.split(':')[0] == key][0]
                g2 = gimg.resize((max(1, round(gimg.width * a.height / gimg.height)), a.height), Image.LANCZOS)
                g2.save(out); print('saved', key, out, g2.size)
            t = gimg.resize((max(1, round(gimg.width * th / max(gimg.height, 1))), th)) if gimg.height > th else gimg
            c = Image.new('L', (t.width + 4, th + 14), 255); c.paste(t, (2, 13))
            ImageDraw.Draw(c).text((2, 0), key, fill=0); cells.append(c)
        rows.append(cells)
    if a.save: return
    # layout: wrap each line's cells at 16 per row
    per = 16
    cw = max((c.width for r in rows for c in r), default=10)
    nrows = sum((len(r) + per - 1) // per for r in rows)
    sheet = Image.new('L', (cw * per, (th + 14) * nrows + 6 * len(rows)), 255)
    y = 0
    for r in rows:
        for i in range(0, len(r), per):
            for j, c in enumerate(r[i:i + per]): sheet.paste(c, (j * cw, y))
            y += th + 14
        ImageDraw.Draw(sheet).line((0, y + 2, sheet.width, y + 2), fill=180); y += 6
    sheet.save(a.out)
    json.dump(boxes, open(a.out + '.json', 'w'))
    print(a.out, 'lines', [(p, round(x0, 3), round(x1, 3)) for p, x0, x1 in lines], 'size', sheet.size)


if __name__ == '__main__':
    main()

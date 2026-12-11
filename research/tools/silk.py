#!/usr/bin/env python3
"""Crop Mawangdui silk columns from mawangdui-hi.pdf.

  python3 -I silk.py COL HALF [Y0 Y1] [--dpi 200] [--out file.png] [--wide N]

COL: column number (1-93), HALF: 上 or 下 (or u / l).
Y0 Y1: optional vertical fraction (0..1) of the page to keep (default whole strip).
--wide N: include N neighbouring columns each side (default 0).

Column positions: research/tools/mwhn_cols.json ([page, x at mid-height, slope(, knots)]),
the map checked by eye and by content on 2026-12-10 (see research/tools/mwcols/).
The crop is a plain rectangle centred on the column's mid-height x: the columns lean
a little, so a long crop can drift to the edge (use --wide 1 or mwhn.py).
"""
import sys, os, json, argparse
import pymupdf
from PIL import Image
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(os.path.join(os.path.dirname(HERE), '..', 'srcmat'), 'mawangdui-hi.pdf')
CACHE = os.path.join(HERE, 'mwhn_cols.json')

# pdf page -> (first col, last col, half)
PAGES = {14: (1, 16, 'u'), 15: (1, 16, 'l'), 16: (17, 31, 'u'), 17: (17, 31, 'l'),
         18: (32, 46, 'u'), 19: (32, 46, 'l'), 20: (47, 64, 'u'), 21: (47, 64, 'l'),
         22: (65, 80, 'u'), 23: (65, 80, 'l'), 24: (81, 96, 'u'), 25: (81, 96, 'l')}


def render(pno, dpi):
    doc = pymupdf.open(PDF)
    pix = doc[pno - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
    return Image.frombytes('L', (pix.width, pix.height), pix.samples)


def label_centres(pno, expected=None):
    """x centres (as page-width fractions), right-to-left, of the column labels."""
    im = render(pno, 100)
    a = np.asarray(im, dtype=np.uint8)
    H, W = a.shape
    band = a[int(H * .89):int(H * .96), int(W * .05):int(W * .97)] < 170
    band = band[band.sum(axis=1) < band.shape[1] * 0.3]   # drop ruled lines
    prof = band.sum(axis=0)
    xs = []
    x = 0
    while x < len(prof):
        if prof[x] > 1:
            s = x
            while x < len(prof) and prof[x] > 1: x += 1
            if x - s >= 3: xs.append(((s + x) / 2 + W * .05) / W)
        x += 1
    xs = [v for v in xs if 0.1 < v < 0.9]
    merged = []
    for v in xs:
        if merged and v - merged[-1][-1] < 0.02: merged[-1].append(v)
        else: merged.append([v])
    cs = sorted([sum(m) / len(m) for m in merged], reverse=True)
    # fill gaps where a label was not detected
    if len(cs) > 3:
        pitch = float(np.median([a_ - b for a_, b in zip(cs, cs[1:])]))
        out = [cs[0]]
        for v in cs[1:]:
            gap = out[-1] - v
            k = round(gap / pitch)
            for i in range(1, k):
                out.append(out[-1] - gap / k)
            out.append(v)
        cs = out
    return cs


def snap_to_text(pno, cs):
    """Move each estimated column centre to the nearest peak of the text's darkness profile."""
    im = render(pno, 60)
    a = np.asarray(im, dtype=np.float32)
    H, W = a.shape
    prof = (255 - a[int(H * .12):int(H * .85), :]).sum(axis=0)
    k = max(3, int(W * 0.008))
    prof = np.convolve(prof, np.ones(k) / k, mode='same')
    out = []
    pitch = abs(cs[0] - cs[-1]) / max(1, len(cs) - 1) if len(cs) > 1 else 0.03
    for c in cs:
        lo, hi = int((c - pitch * 0.45) * W), int((c + pitch * 0.45) * W)
        lo, hi = max(lo, 0), min(hi, W - 1)
        j = lo + int(np.argmax(prof[lo:hi])) if hi > lo else int(c * W)
        out.append(j / W)
    return out


def columns():
    if os.path.exists(CACHE):
        return json.load(open(CACHE))
    res = {}
    for pno, (c0, c1, half) in PAGES.items():
        cs = label_centres(pno)
        n = c1 - c0 + 1
        if len(cs) != n:
            print(f'warning: page {pno}: found {len(cs)} labels, expected {n}', file=sys.stderr)
        if len(cs) != n and len(cs) >= 2:  # fall back to even spacing between extremes
            cs = [cs[0] + (cs[-1] - cs[0]) * i / (n - 1) for i in range(n)]
        cs = snap_to_text(pno, cs[:n])
        for i, x in enumerate(cs[:n]):
            res[f'{c0 + i}{half}'] = [pno, x]
    json.dump(res, open(CACHE, 'w'), indent=0)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('col', type=int); ap.add_argument('half')
    ap.add_argument('y', nargs='*', type=float)
    ap.add_argument('--dpi', type=int, default=200)
    ap.add_argument('--wide', type=int, default=0)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    half = 'u' if a.half in ('上', 'u', 'upper') else 'l'
    cols = columns()
    key = f'{a.col}{half}'
    pno, x = cols[key][0], cols[key][1]
    y0, y1 = (a.y + [0.04, 0.97])[:2] if a.y else (0.04, 0.97)
    kn = next((v for v in cols[key][3:] if isinstance(v, list)), None)
    if kn:  # a bent column (59-64上): centre the crop on the bend at the middle of the y range
        x = float(np.interp((y0 + y1) / 2, [p for p, _ in kn], [q for _, q in kn]))
    # column pitch from neighbours
    same = sorted(v[1] for v in cols.values() if v[0] == pno)
    pitch = (same[-1] - same[0]) / max(1, len(same) - 1)
    im = render(pno, a.dpi)
    W, H = im.size
    hw = pitch * (0.62 + a.wide)
    box = (int((x - hw) * W), int(y0 * H), int((x + hw) * W), int(y1 * H))
    out = a.out or f'silk_{a.col}{half}.png'
    im.crop(box).save(out)
    print(out, 'page', pno, 'box', box, 'pitch', round(pitch, 4))


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Crop the Mawangdui silk Zhouyi from the Hunan Museum photos (2009, 4080x5440).

  python3 -I mwhn.py COL 上|下 [N] [--wide K] [--out F.png] [--sheet S.png]
  python3 -I mwhn.py --find OLDCROP.png COL上|下 [--out F.png]
  python3 -I mwhn.py --at FILE X Y SIZE --out F.png
  python3 -I mwhn.py --side FILE X Y R [--out F.png]

COL 上|下      : saves the column, straightened (colour), to --out (default hn_COLu.png),
                 and a numbered glyph sheet to --sheet (default hn_COLu_sheet.png).
                 Default output files (hn_*.png) go to srcmat/.tmp, not the current folder.
N              : also saves glyph N of that sheet (0 = top), tightly cropped, to --out.
                 The segmentation is rough on damaged silk: always check the sheet and
                 count from a known character (九, 六, the line labels) before using a crop.
--wide K       : include K neighbouring columns on each side (column strip only).
--find         : locates an old crop of 張政烺's mawangdui-hi.pdf (e.g. a usage page's
                 X-mw-original-wbg.png) in the museum photo and saves the same character.
--at           : crops a square of SIZE px centred on X,Y of a museum photo FILE.
--side         : the museum photo around X,Y (radius R px) beside the same region of the
                 mawangdui-hi.pdf page, warped onto it: the quickest way to find a character
                 and to count from its neighbours (the two photos line up to a few px).

How it works: each museum photo shows the same mounted half-panel as one page of
mawangdui-hi.pdf (map in srcmat/web-found/mawangdui-hnmuseum/SOURCES.txt). A homography
from the PDF page (page fractions) to the photo (pixels), found with SIFT, is cached in
mwhn_hom.json; column positions on the PDF pages come from mwhn_cols.json.
The fit is good to about 10-20 px (a character is ~100-130 px), but the silk is not flat:
confirm every crop by eye. Column map: mwhn_cols.json, {key: [page, x at mid-height, slope]}
(+ optional knots [[y, x], ...] for the columns that bend: 59-64上, where the silk was mounted
curved; the strip then follows the bend piece by piece, see mwcols/knots.json)
(rebuilt 2026-12-10, see research/tools/mwcols/ and the README; the old one sent two keys to
the same column in many places). Still confirm the column by its text (--side, or --wide 2).
"""
import sys, os, json, argparse
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), '..', 'srcmat')
PHOTOS = os.path.join(SRC, 'web-found', 'mawangdui-hnmuseum')
HOM = json.load(open(os.path.join(HERE, 'mwhn_hom.json')))
COLS = json.load(open(os.path.join(HERE, 'mwhn_cols.json')))  # silk_columns.json with p.24 (81-96上) corrected
PAGE2F = {v['page']: (k, np.array(v['H'])) for k, v in HOM.items()}
TMP = os.path.normpath(os.path.join(SRC, '.tmp'))


def tmp(name):
    """Default output path: srcmat/.tmp/NAME (never the current directory)."""
    os.makedirs(TMP, exist_ok=True)
    return os.path.join(TMP, name)

_img = {}


def photo(f):
    if f not in _img:
        _img[f] = cv2.imread(os.path.join(PHOTOS, f))
    return _img[f]


def key(col, half):
    return f'{col}{"u" if half in ("上", "u") else "l"}'


def tomus(H, pts):
    return cv2.perspectiveTransform(np.float32(pts).reshape(-1, 1, 2), H).reshape(-1, 2)


def pitch_of(p):
    same = sorted(v[1] for v in COLS.values() if v[0] == p)
    return (same[-1] - same[0]) / (len(same) - 1)


def knots(k):
    """The column's [[y, x], ...] polyline, when the map has one (bent columns, e.g. 59-64上)."""
    return next((v for v in COLS[k][3:] if isinstance(v, list)), None)


def col_x(k, y):
    """x (page fraction) of column k at height y: [page, x at y=0.5, slope dx/dy(, knots)(, note)].
    With knots ([[y, x], ...]) the x is interpolated along them (straight beyond the ends)."""
    v = COLS[k]
    kn = knots(k)
    if kn:
        ys, xs = [a for a, _ in kn], [b for _, b in kn]
        if ys[0] <= y <= ys[-1]:
            return float(np.interp(y, ys, xs))
        i = 0 if y < ys[0] else -2
        return xs[i] + (xs[i + 1] - xs[i]) / (ys[i + 1] - ys[i]) * (y - ys[i])
    return v[1] + (v[2] if len(v) > 2 else 0.0) * (y - 0.5)


def column_strip(k, wide=0, y0=0.03, y1=0.97, scale=1.0):
    """Straightened colour strip of column k; returns (img, f, pieces).
    pieces = [(strip y of the piece's top, M photo->piece)]: one piece for a straight column,
    one per knot interval for a bent one (see strip_to_photo)."""
    p = COLS[k][0]
    f, H = PAGE2F[p]
    pt = pitch_of(p)
    hw = pt * (0.55 + wide)
    kn = knots(k)
    ys = [y0] + ([a for a, _ in kn if y0 < a < y1] if kn else []) + [y1]
    w, parts, pieces, top = None, [], [], 0
    for ya, yb in zip(ys, ys[1:]):
        xa, xb = col_x(k, ya), col_x(k, yb)  # the columns lean (and some bend): follow them
        quad = tomus(H, [(xa + hw, ya), (xa - hw, ya), (xb - hw, yb), (xb + hw, yb)])
        quad = [(quad[1]), (quad[0]), (quad[3]), (quad[2])]  # tl, tr, br, bl
        if w is None:
            w = int(np.linalg.norm(quad[1] - quad[0]) * scale)
        h = max(1, int(np.linalg.norm(quad[3] - quad[0]) * scale))
        M = cv2.getPerspectiveTransform(np.float32(quad), np.float32([(0, 0), (w, 0), (w, h), (0, h)]))
        parts.append(cv2.warpPerspective(photo(f), M, (w, h), flags=cv2.INTER_CUBIC))
        pieces.append((top, M))
        top += h
    return np.vstack(parts), f, pieces


def strip_to_photo(pieces, x, y):
    """A point of a column strip -> museum photo pixels."""
    top, M = [pc for pc in pieces if pc[0] <= y][-1]
    return cv2.perspectiveTransform(np.float32([[[x, y - top]]]), np.linalg.inv(M))[0][0]


def ink_mask(bgr):
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.medianBlur(g.astype(np.uint8), 61).astype(np.float32)
    return (bg - g) > 28


def segment(strip):
    m = ink_mask(strip)
    W = m.shape[1]
    m = m[:, int(W * .15):int(W * .85)]
    rows = m.sum(axis=1) > 2
    rows = cv2.morphologyEx(rows.astype(np.uint8)[:, None], cv2.MORPH_CLOSE, np.ones((9, 1), np.uint8))[:, 0] > 0
    segs, y = [], 0
    while y < len(rows):
        if rows[y]:
            s = y
            while y < len(rows) and rows[y]:
                y += 1
            if y - s > 6:
                segs.append((s, y))
        y += 1
    # merge pieces of one character: a character is about as tall as the column is wide
    out = []
    for s, e in segs:
        if out and e - out[-1][0] < 0.95 * W:
            out[-1] = (out[-1][0], e)
        else:
            out.append((s, e))
    return [(s, e) for s, e in out if e - s > 0.25 * W]


def tight(bgr, cx, cy, size, margin=0.12):
    """Square crop centred on the ink found near (cx, cy)."""
    h = int(size)
    x0, y0 = int(cx - h), int(cy - h)
    reg = bgr[max(0, y0):y0 + 2 * h, max(0, x0):x0 + 2 * h]
    m = ink_mask(reg)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    keep = np.zeros_like(m)
    c = np.array([h, h])
    for i in range(1, n):
        if st[i, 4] < 15:
            continue
        bx, by, bw, bh = st[i, :4]
        # component overlaps the central box of half-size 0.45*size
        if bx < c[0] + .45 * size and bx + bw > c[0] - .45 * size and by < c[1] + .45 * size and by + bh > c[1] - .45 * size:
            keep |= lab == i
    ys, xs = np.nonzero(keep)
    if len(xs) == 0:
        bx0, by0, bx1, by1 = h - size / 2, h - size / 2, h + size / 2, h + size / 2
    else:
        bx0, bx1 = max(xs.min(), h - .62 * size), min(xs.max(), h + .62 * size)
        by0, by1 = max(ys.min(), h - .62 * size), min(ys.max(), h + .62 * size)
    side = max(bx1 - bx0, by1 - by0) * (1 + 2 * margin)
    if side < 0.8 * size:  # ink not found (faint or dark photo): keep the given square
        bx0 = bx1 = by0 = by1 = h
        side = 1.2 * size
    mx, my = (bx0 + bx1) / 2 + max(0, x0), (by0 + by1) / 2 + max(0, y0)
    return bgr[int(my - side / 2):int(my + side / 2), int(mx - side / 2):int(mx + side / 2)], (mx, my, side)


def find_old(old, colkey):
    """Locate an old mawangdui-hi crop; returns (file, cx, cy, size) in the museum photo."""
    import pymupdf
    k = colkey[:-1] + ('u' if colkey[-1] in '上u' else 'l')
    p, x = COLS[k][0], COLS[k][1]
    pix = pymupdf.open(os.path.join(SRC, 'mawangdui-hi.pdf'))[p - 1].get_pixmap(dpi=300, colorspace=pymupdf.csGRAY)
    z = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    Hh, W = z.shape
    pt = pitch_of(p)
    xs = [col_x(k, y) for y in np.linspace(0.03, 0.97, 25)]
    x0, x1 = int((min(xs) - pt) * W), int((max(xs) + pt) * W)
    strip = z[:, x0:x1]
    t = cv2.imread(old, cv2.IMREAD_GRAYSCALE)
    best = (-1,)
    for s in np.arange(0.3, 1.5, 0.03):
        tt = cv2.resize(t, None, fx=s, fy=s)
        if tt.shape[0] >= strip.shape[0] or tt.shape[1] >= strip.shape[1]:
            continue
        r = cv2.matchTemplate(strip, tt, cv2.TM_CCOEFF_NORMED)
        _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > best[0]:
            best = (mv, ml, tt.shape)
    mv, ml, sh = best
    cx, cy = (x0 + ml[0] + sh[1] / 2) / W, (ml[1] + sh[0] / 2) / Hh
    hw, hh = sh[1] / 2 / W, sh[0] / 2 / Hh
    f, H = PAGE2F[p]
    c = tomus(H, [(cx, cy), (cx - hw, cy - hh), (cx + hw, cy + hh)])
    size = float(max(abs(c[2] - c[1])))
    return f, float(c[0][0]), float(c[0][1]), size, float(mv)


def side_view(f, x, y, r, out):
    import pymupdf
    p = HOM[f]['page']
    H = np.array(HOM[f]['H'])
    pix = pymupdf.open(os.path.join(SRC, 'mawangdui-hi.pdf'))[p - 1].get_pixmap(dpi=400, colorspace=pymupdf.csGRAY)
    z = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    S = np.diag([1 / pix.width, 1 / pix.height, 1.0])
    T = np.array([[1, 0, -(x - r)], [0, 1, -(y - r)], [0, 0, 1.0]])
    wz = cv2.cvtColor(cv2.warpPerspective(z, T @ H @ S, (2 * r, 2 * r)), cv2.COLOR_GRAY2BGR)
    m = photo(f)[y - r:y + r, x - r:x + r]
    cv2.imwrite(out, np.hstack([m, np.full((m.shape[0], 8, 3), 255, np.uint8), wz[:m.shape[0], :m.shape[1]]]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('args', nargs='*')
    ap.add_argument('--wide', type=int, default=0)
    ap.add_argument('--out')
    ap.add_argument('--sheet')
    ap.add_argument('--find')
    ap.add_argument('--at', nargs=4)
    ap.add_argument('--side', nargs=4)
    a = ap.parse_args()
    if a.side:
        f, x, y, r = a.side[0], *map(int, a.side[1:])
        side_view(f, x, y, r, (out := a.out or tmp('hn_side.png'))); print(out); return
    if a.at:
        f, x, y, s = a.at
        im, _ = tight(photo(f), float(x), float(y), float(s))
        cv2.imwrite(a.out, im); print(a.out, im.shape[1::-1]); return
    if a.find:
        f, x, y, s, score = find_old(a.find, a.args[0])
        im, (mx, my, side) = tight(photo(f), x, y, s)
        out = a.out or tmp('hn_find.png')
        cv2.imwrite(out, im)
        print(out, f, 'centre', int(mx), int(my), 'side', int(side), 'match %.2f' % score)
        return
    col, half = a.args[0], a.args[1]
    k = key(col, half)
    strip, f, M = column_strip(k, a.wide)
    if len(a.args) < 3:
        out = a.out or tmp(f'hn_{k}.png')
        cv2.imwrite(out, strip)
    segs = segment(column_strip(k, 0)[0])
    s0, _, M0 = column_strip(k, 0)
    sheet = s0.copy()
    for i, (y0, y1) in enumerate(segs):
        cv2.line(sheet, (0, y0), (12, y0), (0, 255, 0), 2)
        cv2.putText(sheet, str(i), (2, (y0 + y1) // 2), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)
    sh = a.sheet or tmp(f'hn_{k}_sheet.png')
    cv2.imwrite(sh, sheet)
    print(f, 'column', k, len(segs), 'glyphs; sheet', sh)
    if len(a.args) >= 3:
        n = int(a.args[2])
        y0, y1 = segs[n]
        cx, cy = s0.shape[1] / 2, (y0 + y1) / 2
        c = strip_to_photo(M0, cx, cy)
        im, _ = tight(photo(f), c[0], c[1], max(y1 - y0, s0.shape[1] * .8))
        out = a.out or tmp(f'hn_{k}_{n}.png')
        cv2.imwrite(out, im)
        print(out, 'centre', int(c[0]), int(c[1]))


if __name__ == '__main__':
    main()

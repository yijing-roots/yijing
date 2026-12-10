import os
"""seeds -> tracked columns. usage: seedtrack.py PAGE [x@y ...]  (if no seeds: shear peaks)"""
import sys, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import silk, numpy as np, cv2, pymupdf
OUT=os.environ.get('OUT', '/tmp/')
_c = {}
def ink(p):
    if p not in _c:
        a = 255 - np.asarray(silk.render(p, 100), dtype=np.float32); a[a < 70] = 0; _c[p] = a
    return _c[p]
def trackcol(p, x, y, pitch=.031, step=.015):
    a = ink(p); H, W = a.shape
    pts = []
    for direction in (1, -1):
        cx, cy = x, y; miss = 0
        while .04 < cy < .9 and miss < 7:
            r0, r1 = int((cy - step) * H), int((cy + step) * H)
            c0, c1 = int((cx - .36 * pitch) * W), int((cx + .36 * pitch) * W)
            win = a[r0:r1, c0:c1]
            m = win.sum(axis=0)
            if m.sum() > 255 * 40:
                nx = (c0 + (m * np.arange(len(m))).sum() / m.sum()) / W
                cx = cx + 0.5 * (nx - cx)
                pts.append((cy, cx, m.sum())); miss = 0
            else: miss += 1
            cy += direction * step
    return pts
def line(pts):
    ys = np.array([q[0] for q in pts]); xs = np.array([q[1] for q in pts]); w = np.array([q[2] for q in pts])
    if np.ptp(ys) < .15: return float(np.average(xs, weights=w)), 0.0, ys.min(), ys.max()
    s, c = np.polyfit(ys - .5, xs, 1, w=np.sqrt(w)); return float(c), float(s), ys.min(), ys.max()
def draw(p, cols, out, labels):
    d = pymupdf.open('srcmat/mawangdui-hi.pdf')
    pix = d[p - 1].get_pixmap(dpi=80, colorspace=pymupdf.csGRAY)
    z = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    im = cv2.cvtColor(z, cv2.COLOR_GRAY2BGR); H, W = z.shape
    for (c, s, ya, yb), lab in zip(cols, labels):
        for y0, y1, col in ((.04, .9, (0, 200, 255)), (ya, yb, (0, 0, 255))):
            cv2.line(im, (int((c + s * (y0 - .5)) * W), int(y0 * H)), (int((c + s * (y1 - .5)) * W), int(y1 * H)), col, 1)
        cv2.putText(im, lab, (int((c + s * (.04 - .5)) * W) - 6, 14 + (len(lab) % 2) * 0), 0, 0.35, (255, 0, 0), 1)
    cv2.imwrite(out, im[:, int(W * .2):int(W * .86)])
if __name__ == '__main__':
    p = int(sys.argv[1]); c0, c1, h = silk.PAGES[p]
    seeds = [tuple(map(float, s.split('@'))) for s in sys.argv[2:]]
    cols = [line(trackcol(p, x, y)) for x, y in seeds]
    cols.sort(key=lambda v: -v[0])
    print(p, 'n', c1 - c0 + 1, 'found', len(cols))
    for i, c in enumerate(cols): print(c0 + i, '%.4f %+.4f  y %.2f-%.2f' % c)
    draw(p, cols, OUT + f's{p}.png', [str(c0 + i) for i in range(len(cols))])
    json.dump({f'{c0+i}{h}': [p, round(c[0], 4), round(c[1], 4)] for i, c in enumerate(cols)}, open(OUT + f's{p}.json', 'w'))

def auto(p, extra=()):
    from bands import bandpeaks
    res, _ = bandpeaks(p, nb=8)
    seeds = [(x, y) for y, xs, pr in res for x in xs if .2 < x < .86] + list(extra)
    cols = []
    for x, y in seeds:
        pts = trackcol(p, x, y)
        if len(pts) < 2: continue
        c = line(pts)
        if c[3] - c[2] < .05: continue
        # same column as one already found? compare x over common y range
        dup = False
        for i, d in enumerate(cols):
            ya, yb = max(c[2], d[2]), min(c[3], d[3])
            ym = (ya + yb) / 2 if ya < yb else .5
            if abs((c[0] + c[1] * (ym - .5)) - (d[0] + d[1] * (ym - .5))) < .4 * .031:
                dup = True
                if c[3] - c[2] > d[3] - d[2]: cols[i] = c
                break
        if not dup: cols.append(c)
    return sorted(cols, key=lambda v: -v[0])

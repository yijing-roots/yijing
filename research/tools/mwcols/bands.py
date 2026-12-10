import os
import sys, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import silk, numpy as np, cv2
from scipy.signal import find_peaks
OUT=os.environ.get('OUT', '/tmp/')
def bandpeaks(p, nb=10, y0=.08, y1=.86):
    im = silk.render(p, 100); a = 255 - np.asarray(im, dtype=np.float32); H, W = a.shape
    res = []
    for b in range(nb):
        ya, yb = y0 + (y1 - y0) * b / nb, y0 + (y1 - y0) * (b + 1) / nb
        prof = a[int(H * ya):int(H * yb)].sum(axis=0)
        k = max(3, int(W * 0.006)); prof = np.convolve(prof, np.ones(k) / k, mode='same')
        pk, pr = find_peaks(prof, distance=W * 0.018, prominence=prof.max() * 0.12)
        res.append(((ya + yb) / 2, pk / W, pr['prominences'] / prof.max()))
    return res, a
def chains(res, pitch=0.031):
    # link peaks band to band (allow drift 0.35 pitch)
    tracks = []
    for y, xs, pr in res:
        for x in xs:
            best = None
            for t in tracks:
                if abs(t[-1][1] - x) < 0.35 * pitch and t[-1][0] < y:
                    if best is None or abs(t[-1][1] - x) < abs(best[-1][1] - x): best = t
            if best: best.append((y, x))
            else: tracks.append([(y, x)])
    return tracks
if __name__ == '__main__':
    for p in silk.PAGES:
        res, a = bandpeaks(p)
        tr = [t for t in chains(res) if len(t) >= 2]
        tr.sort(key=lambda t: -np.mean([x for _, x in t]))
        print(p, silk.PAGES[p], len(tr), ' '.join('%.3f/%d' % (np.mean([x for _, x in t]), len(t)) for t in tr))
        H, W = a.shape
        im = cv2.cvtColor((255 - a).astype(np.uint8), cv2.COLOR_GRAY2BGR)
        for i, t in enumerate(tr):
            for y, x in t: cv2.circle(im, (int(x * W), int(y * H)), 4, (0, 0, 255), -1)
            cv2.putText(im, str(i), (int(t[0][1] * W) - 5, int(t[0][0] * H) - 10), 0, 0.5, (255, 0, 0), 2)
        cv2.imwrite(OUT + f'b{p}.png', cv2.resize(im[:, int(W * .18):int(W * .88)], None, fx=.7, fy=.7))

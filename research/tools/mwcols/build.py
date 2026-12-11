"""Builds the Mawangdui column map (mwhn_cols.json) from the tracked text columns (det_*.json,
made with seedtrack.auto on each page) and the hand-checked numbering M (see the README).
"""
import json, os, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open('det_19_20_21_22_23_24_25_17_15.json')); d.update(json.load(open('det_14_16_18.json')))
old = json.load(open('silk_columns_old.json'))  # p.24 was already corrected by hand in the old mwhn_cols.json
old.update({k: v for k, v in json.load(open('../mwhn_cols.json')).items() if v[0] == 24})
PAGES = {14: (1, 16, 'u'), 15: (1, 16, 'l'), 16: (17, 31, 'u'), 17: (17, 31, 'l'),
         18: (32, 46, 'u'), 19: (32, 46, 'l'), 20: (47, 64, 'u'), 21: (47, 64, 'l'),
         22: (65, 80, 'u'), 23: (65, 80, 'l'), 24: (81, 96, 'u'), 25: (81, 96, 'l')}
# detected columns (right to left, index in det list) -> column number; None = drop
M = {
 14: list(range(1, 17)),
 15: [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 15],
 16: list(range(17, 32)),
 17: [17, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31],
 18: list(range(32, 47)) + [None],
 19: [33, 34, 35, 36, 37, 39, 41, 43, 44, 46, None],
 20: list(range(47, 65)),
 21: [48, 49, 50, 51, 53, 55, 56, 57, 59, 61, 62, 63, 64],
 22: [None] + list(range(66, 81)),
 23: [66, 68, 69, 70, 71, 73, 75, 77, 79, 80],
 25: [82, None, 84, 85, 86, 88, 90, 91, 92, 94, 95],
}
out = {}
for p, (c0, c1, h) in PAGES.items():
    if p == 24:
        for c in range(c0, c1 + 1): out[f'{c}{h}'] = old[f'{c}{h}'][:2] + [0.0]
        continue
    det = d[str(p)]
    assert len(det) == len(M[p]), (p, len(det), len(M[p]))
    known = {n: det[i] for i, n in enumerate(M[p]) if n}
    ks = sorted(known)
    assert all(known[a][0] > known[b][0] for a, b in zip(ks, ks[1:])), p
    pitch = np.median([(known[a][0] - known[b][0]) / (b - a) for a, b in zip(ks, ks[1:])])
    sl = float(np.median([v[1] for v in known.values()]))
    for c in range(c0, c1 + 1):
        if c in known:
            out[f'{c}{h}'] = [p, round(known[c][0], 4), round(known[c][1], 4)]
        else:
            lo = [k for k in ks if k < c]; hi = [k for k in ks if k > c]
            if lo and hi:
                a, b = lo[-1], hi[0]; x = known[a][0] + (known[b][0] - known[a][0]) * (c - a) / (b - a)
            elif lo: x = known[lo[-1]][0] - pitch * (c - lo[-1])
            else: x = known[hi[0]][0] + pitch * (hi[0] - c)
            out[f'{c}{h}'] = [p, round(float(x), 4), round(sl, 4), 'no text found']
# the columns that bend (59-64上, measured by hand on the museum photo and Zhang's, 2026-12-11):
# their knots [[y, x], ...] are kept in knots.json and appended here
for k, kn in json.load(open('knots.json')).items():
    ys, xs = [a for a, _ in kn], [b for _, b in kn]
    out[k] = [out[k][0], round(float(np.interp(0.5, ys, xs)), 4), round(float(np.polyfit(ys, xs, 1)[0]), 4), kn] + [v for v in out[k][3:] if isinstance(v, str)]
json.dump(out, open('mwhn_cols_new.json', 'w'), indent=0, ensure_ascii=False)  # check, then copy to ../mwhn_cols.json
for p in PAGES:
    xs = [(int(k[:-1]), v[1]) for k, v in out.items() if v[0] == p]
    print(p, ' '.join('%d:%.3f' % t for t in sorted(xs)))

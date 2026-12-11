import os
import re, glob, os, json, subprocess, sys
import numpy as np, cv2, pymupdf
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
import yaml
idx = yaml.safe_load(open('research/index.yaml'))
seq = {}
for k, v in idx.items():
    if isinstance(v, list) and v and isinstance(v[0], dict) and 'mw_seq' in v[0]:
        for h in v: seq[h['kingwen']] = (h['mw_seq'], h['name_mw'])
cols = json.load(open('research/tools/mwhn_cols.json'))
links = {}
for f in glob.glob('content/yijing/hex/Hex*.md'):
    t = open(f).read()
    m = re.search(r'\n\s+mw: ?\|?\n?([^\n]*(\n\s{6,}[^\n]*)*)', t)
    for mm in re.finditer(r'\[\[([^\]]+-mw)\]\]', t):
        links.setdefault(mm.group(1), set()).add(os.path.basename(f)[3:5])
d = pymupdf.open('srcmat/mawangdui-hi.pdf'); pages = {}
def page(p):
    if p not in pages:
        pix = d[p-1].get_pixmap(dpi=300, colorspace=pymupdf.csGRAY)
        pages[p] = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    return pages[p]
for f in sorted(glob.glob('content/chinese/usage/*-mw.pt-br.md')):
    name = os.path.basename(f)[:-9]
    t = open(f).read()
    m = re.search(r'\(/chinese/pict/([^)]*-mw-original-wbg\.png)\)\s*\n+::: figcaption\n[^\n]*p\.(\d+) do PDF', t)
    if not m: continue
    p = int(m.group(2))
    if not 14 <= p <= 25: continue
    tpl = cv2.imread('content/chinese/pict/' + m.group(1), cv2.IMREAD_GRAYSCALE)
    if tpl is None: continue
    z = page(p); best = (-1,)
    for s in (0.8, 0.9, 1.0, 1.1, 1.2):
        tt = cv2.resize(tpl, None, fx=s, fy=s)
        r = cv2.matchTemplate(z, tt, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if mv > best[0]: best = (mv, ml, tt.shape)
    mv, ml, sh = best
    x, y = (ml[0] + sh[1]/2) / z.shape[1], (ml[1] + sh[0]/2) / z.shape[0]
    def cx(v):
        kn = next((u for u in v[3:] if isinstance(u, list)), None)
        if kn: return float(np.interp(y, [a for a, _ in kn], [b for _, b in kn]))
        return v[1] + (v[2] if len(v) > 2 else 0) * (y - .5)
    cand = [(abs(cx(v) - x), k) for k, v in cols.items() if v[0] == p]
    k = min(cand)[1]
    hx = sorted(links.get(name, []))
    print(k, '%.2f' % mv, name, ' '.join('%s:%s(%d)' % (h, seq[int(h)][1], seq[int(h)][0]) for h in hx), flush=True)

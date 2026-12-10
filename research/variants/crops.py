#!/usr/bin/env python3
"""Crop the 【異文】 sections of 王化平《周易卦爻辭校釋》, following them across pages.
usage: crops.py PART FIRST LAST   (PART 1 or 2; 0-based PDF indexes)
-> crops/PART-IDX-K.png (K: 0,1,... sections starting on that page, 'c' = continuation from the previous page).
The per-row OCR tags are cached in tags/PART-IDX.json; the state (inside a 異文 section or not) is carried
from page to page, so run it on a continuous range."""
import sys, os, subprocess, pymupdf, io, json, re
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'srcmat', 'variants')  # crops/ and tags/ (from the book: not in git)
PDF = {'1': '../周易卦爻辞校释(精)_出土文献综合研究专刊.pdf', '2': '../卦爻辞校释 部分2.pdf'}
part, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
d = pymupdf.open(os.path.join(R, PDF[part]))
for x in ('crops', 'tags'): os.makedirs(os.path.join(R, x), exist_ok=True)
LINE = re.compile(r'^((初|上|用)[六九]|[六九][二三四五]|[六九])[:：;；,，]')
def kind(t):
    if len(t) < 9 and ('異文' in t or '異' in t): return 'Y'
    if len(t) < 9 and any(x in t for x in ('易傳', '易傅', '釋義', '釋議')): return 'E'
    if LINE.match(t) or (len(t) < 45 and re.search(r'[下上].{0,3}[上下].{0,6}[:：]', t[:14])): return 'H'
    return ''
inside = False
for i in range(a, b + 1):
    pm = d[i].get_pixmap(dpi=150); im = Image.open(io.BytesIO(pm.tobytes('png'))).convert('L')
    w, h = im.size; px = im.load()
    dark = [sum(1 for x in range(0, w, 3) if px[x, y] < 120) for y in range(h)]
    rows = []; y = 0
    while y < h:
        if dark[y] > 2:
            y0 = y
            while y < h and dark[y] > 2: y += 1
            if y - y0 > 8: rows.append((y0, y))
        y += 1
    tf = os.path.join(R, 'tags', f'{part}-{i:03d}.json')
    if os.path.exists(tf) and json.load(open(tf))['rows'] == rows: tags = json.load(open(tf))['tags']
    else:
        tags = []
        for (y0, y1) in rows:
            c = im.crop((0, max(0, y0 - 3), w, min(h, y1 + 3))); bio = io.BytesIO(); c.save(bio, 'png')
            t = subprocess.run(['tesseract', 'stdin', 'stdout', '-l', 'chi_tra', '--psm', '7'], input=bio.getvalue(), capture_output=True).stdout.decode()
            tags.append(t.replace(' ', '').strip())
        json.dump({'rows': rows, 'tags': tags}, open(tf, 'w'), ensure_ascii=False)
    # skip running head (first row) and page number (last row)
    body = list(range(1, len(rows) - 1)) if len(rows) > 2 else []
    segs = []; cur = None
    for j in body:
        k = kind(tags[j])
        if k == 'Y':
            if cur: segs.append(cur)
            hd = j - 1 if j - 1 in body and kind(tags[j - 1]) == 'H' else j
            cur = [str(sum(1 for s in segs if s[0] != 'c')), hd, j]; inside = True
        elif k in ('E', 'H'):
            if cur: segs.append(cur); cur = None
            inside = False
        elif inside:
            if cur is None: cur = ['c', j, j]
            cur[2] = j
    if cur: segs.append(cur)
    import glob
    for old in glob.glob(os.path.join(R, 'crops', f'{part}-{i:03d}-*.png')): os.remove(old)
    for name, s, e in segs:
        im.crop((150, rows[s][0] - 6, w - 150, rows[e][1] + 6)).save(os.path.join(R, 'crops', f'{part}-{i:03d}-{name}.png'))
    print(i, len(segs), flush=True)

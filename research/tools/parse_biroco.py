#!/usr/bin/env python3
"""Parse mw-sh-re-unicode.pdf (biroco) into srcmat/biroco.yaml.

For every hexagram (King Wen order) and every statement (judgement + lines),
extracts the 今 (traditional), 帛 (Mawangdui) and 竹 (Shanghai) texts.
Inline images (characters missing from Unicode) are kept as ⟨p<page>_<n>⟩
markers and the image files are written to srcmat/biroco_img/ so they can be
looked at.  NOTE: this is biroco's text, with *his* editorial punctuation and
his [ ] lacunae filled from the received text: a pointer, not a source of truth.

Usage: python3 -I research/tools/parse_biroco.py
"""
import os, re, yaml, shutil
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), '..', 'srcmat')
PDF = os.path.join(SRC, 'mw-sh-re-unicode.pdf')
IMGDIR = os.path.join(SRC, 'biroco_img')
os.makedirs(IMGDIR, exist_ok=True)

doc = pymupdf.open(PDF)
rows = []  # (page, text)
for pno, page in enumerate(doc, 1):
    items = []  # (x0, y0, x1, y1, text)
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    x0, y0, x1, y1 = c['bbox']
                    items.append((x0, y0, x1, y1, c['c']))
    for n, im in enumerate(sorted(page.get_image_info(xrefs=True), key=lambda i: (i['bbox'][1], i['bbox'][0])), 1):
        name = f'p{pno:02d}_{n}'
        x0, y0, x1, y1 = im['bbox']
        items.append((x0, y0, x1, y1, f'⟨{name}⟩'))
        pix = pymupdf.Pixmap(doc, im['xref'])
        if pix.n - pix.alpha >= 4: pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        pix.save(os.path.join(IMGDIR, name + '.png'))
    # cluster into visual rows by vertical centre
    items.sort(key=lambda t: (t[1] + t[3]) / 2)
    groups = []
    for it in items:
        cy = (it[1] + it[3]) / 2
        if groups and abs(groups[-1][0] - cy) <= 7:
            groups[-1][1].append(it)
        else:
            groups.append([cy, [it]])
    for cy, g in groups:
        g.sort(key=lambda t: t[0])
        text = ''
        prev_x1 = None
        for x0, y0, x1, y1, ch in g:
            if prev_x1 is not None and x0 - prev_x1 > 9 and not ch.isspace():
                text += ' '
            text += ch; prev_x1 = x1
        # a row may contain the start of a new (帛)/(竹) entry: split there
        cuts = [m.start() for m in re.finditer(r'(?:\d+\.\s*)?（[帛竹今]）', text)]
        cuts = sorted(set([0] + cuts + [len(text)]))
        for a, b in zip(cuts, cuts[1:]):
            if text[a:b].strip():
                rows.append((pno, text[a:b]))


# --- structure
hexes = {}
cur_hex = None; cur = None; field = None
LINE_NAMES = ['初', '二', '三', '四', '五', '上', '用']


def norm_key(trad):
    """Return statement key: 'J' for judgement, L1..L6, L7 (用九/用六)."""
    s = re.sub(r'[\s　]', '', trad)
    for i, ln in enumerate(['初', None, None, None, None, '上', '用']):
        pass
    if re.match(r'^(初[六九])', s): return 'L1'
    m = re.match(r'^[六九]([二三四五])', s)
    if m: return 'L' + str('二三四五'.index(m.group(1)) + 2)
    if re.match(r'^上[六九]', s): return 'L6'
    if re.match(r'^用[六九]', s): return 'L7'
    return 'J'


state = None  # 'jin_simpl', 'jin_trad', 'bo', 'zhu'
for page, line in rows:
    s = line.strip()
    if not s or s.startswith('【附】'):
        continue
    m = re.match(r'^(\d+)\.\s*（今）(.*)$', s)
    if m:
        cur_hex = int(m.group(1)); hexes.setdefault(cur_hex, {'page': page, 'statements': {}})
        cur = {'page': page, 'simpl': m.group(2), 'trad': '', 'bo': '', 'zhu': ''}; state = 'simpl'
        hexes[cur_hex]['_cur'] = cur; hexes[cur_hex]['statements']['_J'] = cur
        continue
    m = re.match(r'^（今）(.*)$', s)
    if m and cur_hex:
        cur = {'page': page, 'simpl': m.group(1), 'trad': '', 'bo': '', 'zhu': ''}; state = 'simpl'
        hexes[cur_hex]['statements'][f'_{len(hexes[cur_hex]["statements"])}'] = cur
        continue
    m = re.match(r'^(?:\d+\.\s*)?（帛）(.*)$', s)
    if m and cur:
        cur['bo'] = m.group(1); state = 'bo'
        mm = re.match(r'^(\d+)\.', s)
        if mm: hexes[cur_hex]['mw_seq'] = int(mm.group(1))
        continue
    m = re.match(r'^（竹）(.*)$', s)
    if m and cur:
        cur['zhu'] = m.group(1); state = 'zhu'; continue
    if not cur:
        continue
    # continuation / traditional line
    if state == 'simpl':
        # the traditional line starts after the simplified one; simplified lines
        # wrap only when long, and the traditional line starts with the same
        # first char(s) as the simplified one (or a 《 for judgements)
        first = cur['simpl'].lstrip(' 　')[:1]
        if s[:1] == first or s.startswith('《'):
            cur['trad'] = s; state = 'trad'
        else:
            cur['simpl'] += s
    elif state == 'trad':
        cur['trad'] += s
    elif state == 'bo':
        cur['bo'] += s
    elif state == 'zhu':
        cur['zhu'] += s

out = {}
for k, h in sorted(hexes.items()):
    st = {}
    for _, c in h['statements'].items():
        key = norm_key(c['trad'] or c['simpl'])
        if key in st:  # should not happen; keep both
            key = key + '_dup'
        st[key] = {kk: re.sub(r'\s+', ' ', v).strip() for kk, v in c.items() if kk not in ('simpl', 'page') and v != ''}
        st[key]['page'] = c['page']
    out[k] = {'page': h['page'], 'mw_seq': h.get('mw_seq'), 'statements': st}

yaml.safe_dump(out, open(os.path.join(SRC, 'biroco.yaml'), 'w'), allow_unicode=True, sort_keys=False, width=200)
n_img = len(os.listdir(IMGDIR))
print('hexagrams:', len(out), 'images:', n_img)
for k, h in out.items():
    keys = list(h['statements'])
    if sorted(keys) != sorted(['J', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6'] + (['L7'] if k in (1, 2) else [])):
        print('WARN hex', k, keys)

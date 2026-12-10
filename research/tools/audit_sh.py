#!/usr/bin/env python3
"""Compare zhouyi.sh fields with Shaughnessy's Unearthing the Changes (PyMuPDF keeps PUA chars).

python3 -I research/tools/audit_sh.py [--write srcmat/sh_shaughnessy.yaml]
"""
import os, re, sys, yaml
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), '..', 'srcmat')
HEX = os.path.join(SRC, '..', 'content', 'yijing', 'hex')
doc = pymupdf.open(os.path.join(SRC, 'edward-manuscripts.pdf'))
idx = yaml.safe_load(open(os.path.join(HERE, '..', 'index.yaml')))

CJK = lambda c: ('㐀' <= c <= '鿿') or (0xE000 <= ord(c) <= 0xF8FF) or ord(c) >= 0x20000 or c in '…■□▪'


def strip_text(pno):
    """Chinese text of the strips on a page (lines that start with 'N.' and their continuations)."""
    lines = doc[pno - 1].get_text().splitlines()
    out = []; on = False
    for l in lines:
        s = l.strip()
        m = re.match(r'^(\d+a?)\.\s*(.*)$', s)
        if m and m.group(2) and CJK(m.group(2)[0]):
            on = True; out.append(m.group(2)); continue
        if on:
            if s and all(CJK(c) or c in ' /' for c in s):
                out.append(s)
            else:
                on = False
    return ''.join(out)


SPLIT = re.compile(r'(初[六九]|[六九][二晶四五]|上[六九])')
KEY = {'初': 1, '二': 2, '晶': 3, '四': 4, '五': 5, '上': 6}


def split_lines(t):
    t = t.replace(' ', '').replace('/', '')
    parts = SPLIT.split(t)
    res = {}
    if parts[0]: res['J'] = parts[0]
    for i in range(1, len(parts), 2):
        k = parts[i]
        n = KEY[k[0]] if k[0] in '初上' else KEY[k[1]]
        res[f'L{n}'] = k + parts[i + 1]
    return res


def norm(s):
    s = re.sub(r'\[\[sh-[a-z-]+\]\]', '', s or '')
    s = re.sub(r'\[\[[^\]]+\]\]', '◇', s)      # wikilinked custom char
    return re.sub(r'[\s/]', '', s)


def same(a, b):
    a, b = norm(a), norm(b)
    if len(a) != len(b): return False
    return all(x == y or x == '◇' or y == '◇' or (0xE000 <= ord(y) <= 0xF8FF and x == '◇') for x, y in zip(a, b))


report = {}
for h in idx['hexagrams']:
    if 'unearthing_sh_page' not in h: continue
    k = h['kingwen']
    t = strip_text(h['unearthing_sh_page'])
    # the hexagram glyph (䷀-䷿) starts the judgement
    t = re.sub(r'[䷀-䷿]', '', t)
    parts = split_lines(t)
    report[k] = parts
    for key, txt in parts.items():
        f = os.path.join(HEX, f'Hex{k:02d}.md' if key == 'J' else f'Hex{k:02d}{key}.md')
        d = yaml.safe_load(open(f).read().split('---')[1])
        cur = ((d.get('zhouyi') or {}).get('sources') or {}).get('sh')
        if not same(cur, txt):
            print(f'{os.path.basename(f)}\n   file: {norm(cur)!r}\n   shau: {norm(txt)!r}')

if '--write' in sys.argv:
    yaml.safe_dump(report, open(sys.argv[sys.argv.index('--write') + 1], 'w'), allow_unicode=True)

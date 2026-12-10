#!/usr/bin/env python3
"""Where a character is used in the manuscript sources (mw, sh, fu, tsi, ma, wj, xp, dh) and which received character stands in its place.
usage: msuse.py C [C...]"""
import sys, os, re, glob, yaml, difflib
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
P = re.compile(r'[：，。；、！？「」『』\s　]')
def clean(v):
    v = re.sub(r'\[\[([^\]]+?)(-mw|-sh)?\]\]', lambda m: m.group(1) if len(m.group(1)) == 1 else '□', str(v))
    return P.sub('', v)
rows = []
for f in sorted(glob.glob(os.path.join(R, 'content/yijing/hex/Hex*.md'))):
    y = yaml.safe_load(open(f).read().split('---')[1]); n = os.path.basename(f)[:-3]
    for sec in ('name', 'zhouyi'):
        s = (y.get(sec) or {}).get('sources') or {}
        if 're' not in s: continue
        re_ = clean(s['re'])
        for k, v in s.items():
            if k in ('re', 'sg', 'si'): continue
            rows.append((n + ('' if sec == 'zhouyi' else ' (nome)'), k, clean(v), re_))
for c in sys.argv[1:]:
    print('==', c)
    for n, k, v, r in rows:
        if c not in v: continue
        sm = difflib.SequenceMatcher(None, v, r, autojunk=False)
        for i, ch in enumerate(v):
            if ch != c: continue
            cp = '?'
            for op, a1, a2, b1, b2 in sm.get_opcodes():
                if a1 <= i < a2:
                    cp = r[b1 + (i - a1)] if op == 'equal' else (r[b1:b2] if op == 'replace' else '—')
            print(f'  {k}\t{n}\t{cp}\t{v[max(0,i-4):i+5]}')

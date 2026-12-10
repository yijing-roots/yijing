#!/usr/bin/env python3
"""One-screen overview of a hexagram for transcription work.

  python3 -I hexinfo.py KINGWEN

Prints the index entry (pages in every PDF), biroco's 帛/竹 text per statement and
the current name/mw/sh/sh2/fu values of the hexagram files (PUA chars as \\uXXXX).
"""
import os, sys, glob, yaml

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
kw = int(sys.argv[1])
idx = yaml.safe_load(open(os.path.join(ROOT, 'research', 'index.yaml'), encoding='utf-8'))
h = [x for x in idx['hexagrams'] if x['kingwen'] == kw][0]
print({k: v for k, v in h.items()})
bi = yaml.safe_load(open(os.path.join(ROOT, 'srcmat', 'biroco.yaml'), encoding='utf-8'))[kw]['statements']


def show(v):
    if v is None: return None
    v = v if isinstance(v, str) else str(v)
    return ''.join(c if not (0xE000 <= ord(c) <= 0xF8FF) else '\\u%04x' % ord(c) for c in v.strip())


files = {'J': f'Hex{kw:02d}.md'}
for i in range(1, 7): files[f'L{i}'] = f'Hex{kw:02d}L{i}.md'
files['L7'] = f'Hex{kw:02d}_ALL.md'
for k in ['J'] + [f'L{i}' for i in range(1, 8)]:
    b = bi.get(k, {})
    print(f'--- {k}  biroco 帛: {b.get("bo")}  |  竹: {b.get("zhu")}')
    f = os.path.join(ROOT, 'content', 'yijing', 'hex', files[k])
    if not os.path.exists(f):
        print('    (no file)'); continue
    d = yaml.safe_load(open(f, encoding='utf-8').read().split('---')[1]) or {}
    if k == 'J':
        ns = (d.get('name') or {}).get('sources') or {}
        print('    name:', {x: show(ns.get(x)) for x in ('re', 'mw', 'sh', 'sh2') if ns.get(x)})
    zs = (d.get('zhouyi') or {}).get('sources') or {}
    for x in ('re', 'mw', 'sh', 'sh2', 'fu'):
        if zs.get(x) is not None: print(f'    {x}: {show(zs.get(x))}')

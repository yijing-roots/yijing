#!/usr/bin/env python3
"""Writes `source_notes: {dh: <manuscript>}` next to every `sources:` block that has a `dh` value,
from the per-manuscript lists p*.tsv. Changes nothing else (inserts two lines per block).
usage: notes.py [--dry]"""
import os, re, sys, glob
D = os.path.dirname(os.path.abspath(__file__)); HEX = os.environ.get('HEXDIR', os.path.join(D, '../../content/yijing/hex'))
MS = {'p2532': 'P.2532', 'p2616': 'P.2616', 'p2530': 'P.2530', 'p3683': 'P.3683', 'p3640': 'P.3640', 'p2619': 'P.2619'}
ms, val = {}, {}
for f in glob.glob(os.path.join(D, 'p*.tsv')):
    k = os.path.basename(f)[:-4]
    for l in open(f):
        if l.startswith('#') or not l.strip(): continue
        c = l.rstrip('\n').split('\t'); line = c[0]
        name = MS[k]
        # the 校釋 cites the part of the roll from Hex61L3 on as P.3872 B
        if k == 'p2619' and line >= 'Hex61L3': name = 'P.3872 B'
        ms[line] = name; val[line] = c[1] if len(c) > 1 else ''
dry = '--dry' in sys.argv; done = 0; problems = []
for path in sorted(glob.glob(os.path.join(HEX, 'Hex*.md'))):
    stem = os.path.basename(path)[:-3]; lines = open(path).read().split('\n')
    out = []; i = 0; changed = False
    # find top-level sections; within each, a `  sources:` block with `    dh:`
    n = len(lines); inserts = []
    for si, l in enumerate(lines):
        if l == '  sources:':
            j = si + 1; has_dh = False
            while j < n and (lines[j].startswith('   ') or lines[j].strip() == ''):
                if lines[j].startswith('    dh:'): has_dh = True
                j += 1
            # j: first line of the next key (indent <= 2) or the end; step back over blank lines
            k = j
            while k > si + 1 and lines[k - 1].strip() == '': k -= 1
            if not has_dh: continue
            # already has notes?
            seg = '\n'.join(lines[j:j + 3])
            if any(x.startswith('  source_notes:') for x in lines[si:j + 1]): continue
            m = ms.get(stem)
            if not m: problems.append(f'{stem}: dh without a manuscript in the lists'); continue
            inserts.append((k, ['  source_notes:', f'    dh: {m}']))
    for k, new in reversed(inserts): lines[k:k] = new
    if inserts:
        done += len(inserts)
        if not dry: open(path, 'w').write('\n'.join(lines))
for line in ms:
    if not os.path.exists(os.path.join(HEX, line + '.md')): problems.append(f'{line}: no file')
print('blocks:', done); print('\n'.join(problems))

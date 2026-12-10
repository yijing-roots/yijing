#!/usr/bin/env python3
"""Resolve git conflict blocks by keeping both sides (ours, then theirs, without duplicate lines).
Superseded by merge_shared.py (section-aware). For the shared, append-only files (notes/review.md, research/charmanual/forms.yaml, titles.tsv,
research/uses/curated.md) when 元 merges an agent's branch. Usage: union_merge.py FILE..."""
import re, sys
for f in sys.argv[1:]:
    s = open(f).read()
    def r(m):
        a, b = m.group(1), m.group(2)
        seen = set(a.splitlines())
        extra = ''.join(l for l in b.splitlines(True) if l.rstrip('\n') == '' or l.rstrip('\n') not in seen)
        return a + extra
    s2 = re.sub(r'<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n', r, s, flags=re.S)
    open(f, 'w').write(s2)
    print(f, 'markers left:', s2.count('<<<<<<<'))

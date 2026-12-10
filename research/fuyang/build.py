#!/usr/bin/env python3
"""Build the `fu` value of every line from hzq.txt (our reading of 韓自強's 釋文).
build.py            -> prints KEY<TAB>value (KEY = HexNN or HexNNLk; '\\n' joins the strips that do not touch)
Rules: each strip segment is a fragment; a segment that starts with ・ starts the line, a segment followed on the
same strip by the next line ends the line; elsewhere … marks the lost text. Strips are kept in strip order."""
import re, sys, collections
segs = collections.defaultdict(list)
for ln in open(__file__.rsplit('/', 1)[0] + '/hzq.txt'):
    if ln.startswith('#') or not ln.strip(): continue
    n, rest = ln.rstrip('\n').split('\t')
    parts = rest.split(' | ')
    for k, p in enumerate(parts):
        key, text = p.split(' ', 1)
        guess = key.endswith('?'); key = key.rstrip('?')
        if key == 'Hex33L6': continue  # the lost character before strip 165's ・初九 (not placed)
        segs[key].append(dict(n=int(n), text=text, start=k > 0 or text.startswith('・') or text.startswith('䷀') or re.match('[䷀-䷿]', text) is not None,
                              end=k < len(parts) - 1, guess=guess))
out = {}
for key, ss in segs.items():
    v = ''
    for i, s in enumerate(ss):
        t = s['text']
        if not s['start'] and not v.endswith('…'): t = '…' + t
        if not s['end']: t += '…'
        v += t
    out[key] = v
def hk(k):
    m = re.match(r'Hex(\d+)(?:L(\d))?', k); return (int(m[1]), int(m[2] or 0))
for k in sorted(out, key=hk):
    print(f"{k}\t{out[k]}\t{','.join(str(s['n']) for s in segs[k])}{'\t?' if any(s['guess'] for s in segs[k]) else ''}")

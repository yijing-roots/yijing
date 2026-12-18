#!/usr/bin/env python3
"""List the suspicious files of the downloaded classics (research/texts): short files and leftover markup.

usage: textcheck.py [-n MIN] [DIR...]   (default: every book folder in research/texts; MIN = 200 characters)
  SHORT   fewer than MIN Chinese characters (an empty or lost chapter, an index page)
  MARKUP  leftover wiki markup: {{ }}, [[ ]], -{ }- and its variants (zh-hant:…), html tags, |param=, __TOC__, &entities;
  MANYX   many □ / ■ / □ (characters missing in the source)
The commentary editions (wsget.py --notes) hold their notes in （ ） and 〈 〉: those are not markup.
"""
import os, re, sys, glob
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'texts')
a = sys.argv[1:]
MIN = 200
if '-n' in a: i = a.index('-n'); MIN = int(a[i + 1]); del a[i:i + 2]
dirs = a or sorted(d for d in glob.glob(os.path.join(T, '*')) if os.path.isdir(d))
MARK = re.compile(r'\{\{|\}\}|\[\[|\]\]|-\{|\}-|</?[a-zA-Z][^>]*>|^\s*\|\s*\w+\s*=|__[A-Z]+__|&[a-z]+;|^=+[^=]+=+\s*$|(?<![A-Za-z])zh(?:-[a-z]+)?[:：]', re.M)
n = 0
for d in dirs:
    for f in sorted(glob.glob(os.path.join(d, '*.txt'))):
        t = open(f).read()
        c = len(re.findall(r'[㐀-鿿\U00020000-\U0003ffff]', t))
        rel = os.path.relpath(f, T)
        if c < MIN: print(f'SHORT\t{rel}\t{c}'); n += 1
        m = MARK.findall(t)
        if m: print(f'MARKUP\t{rel}\t{len(m)}\t{" ".join(sorted(set(x.strip()[:12] for x in m))[:8])}'); n += 1
        x = len(re.findall('[□■□]', t))
        if x > 20: print(f'MANYX\t{rel}\t{x}'); n += 1
print('problems:', n, file=sys.stderr)

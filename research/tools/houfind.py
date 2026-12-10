#!/usr/bin/env python3
"""Find the pages of 侯乃峰《〈周易〉文字彙校集釋》 (OCR in srcmat/ocr/hou/pNNN.txt, NNN = PDF page)
that discuss a line of the Zhouyi: scores every page by the 3-character pieces of the received text.
usage: houfind.py HexNN[Ln] [N]   -> the N best pages (default 3) with their score
       houfind.py --show PAGE     -> prints that page's OCR
Book page = PDF page - 18 (from the running heads). OCR is rough: read the page image to quote
(render with pymupdf: srcmat/〈周易〉文字彙校集釋.pdf, 0-based index = PDF page - 1)."""
import sys, os, re, glob, yaml
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'
D = R + '/srcmat/ocr/hou'
# book page where each hexagram starts (目錄); PDF page = book page + 18
TOC = [1,12,20,29,39,57,74,82,93,101,107,115,118,120,126,131,155,164,170,172,174,179,184,190,196,209,232,252,256,265,
       273,283,292,300,303,309,316,320,331,335,339,343,345,356,366,371,373,384,400,405,414,419,427,434,438,450,457,460,462,469,470,474,477,484,489]
if sys.argv[1] == '--hex':   # houfind.py --hex NN [CHAR...] -> PDF page range, and the OCR lines with CHAR (or 帛 lines)
    h = int(sys.argv[2]); a, b = TOC[h - 1] + 18, TOC[h] + 18
    print('PDF pages', a, '-', b, '(book', TOC[h - 1], '-', TOC[h], ')')
    keys = sys.argv[3:] or ['帛']
    for p in range(a, b + 1):
        for l in open(f'{D}/p{p:03d}.txt').read().split('\n'):
            if any(c in l for c in keys): print(p, l.strip()[:120])
    sys.exit()
if sys.argv[1] == '--show':
    print(open(f'{D}/p{int(sys.argv[2]):03d}.txt').read()); sys.exit()
k = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
s = open(f'{R}/content/yijing/hex/{k}.md').read()
d = yaml.safe_load(s.split('---')[1] if s.startswith('---') else s)
t = d['zhouyi']['sources']['re']
t = re.sub(r'^[初上用]?[六九][二三四五]?：', '', t.strip())
t = re.sub(r'[，。：；！？、\s]', '', t)
pieces = {t[i:i + 3] for i in range(len(t) - 2)}
sc = []
for f in glob.glob(D + '/p*.txt'):
    x = re.sub(r'\s', '', open(f).read())
    sc.append((sum(p in x for p in pieces), int(os.path.basename(f)[1:4])))
for v, p in sorted(sc, reverse=True)[:n]:
    print(p, v, '/', len(pieces))

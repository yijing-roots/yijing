# Find N-character sequences of the received Zhouyi lines (the `re` text of content/yijing/hex) in other texts.
# Usage: python3 research/tools/zhouyi_ngrams.py REPO_ROOT N FILE...
#   e.g. python3 research/tools/zhouyi_ngrams.py . 4 research/excavated/*/*.txt
# Sequences with two or more oracle words (元亨利貞吉凶悔吝无咎厲) are skipped; loan readings in （ ） are removed
# before matching. Only proposals: read each hit in context. Texts in simplified characters will be missed.
import re, glob, sys, unicodedata
base = sys.argv[1]
lines = {}
for f in glob.glob(base + '/content/yijing/hex/Hex*.md'):
    t = open(f).read()
    m = re.search(r'\n\s+re: \|?\s*\n?\s*(.+)', t)
    if m:
        s = re.sub(r'[^一-鿿]', '', m.group(1))
        s = re.sub(r'^(初|上)?(九|六)(二|三|四|五)?', '', s)
        lines[f.split('/')[-1][:-3]] = s
skip = set('元亨利貞吉凶悔吝无咎厲')
grams = {}
N = int(sys.argv[2]) if len(sys.argv) > 2 else 4
for k, s in lines.items():
    for i in range(len(s) - N + 1):
        g = s[i:i+N]
        if sum(c in skip for c in g) >= 2: continue
        grams.setdefault(g, set()).add(k)
for f in sys.argv[3:]:
    t = open(f).read()
    t2 = re.sub(r'（[^）]*）', '', t)
    c = re.sub(r'[^一-鿿]', '', t2)
    for g, ks in grams.items():
        for m in re.finditer(g, c):
            print(f.split('/')[-1], ','.join(sorted(ks)), g, c[max(0, m.start()-15):m.end()+15])

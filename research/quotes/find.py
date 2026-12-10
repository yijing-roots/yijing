#!/usr/bin/env python3
"""Find quotations of the received Zhouyi (judgements and lines) in research/texts.
find.py -> prints LINE<TAB>phrase<TAB>book/file<TAB>context"""
import re, glob, os, yaml
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'
texts = {}
# the commentary editions (wsget.py --notes) quote the Yi everywhere: skipped
COMM = ('毛詩正義', '周易正義', '周禮注疏', '春秋左傳正義', '禮記正義', '論語注疏', '儀禮注疏')
for f in glob.glob(R + '/research/texts/*/*.txt'):
    b = f.split('/texts/')[1]
    if b.startswith('說文') or b.startswith('爾雅') or b.startswith('釋名') or '全覽' in b or b.split('/')[0] in COMM: continue
    texts[b] = open(f).read()
def key(k):
    m = re.match(r'Hex(\d+)(?:L(\d))?', k); return (int(m[1]), int(m[2] or 0))
lines = {}
for f in glob.glob(R + '/content/yijing/hex/Hex*.md'):
    k = os.path.basename(f)[:-3]
    if not re.fullmatch(r'Hex\d\d(L\d)?', k): continue
    s = open(f).read(); d = yaml.safe_load(s.split('---')[1] if s.startswith('---') else s)
    re_ = (d.get('zhouyi') or {}).get('sources', {}).get('re')
    if re_: lines[k] = re_.strip()
for k in sorted(lines, key=key):
    t = re.sub(r'^[初上][六九]：|^[六九][二三四五]：|^用[六九]：', '', lines[k])
    for ph in re.split(r'[，。：；！？、\s]+', t):
        if len(ph) < 4: continue
        for b, s in texts.items():
            for m in re.finditer(re.escape(ph), s):
                print(f"{k}\t{ph}\t{b}\t{s[max(0,m.start()-40):m.end()+20].replace(chr(10),' ')}")

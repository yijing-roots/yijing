#!/usr/bin/env python3
"""Find explicit quotations of the Yi (易曰, 《易》曰, 易稱, 周易曰...) in research/texts and
compare each with the received Zhouyi text, 彖 and 象 (from content/yijing/hex).
usage: yiyue.py [BOOK ...]  -> TSV: book file kind score key quote received diff context
kind: same (the quote is in the received text as it is), var (close, with differences),
none (not found: 繫辭, 文言, 說卦, lost texts...)."""
import re, glob, os, sys, yaml, difflib
R = os.path.dirname(os.path.abspath(__file__)) + '/../..'
P = r'[，。：；！？、\s「」『』“”‘’《》〈〉,.;:!?]'
def strip(s): return re.sub(P, '', s)
segs = []  # (key, field, text)
for f in glob.glob(R + '/content/yijing/hex/Hex*.md'):
    k = os.path.basename(f)[:-3]
    if not re.fullmatch(r'Hex\d\d(L\d)?', k): continue
    s = open(f).read(); d = yaml.safe_load(s.split('---')[1] if s.startswith('---') else s)
    for fld in ('zhouyi', 'tuanzhuan', 'xiangzhuan'):
        t = ((d.get(fld) or {}).get('sources') or {}).get('re')
        if t: segs.append((k, fld, strip(t)))
books = sys.argv[1:] or sorted(os.listdir(R + '/research/texts'))
skip = ('說文解字', '爾雅', '釋名') + ('毛詩正義', '周易正義', '周易集解', '經典釋文', '周禮注疏', '春秋左傳正義', '禮記正義', '論語注疏', '儀禮注疏')  # + the commentary editions
Q = re.compile(r'(?:周易|易)》?(?:曰|云|稱|有之曰)[:：]?\s*([「『“‘]?)')
CLOSE = {'「': '」', '『': '』', '“': '”', '‘': '’'}
for b in books:
    if b in skip or not os.path.isdir(R + '/research/texts/' + b): continue
    for f in sorted(glob.glob(R + '/research/texts/' + b + '/*.txt')):
        s = open(f).read()
        for m in Q.finditer(s):
            o = m.group(1); st = m.end()
            if o:
                e = s.find(CLOSE[o], st); e = e if 0 < e - st < 120 else st + 40
            else:
                mm = re.search(r'[。」』\n]', s[st:st + 80]); e = st + (mm.start() if mm else 40)
            q = strip(s[st:e])
            if len(q) < 3: continue
            best = (0, None, '', [])
            for k, fld, t in segs:
                sm = difflib.SequenceMatcher(None, q, t, autojunk=False)
                bl = sm.get_matching_blocks()
                n = sum(x.size for x in bl)
                if n <= best[0] or n < 3: continue
                lo = min(x.b for x in bl if x.size); hi = max(x.b + x.size for x in bl if x.size)
                best = (n, (k, fld), t[lo:hi], bl)
            n, kf, rec, _ = best
            sc = n / len(q)
            if kf and q in rec or (kf and rec in q and sc == 1): kind = 'same'
            elif sc >= .6 and kf: kind = 'var'
            else: kind = 'none'
            diff = ''
            if kind == 'var':
                sm = difflib.SequenceMatcher(None, rec, q, autojunk=False)
                diff = ' '.join(f'{rec[a:b2]}→{q[c:d2]}' for op, a, b2, c, d2 in sm.get_opcodes() if op != 'equal')
            ctx = s[max(0, m.start() - 30):e + 10].replace('\n', ' ')
            key = f'{kf[0]}/{kf[1]}' if kf and kind != 'none' else ''
            print('\t'.join([b, os.path.basename(f)[:-4], kind, f'{sc:.2f}', key, q, rec if kind != 'none' else '', diff, ctx]))

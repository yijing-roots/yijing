"""Align the Xiping stone rows (jicun.txt) with the received text, and print the xp value of every line they touch.
python3 align.py [jicun.txt ...]  -> prints 'FILE<TAB>value' and a report of variants."""
import re, sys, os, yaml
HEX = os.path.join(os.path.dirname(__file__), '../../content/yijing/hex')
PUNCT = re.compile(r'[：，。；、！？「」『』\s　]')
def load(fn):
    t = open(os.path.join(HEX, fn)).read().split('---')[1]
    return yaml.safe_load(t)
stream = []   # (char, file)
for n in range(1, 65):
    h = load('Hex%02d.md' % n)
    stream.append((h['seq']['utf'], 'Hex%02d' % n))
    for f in ['Hex%02d' % n] + ['Hex%02dL%d' % (n, i) for i in range(1, 7)] + (['Hex%02d_ALL' % n] if n <= 2 else []):
        y = load(f + '.md'); s = y['zhouyi']['sources']; re_ = s if isinstance(s, str) else s['re']
        for c in PUNCT.sub('', re_): stream.append((c, f))
S = ''.join(c for c, _ in stream)
def align(row, lo=0, hi=None):
    # semi-global: whole row against a substring of S. □ matches anything.
    T = S[lo:hi]; m, n = len(row), len(T); NEG = -10**9
    MA, MI, GA = 3, -2, -3
    prev = [0] * (n + 1)
    back = [[None] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        cur = [NEG] * (n + 1); cur[0] = prev[0] + GA; back[i][0] = 'u'
        for j in range(1, n + 1):
            a = row[i-1]; b = T[j-1]
            d = prev[j-1] + (0 if a == '□' else MA if a == b else MI)
            u = prev[j] + GA          # row char not in S (insertion on stone)
            l = cur[j-1] + GA         # S char not on stone (stone lacks it)
            best = max(d, u, l); cur[j] = best
            back[i][j] = 'd' if best == d else ('u' if best == u else 'l')
        prev = cur
    j = max(range(n + 1), key=lambda k: prev[k]); score = prev[j]
    ops = []; i = m
    while i > 0:
        b = back[i][j]
        if b == 'd': ops.append(('d', row[i-1], j-1)); i -= 1; j -= 1
        elif b == 'u': ops.append(('u', row[i-1], j)); i -= 1
        else: ops.append(('l', None, j-1)); j -= 1
    ops = [(o, c, k + lo) for o, c, k in ops[::-1]]
    return score, ops
cover = {}     # stream index -> stone char ('' = absent on stone, '□' = lost)
inserts = {}   # stream index -> chars inserted before it
report = []
ROW = 73
GAP1 = []     # [file, 'AB']: exactly one character lost between A and B (from the grid; see jicun.txt)
def frags(fn):
    out = []; frag = None
    for line in open(fn):
        line = line.rstrip('\n')
        if not line or line.startswith('# '): continue
        if line.startswith('%gap1 '): GAP1.append(line.split(' | ')[0].split()[1:]); continue
        if line.startswith('## '): frag = [line[3:].split('|')[0].strip(), []]; out.append(frag); continue
        frag[1].append(line.replace('{', '').replace('}', ''))
    return out
for fn in sys.argv[1:] or ['jicun.txt']:
    for frag, rows in frags(fn):
        hints = []
        for k, r in enumerate(rows):
            h = None
            if ' @' in r: r, h = r.split(' @'); rows[k] = r
            hints.append(h)
        span = lambda f: (min(k for k, (_, ff) in enumerate(stream) if ff == f), max(k for k, (_, ff) in enumerate(stream) if ff == f) + 1)
        res = [None] * len(rows)
        for i, r in enumerate(rows):
            if hints[i]:
                a, b = span(hints[i]); res[i] = align(r, max(0, a - 2), b + 2)
        start = lambda ops: min(j for o, _, j in ops if o == 'd')
        if all(x is None for x in res):
            full = [align(r) for r in rows]
            ia = max(range(len(rows)), key=lambda i: full[i][0] / max(4, len(rows[i])) + len(rows[i]) / 10)
            res[ia] = full[ia]
        # chain outward from fixed rows
        for _ in range(2):
            for i in range(len(rows)):
                if res[i] is None and i > 0 and res[i-1] is not None:
                    e = start(res[i-1][1]) + ROW; res[i] = align(rows[i], max(0, e - 20), min(len(S), e + 20 + len(rows[i]) * 2))
            for i in reversed(range(len(rows))):
                if res[i] is None and i + 1 < len(rows) and res[i+1] is not None:
                    e = start(res[i+1][1]) - ROW; res[i] = align(rows[i], max(0, e - 20), min(len(S), e + 20 + len(rows[i]) * 2))
        for row, (score, ops) in zip(rows, res):
            js = [j for o, _, j in ops if o == 'd']
            a, b = min(js), max(js)
            report.append(f'{frag}\t{row}\t{S[a:b+1]}\t{stream[a][1]}..{stream[b][1]}\tscore={score}\tstart={a}')
            for o, c, j in ops:
                if o == 'd': cover[j] = c
                elif o == 'l': cover[j] = ''
                else: inserts.setdefault(j, []).append(c)
            for o, c, j in ops:
                if o == 'd' and c != '□' and c != S[j]: report.append(f'   variant {stream[j][1]}: {S[j]} -> {c}')
                if o == 'l': report.append(f'   absent {stream[j][1]}: {S[j]}')
                if o == 'u': report.append(f'   extra before {stream[j][1]}: {c}')
for f, ab in GAP1:
    idx = [k for k, (_, ff) in enumerate(stream) if ff == f]
    ks = [k for k in idx[:-2] if S[k] == ab[0] and S[k + 2] == ab[1] and k in cover and k + 2 in cover and k + 1 not in cover]
    if len(ks) != 1: sys.exit(f'%gap1 {f} {ab}: found {len(ks)} places')
    cover[ks[0] + 1] = '□'
vals = {}
for f in dict.fromkeys(f for _, f in stream):
    idx = [k for k, (_, ff) in enumerate(stream) if ff == f]
    if not any(k in cover for k in idx): continue
    out = []
    for k in idx:
        for c in inserts.get(k, []): out.append(c)
        c = cover.get(k)
        if c is None: out.append('…')
        elif c == '□': out.append('□')
        elif c: out.append(c)
    s = ''.join(out)
    s = re.sub('…+', '…', s)
    s = re.sub('^□+', '…', s); s = re.sub('□+$', '…', s)
    s = re.sub('(?<!□)□(?!□)', '�', s); s = re.sub('□+', '…', s); s = re.sub('…+', '…', s)
    vals[f] = s
if '-r' in os.environ.get('XP', ''): pass
print('\n'.join(report), file=sys.stderr)
for f, v in vals.items(): print(f + '\t' + v)

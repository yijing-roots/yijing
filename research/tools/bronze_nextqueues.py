#!/usr/bin/env python3
"""Measure the next bronze queues (2026-12-21):
(a) characters of the manuscript values (content/yijing/hex: every `sources` key but `re`)
    not in research/bronzes/queue.txt; wikilinks X-sh / X-mw count as X, marks dropped, PUA and
    image/IDS-only links counted apart; status: bronze bullet on the page or usage page (or the
    page it redirects to), else searched as a counterpart in a batch line of progress.md
    ("new X", "reused X", "searched as X", "X searched"), else only mentioned there, else left;
(b) components (IDS, research/ids/ids.txt, first decomposition) of the queue characters,
    one level and full breakdown, radical forms mapped to their characters (氵 -> 水), kept only
    when they are characters themselves (found standalone in research/texts), not in queue.txt nor (a).
"Done" = queue.txt + the batch lists of progress.md (batches 1-12 came before the queue).
Writes research/bronzes/queue2-manuscripts.txt and queue3-components.txt; prints the numbers.
Run from the repository root: python3 -I research/tools/bronze_nextqueues.py
"""
import collections, glob, os, re, sys
import yaml

ROOT = os.getcwd()
B = os.path.join(ROOT, 'research/bronzes')
queue = []
for l in open(os.path.join(B, 'queue.txt'), encoding='utf-8'):
    l = l.strip()
    if l and not l.startswith('#'):
        queue.append(l.split()[0])
Q = set(queue)
# characters of the batch lists of progress.md (batches 1-12 came before queue.txt) also count as done
for l in open(os.path.join(B, 'progress.md'), encoding='utf-8'):
    m = re.match(r'\* Batch \d+ \([^)]*\): ([^(]*)', l)
    if m:
        Q |= {c for c in m.group(1) if '\u3400' <= c}

def is_han(c):
    o = ord(c)
    return (0x3400 <= o <= 0x4DBF or 0x4E00 <= o <= 0x9FFF or 0xF900 <= o <= 0xFAFF
            or 0x20000 <= o <= 0x3FFFF or o == 0x3007)
def is_pua(c):
    o = ord(c)
    return 0xE000 <= o <= 0xF8FF or o >= 0xF0000
MARKS = set('乚＝・□…〔〕')
STROKES = set('丨丶丿乀乁乙乚乛亅𠃊𠃋𠃌𠃍𠄌𠄎𠂆')

def big5(c):
    try:
        c.encode('big5'); return True
    except UnicodeEncodeError:
        return False

# pages
pages = {}   # name -> path of .pt-br.md
stubs = {}
for p in glob.glob(os.path.join(ROOT, 'content/chinese/**/*.md'), recursive=True):
    n = os.path.basename(p)
    if n.endswith('.pt-br.md'):
        pages[n[:-9]] = p
    elif not n.endswith('.en.md'):
        stubs[n[:-3]] = p
BULLET = re.compile(r'Bronzes de Zhou do Oeste|\*\*Bronzes\*\* \(via o \[\[Sinica')
def has_bullet(name, seen=None):
    seen = seen or set()
    if name in seen: return False
    seen.add(name)
    p = pages.get(name)
    if p and BULLET.search(open(p, encoding='utf-8').read()): return True
    s = stubs.get(name)
    if s:
        m = re.search(r'^redirect:\s*"?([^"\n]+)', open(s, encoding='utf-8').read(), re.M)
        if m and has_bullet(m.group(1).strip(), seen): return True
    return False
def covered(c):
    if has_bullet(c): return 'bullet'
    for n in pages:
        if n.startswith(c + '-') and has_bullet(n): return 'bullet'
    return None
batch_lines = [l for l in open(os.path.join(B, 'progress.md'), encoding='utf-8') if l.startswith('* Batch')]
prog = ''.join(batch_lines)
SEARCHED = set()
for m in re.finditer(r'(?:new|reused|searched as|searched) (\S)', prog): SEARCHED.add(m.group(1))
for m in re.finditer(r'(\S) searched', prog): SEARCHED.add(m.group(1))

# (a)
WL = re.compile(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]')
cnt = collections.Counter(); per_src = collections.defaultdict(set)
other = collections.Counter()   # PUA / IDS-only / image-only
RE = set()                      # characters of the received text
def scan(s, key):
    def rep(m):
        t = m.group(1).strip()
        base = re.sub(r'-[a-z0-9-]+$', '', t)
        if len(base) == 1 and is_han(base):
            return base
        if t.startswith('sh-') or t.startswith('mw-'):
            return ''
        other['[[' + t + ']]'] += 1
        return ''
    s = WL.sub(rep, s)
    for c in s:
        if c in MARKS: continue
        if is_pua(c): other[c] += 1; continue
        if is_han(c):
            cnt[c] += 1; per_src[c].add(key)
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'sources' and isinstance(v, dict):
                for sk, sv in v.items():
                    if sk not in ('re',) and isinstance(sv, str):
                        scan(sv, sk)
                    elif sk == 're' and isinstance(sv, str):
                        RE.update(c for c in WL.sub(lambda m: m.group(1), sv) if is_han(c))
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
def fm(p):
    t = open(p, encoding='utf-8').read()
    if not t.startswith('---'): return {}
    return yaml.safe_load(t.split('---', 2)[1]) or {}
for p in sorted(glob.glob(os.path.join(ROOT, 'content/yijing/hex/*.md'))):
    if p.endswith('.pt-br.md') or p.endswith('.en.md'): continue
    walk(fm(p))

A = [c for c, _ in cnt.most_common() if c not in Q]
Aset = set(A)
a_cov = {c: covered(c) for c in A}
a_prog = {c: ('searched' if c in SEARCHED else ('mentioned' if c in prog else None)) for c in A}

# (b)
ids = {}
for l in open(os.path.join(ROOT, 'research/ids/ids.txt'), encoding='utf-8'):
    f = l.rstrip('\n').split('\t')
    if len(f) >= 3 and not l.startswith('#'):
        ids[f[1]] = re.sub(r'\[[^\]]*\]', '', f[2])
def direct(c):
    d = ids.get(c, c)
    return [x for x in d if x != c and is_han(x)] if d != c else []
def full(c, seen=None):
    seen = seen if seen is not None else set()
    out = set()
    for x in direct(c):
        if x in seen: continue
        seen.add(x); out.add(x); out |= full(x, seen)
    return out
VARIANT = dict(zip('氵扌艹艸辶阝糹纟攵忄礻刂罒亻灬犭衤⺮𥫗訁钅飠饣耂⺶⺷', '水手艸艸辵阜糸糸攴心示刀网人火犬衣竹竹言金食食老羊羊'))
TEXTCH = set()
for p in glob.glob(os.path.join(ROOT, 'research/texts/**/*.txt'), recursive=True):
    try:
        TEXTCH |= set(open(p, encoding='utf-8').read())
    except OSError:
        pass
one = collections.Counter(); allc = collections.Counter()
for c in Q:
    for x in {VARIANT.get(y, y) for y in direct(c)}: one[x] += 1
    for x in {VARIANT.get(y, y) for y in full(c)}: allc[x] += 1
def keep(x): return x not in Q and x not in Aset and x not in STROKES and x in TEXTCH
shapes = [x for x, _ in allc.most_common() if x not in Q and x not in Aset and (x in STROKES or x not in TEXTCH)]
C1 = [x for x, _ in one.most_common() if keep(x)]
CF = [x for x, _ in allc.most_common() if keep(x)]

def report():
    nA = len(A)
    bul = [c for c in A if a_cov[c]]
    prg = [c for c in A if not a_cov[c] and a_prog[c] == 'searched']
    men = [c for c in A if not a_cov[c] and a_prog[c] == 'mentioned']
    left = [c for c in A if not a_cov[c] and not a_prog[c]]
    print('(a) manuscript chars (all):', len(cnt), ' not in queue:', nA)
    print('    with bullet:', len(bul), ' searched as counterpart:', len(prg), ' only mentioned in batch lines:', len(men), ' left:', len(left),
          ' left outside Big5:', sum(1 for c in left if not big5(c)),
          ' left with a page:', sum(1 for c in left if c in pages or c in stubs))
    print('    of them in the received text too (not in the queue, e.g. grammar words):', sum(1 for c in A if c in RE),
          ''.join(c for c in A if c in RE))
    print('    manuscript-only (not in re): total', sum(1 for c in A if c not in RE),
          ' covered (bullet or searched):', sum(1 for c in A if c not in RE and (a_cov[c] or a_prog[c] == 'searched')),
          ' only mentioned:', sum(1 for c in men if c not in RE),
          ' left:', sum(1 for c in left if c not in RE), ' left outside Big5:', sum(1 for c in left if c not in RE and not big5(c)))
    print('    other (PUA / IDS / image links):', sum(other.values()), 'occurrences,', len(other), 'distinct')
    print('    left, top 40:', ''.join(left[:40]))
    print('    mentioned only:', ''.join(men))
    print('    left with a page:', ''.join(c for c in left if c in pages or c in stubs))
    print('    other sample:', list(other.items())[:15])
    srcs = collections.Counter(k for c in left for k in per_src[c])
    print('    left by source:', srcs.most_common())
    for name, L, ctr in (('one level', C1, one), ('full', CF, allc)):
        print('(b)', name, ':', len(L), ' with page:', sum(1 for x in L if x in pages or x in stubs),
              ' with bullet:', sum(1 for x in L if covered(x)),
              ' outside Big5:', sum(1 for x in L if not big5(x)))
        print('    top 20:', ' '.join(f'{x}({ctr[x]})' for x in L[:20]))
    print('    shape-only parts left out (not standalone in research/texts):', len(shapes), ''.join(shapes[:40]))
    return left
left = report()

with open(os.path.join(B, 'queue2-manuscripts.txt'), 'w', encoding='utf-8') as f:
    f.write('# Queue 2 (measured 2026-12-21, research/tools/bronze_nextqueues.py): characters of the manuscript values\n'
            '# (content/yijing/hex, every source but re) not in queue.txt, most frequent first.\n'
            f'# {len(A)} characters; {sum(1 for c in A if a_cov[c])} already have a bronze bullet, '
            f'{sum(1 for c in A if not a_cov[c] and a_prog[c] == "searched")} were searched as a counterpart (progress.md batch lines), '
            f'{sum(1 for c in A if not a_cov[c] and a_prog[c] == "mentioned")} only mentioned there,\n'
            f'# {len(left)} left ({sum(1 for c in left if not big5(c))} outside Big5); PUA / image-only: {len(other)} distinct, {sum(other.values())} occurrences.\n'
            '# Columns: char, count, status (bullet / searched / mentioned / left), big5 (no = not searchable), page,\n'
            '# re (also in the received text, left out of queue.txt) or ms (manuscript-only).\n')
    for c in A:
        st = 'bullet' if a_cov[c] else (a_prog[c] or 'left')
        f.write(f"{c}\t{cnt[c]}\t{st}\t{'yes' if big5(c) else 'no'}\t{'page' if (c in pages or c in stubs) else '-'}\t{'re' if c in RE else 'ms'}\n")
with open(os.path.join(B, 'queue3-components.txt'), 'w', encoding='utf-8') as f:
    f.write('# Queue 3 (measured 2026-12-21, research/tools/bronze_nextqueues.py): components (IDS, research/ids/ids.txt,\n'
            '# first decomposition, full breakdown; radical forms mapped, 氵 -> 水) of the queue.txt characters, characters themselves\n'
            '# (found standalone in research/texts), not done (queue.txt, progress.md batches) nor in queue2, most frequent first.\n'
            f'# {len(CF)} components ({len(C1)} of them direct, one level). Columns: char, how many queue characters contain it\n'
            '# (full breakdown), direct (one level) count, big5, page.\n')
    for x in CF:
        f.write(f"{x}\t{allc[x]}\t{one[x]}\t{'yes' if big5(x) else 'no'}\t{'page' if (x in pages or x in stubs) else '-'}\n")

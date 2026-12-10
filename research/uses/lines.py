#!/usr/bin/env python3
"""Candidate uses of the words of each Zhouyi line in the early texts (research/texts), for the
context pages (content/yijing/contexto/HexNNLk - contexto.pt-br.md).

usage: lines.py HexNN [HexNN...]      candidates for the judgement and every line of these hexagrams
       lines.py Hex01L2 Hex03         single lines (or judgements) work too; Hex01_ALL is 用九
       lines.py --max 6 ...           examples shown per phrase (default 4)

For each line, the `re` text (without the line label 初九…) is cut into clauses, and every piece
of 1-4 characters is searched in the texts of research/texts/periods.yaml. Pieces made only of the
oracle formulas (吉 凶 无咎 利貞 亨…) or of grammar words are skipped; single characters are kept only
when they are rare in the early texts. A piece whose hits are all inside a longer piece that is
also listed is dropped. Each piece is printed with its counts per period (a b c d x) and the first
examples, oldest first; `易` near the hit marks a probable explicit quotation of the Yi (shown with
"YI"). Only proposals: read each passage in context (ancientuses.py --ctx / --grep) before using it.
"""
import os, re, sys, glob, yaml, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import ancientuses as u

R = u.R
HEX = os.path.join(R, 'content/yijing/hex')
FORMULA = set('吉凶无無咎利貞亨元悔亡吝厲有攸往不之其于於以而也矣乎者曰如若可用')
LABEL = re.compile(r'^(初[六九]|[六九][二三四五]|上[六九]|用[六九])[，：、 ]*')
CUT = '，。；：、！？ \n'
ORDER = u.ORDER

def re_text(name):
    t = open(os.path.join(HEX, name + '.md')).read()
    fm = yaml.safe_load(t.split('---')[1])
    return ((fm.get('zhouyi') or {}).get('sources') or {}).get('re', '') or ''

_corpus = None
def corpus():
    """per unit: (period, unc, book, chapter, text) with the text kept as is (for context)."""
    global _corpus
    if _corpus is None:
        _corpus = [x for x in u.load() if x[0] in ORDER]
    return _corpus

_allcount = {}
def total(piece):
    if piece not in _allcount:
        _allcount[piece] = sum(t.count(piece) for *_, t in corpus())
    return _allcount[piece]

def pieces(text):
    text = LABEL.sub('', text.strip())
    out = []
    for cl in re.split('[' + CUT + ']+', text):
        cl = cl.strip()
        for n in (4, 3, 2, 1):
            for i in range(len(cl) - n + 1):
                p = cl[i:i + n]
                if all(c in FORMULA for c in p): continue
                if n == 1 and total(p) > 400: continue          # common character: the phrase matters, not the word
                if p not in out: out.append(p)
    return out

def hits(p):
    res = []
    for per, unc, b, lab, t in corpus():
        for m in re.finditer(re.escape(p), t):
            a, e = u.clause(t, m.start(), m.end())
            near = t[max(0, m.start() - 12):m.start()]
            res.append(dict(per=per, unc=unc, book=b, ch=lab, clause=t[a:e],
                            yi=('易' in near), ctx=t[max(0, m.start() - 25):m.end() + 25].replace('\n', ' ')))
    res.sort(key=lambda o: (ORDER.index(o['per']), u.BOOKORDER.index(o['book'])))
    return res

def line_report(name, nmax=4):
    txt = re_text(name)
    if not txt: return f'== {name}: no re text\n'
    out = [f'== {name}  {txt.strip()}']
    found = collections.OrderedDict()
    for p in pieces(txt):
        hs = hits(p)
        if hs: found[p] = hs
    # drop a piece whose every hit lies inside a longer listed piece
    keep = []
    for p, hs in found.items():
        longer = [q for q in found if q != p and p in q]
        if longer and sum(len(found[q]) * q.count(p) for q in longer) >= len(hs): continue
        keep.append(p)
    def key(p):
        hs = found[p]
        return (ORDER.index(hs[0]['per']), -len(p), len(hs))
    for p in sorted(keep, key=key):
        hs = found[p]
        c = collections.Counter(h['per'] for h in hs)
        out.append(f'  [{p}] ' + ' '.join(f'{k}:{c[k]}' for k in ORDER))
        for h in hs[:nmax]:
            q = '?' if h['unc'] else ''
            out.append(f"     {h['per']} {h['book']}{q} {h['ch']}{' YI' if h['yi'] else ''}: {h['ctx']}")
    return '\n'.join(out) + '\n'

def names(arg):
    if re.fullmatch(r'Hex\d\d', arg):
        fs = [arg] + [f'{arg}L{k}' for k in range(1, 7)]
        if os.path.exists(os.path.join(HEX, arg + '_ALL.md')): fs.append(arg + '_ALL')
        return fs
    return [arg]

if __name__ == '__main__':
    a = sys.argv[1:]
    nmax = 4
    if a and a[0] == '--max': nmax = int(a[1]); a = a[2:]
    for arg in a:
        for n in names(arg):
            print(line_report(n, nmax))

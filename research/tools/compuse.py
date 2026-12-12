#!/usr/bin/env python3
"""compuse.py: in which of our characters a component appears, for the lines of the component pages.
(2026-12-11: one tool; it replaces components.py (ws/comp1, now in research/tools/old/) and the
CHISE-based one-off of ws/comp2.)

  compuse.py X...            print, for each X, the pages that contain it (ours | today's shape only)
  compuse.py --md X...       print the lines as they go on X's page
  compuse.py --write X...    rewrite those lines in research/charmanual/X.md (when it exists) and
                             content/chinese/X.pt-br.md (they are outside the @…@ blocks, so the page
                             stays in sync with its template)
  compuse.py --write --all   the same for every component page (a page that has the line)
  compuse.py --missing       the characters used in the IDS strings of our pages that have no page

Method. 1) "Nos nossos caracteres, X aparece em: …" = what our pages say: a page counts when X is in
its **Composição** bullet (with the sub-bullets, prose included: "um escorpião… e depois 艹 em cima"),
or in an IDS in the title or the name of a usage page (⿱艹貨-sh). IDS elsewhere on a page are not
counted: they are other characters (variants quoted in the Zhouyi block, the characters that contain
a component on its page); only when a component is in no Composição, its line names the IDS
quoted on other pages ("aparece só em formas citadas: ⿱仕肉 (em 胏)"). 2) "Pela forma de hoje …"
= the other pages of ours whose character contains X in today's shape, by the CJKVI/CHISE IDS
(srcmat/ids.txt, all its variants, decomposed recursively), which our pages do not describe so:
these follow the modern glyph, so a part may come from another drawing (艹 in 萬 is the scorpion's
pincers); the pages say so where we know. Single-character pages are written bare (the generator
links them), usage pages as [[links]]. Long lists are cut (… N ao todo).
Both lists are only as good as their data: read them."""
import os, re, sys, glob
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CH = os.path.join(R, 'content/chinese'); MAN = os.path.join(R, 'research/charmanual')
IDSF = os.path.join(R, 'srcmat', 'ids.txt')
IDC = re.compile('[⿰-⿻]')
HAN = re.compile('[⺀-⿟㐀-鿿豈-﫿\U00020000-\U0003ffff]')
MAXC, MAXU, MAXT = 60, 12, 40      # cuts: our characters, usage pages, today's shape
# the line(s) of a component page (any of the wordings used before 2026-12-11, and ours)
LINE = re.compile(r'^\* (Nos nossos caracteres, |\*\*Nos nossos caracteres|Nas nossas páginas, está|'
                  r'Está em muitíssimos caracteres|Está em quase todos os caracteres|Pela forma de hoje|\*\*Nos manuscritos:\*\*)')
LINE2 = re.compile(r'^\* (\*\*Nos manuscritos:\*\*|Pela forma de hoje)')

def ids_at(t, i):
    """the IDS that starts at t[i] (an IDC and exactly its operands), or '' when it is not complete"""
    def walk(j):
        if j >= len(t): return -1
        c = t[j]
        if '⿰' <= c <= '⿻':
            k = j + 1
            for _ in range(3 if c in '⿲⿳' else 2):
                k = walk(k)
                if k < 0: return -1
            return k
        return j + 1 if HAN.match(c) else -1
    e = walk(i)
    return t[i:e] if e > 0 else ''

def ids_in(t):
    """IDS strings in a text (an IDC with exactly its operands, so a following character is not taken in)"""
    out, i = [], 0
    for m in IDC.finditer(t):
        if m.start() < i: continue
        s = ids_at(t, m.start())
        if s: out.append(s); i = m.start() + len(s)
    return out

def is_comp_page(t):
    return any(LINE.match(l) for l in t.split('\n'))

def comp_text(path, name):
    """the text of a page that names its parts"""
    t = open(path, encoding='utf-8').read()
    out, ls = [], t.split('\n')
    for k, l in enumerate(ls):
        if '**Composição' in l:
            ind = len(l) - len(l.lstrip())
            out.append(l)
            for l2 in ls[k + 1:]:
                if l2.strip() and len(l2) - len(l2.lstrip()) > ind: out.append(l2)
                else: break
    m = re.search(r'^title:\s*(.*)$', t, re.M)   # an IDS in the title (a usage page: "⿱艹采 por 菜")
    if m and not is_comp_page(t): out += ids_in(m.group(1))
    base = name.split('-')[0]
    if len(base) > 1: out.append(base)   # a usage page named by its IDS (⿱艹貨-sh)
    return '\n'.join(out)

_pages = None
def pages():
    """[(name, is_usage, text)] of every content/chinese page with a pt-br text"""
    global _pages
    if _pages is None:
        _pages = []
        for p in sorted(glob.glob(os.path.join(CH, '*.pt-br.md')) + glob.glob(os.path.join(CH, 'usage', '*.pt-br.md'))):
            name = os.path.basename(p)[:-len('.pt-br.md')]
            _pages.append((name, '/usage/' in p, comp_text(p, name)))
    return _pages

_ids = None
def chise():
    """a function: char -> the set of every part in its CJKVI IDS (all variants, recursively)"""
    global _ids
    if _ids is None:
        raw = {}
        if os.path.exists(IDSF):
            for l in open(IDSF, encoding='utf-8'):
                if l.startswith('#'): continue
                f = l.rstrip('\n').split('\t')
                if len(f) > 2: raw[f[1]] = set(HAN.findall(''.join(re.sub(r'\[[^\]]*\]', '', x) for x in f[2:]))) - {f[1]}
        memo = {}
        def parts(c, seen=()):
            if c in memo: return memo[c]
            s = set()
            for p in raw.get(c, ()):
                if p in seen: continue
                s.add(p); s |= parts(p, seen + (c,))
            memo[c] = s
            return s
        _ids = parts
    return _ids

def users(x):
    """(our characters, our usage pages, other characters with x in today's shape only)"""
    top, use = [], []
    for name, isuse, t in pages():
        if name == x or x not in t: continue
        if isuse and name.split('-')[0] == x: continue   # x's own usage pages
        (use if isuse else top).append(name)
    parts = chise()
    today = [n for n, isuse, _ in pages() if not isuse and len(n) == 1 and n != x and n not in top and x in parts(n)]
    return top, use, today

def quoted(x):
    """[(IDS, page)]: the IDS with x written on a page outside its Composição and outside [[links]]
    (variants in the Zhouyi block, old forms), on pages other than the component pages"""
    out = []
    for p in sorted(glob.glob(os.path.join(CH, '*.pt-br.md')) + glob.glob(os.path.join(CH, 'usage', '*.pt-br.md'))):
        name = os.path.basename(p)[:-len('.pt-br.md')]
        t = open(p, encoding='utf-8').read()
        if name == x or is_comp_page(t): continue
        for s in dict.fromkeys(ids_in(re.sub(r'\[\[[^\]]*\]\]', '', t))):
            if x in s: out.append((s, name))
    return out

def cut(items, n, sep):
    if len(items) <= n: return sep.join(items)
    return sep.join(items[:n]) + f' … ({len(items)} ao todo)'

def lines(x):
    top, use, today = users(x)
    out = []
    if top or use:
        s = f'* Nos nossos caracteres, {x} aparece em: ' if top else f'* Nos nossos caracteres, {x} aparece '
        if top: s += cut(top, MAXC, ' ')
        if use: s += ('; ' if top else '') + 'nos manuscritos: ' + cut([f'[[{u}]]' for u in use], MAXU, ', ')
        out.append(s + '.')
    if today:
        out.append(f'* Pela forma de hoje (sem olhar as formas antigas), {x} está também em: ' + cut(today, MAXT, ' ') + '.')
    if not out:   # only in an IDS quoted on a page (a variant, an old form): name it
        q = quoted(x)
        if q: out.append(f'* Nos nossos caracteres, {x} aparece só em formas citadas: '
                         + ', '.join(f'{s} (em {n})' if len(n) == 1 else f'{s} (em [[{n}]])' for s, n in q[:MAXU]) + '.')
        else: out.append(f'* Nos nossos caracteres, {x} ainda não aparece fora das páginas de outras partes.')
    return out

def write(x):
    new, done = lines(x), False
    for p in (os.path.join(MAN, x + '.md'), os.path.join(CH, x + '.pt-br.md')):
        if not os.path.exists(p): continue
        t = open(p, encoding='utf-8').read().split('\n')
        at = [k for k, l in enumerate(t) if LINE.match(l)]
        if not at: print(x, ': no component line in', os.path.relpath(p, R)); continue
        a = b = at[0]
        while b + 1 < len(t) and LINE2.match(t[b + 1]): b += 1
        if t[a:b + 1] != new:
            t[a:b + 1] = new
            open(p, 'w', encoding='utf-8').write('\n'.join(t)); done = True
    return done

def comp_pages():
    return [os.path.basename(p)[:-len('.pt-br.md')] for p in sorted(glob.glob(os.path.join(CH, '*.pt-br.md')))
            if is_comp_page(open(p, encoding='utf-8').read())]

def missing():
    """characters in the IDS strings of our pages without a page of their own"""
    used = {}
    for p in glob.glob(os.path.join(CH, '*.pt-br.md')) + glob.glob(os.path.join(CH, 'usage', '*.pt-br.md')) \
            + glob.glob(os.path.join(CH, 'usage', '*.md')):
        name = os.path.basename(p).split('.')[0]
        t = re.sub(r'\[\[[^\]]*\]\]', '', open(p, encoding='utf-8').read()) + '\n' + name.split('-')[0]
        for s in ids_in(t):
            for c in HAN.findall(s): used.setdefault(c, set()).add(name)
    return {c: n for c, n in used.items() if not os.path.exists(os.path.join(CH, c + '.pt-br.md'))}

if __name__ == '__main__':
    a = sys.argv[1:]; flags = {x for x in a if x.startswith('--')}; a = ''.join(x for x in a if not x.startswith('--'))
    if '--missing' in flags:
        m = missing(); cp = set(comp_pages())
        for c in sorted(m): print(c, f'U+{ord(c):X}', len(m[c]), ' '.join(sorted(m[c])[:8]), '' if m[c] - cp else '(only on component pages)')
        print(len(m), 'without a page;', sum(1 for c in m if not m[c] - cp), 'of them only in the IDS of component pages'); sys.exit()
    xs = comp_pages() if '--all' in flags else list(a)
    n = 0
    for x in xs:
        if '--write' in flags: n += write(x)
        elif '--md' in flags: print('\n'.join(lines(x)))
        else:
            top, use, today = users(x)
            print(x, len(top), len(use), len(today), ' '.join(top), '|', ' '.join(use), '|', ' '.join(today))
    if '--write' in flags: print(n, 'of', len(xs), 'pages changed')

#!/usr/bin/env python3
"""compuse.py X [X...] : the characters of our site that contain the component X, read from their pages
(the **Composição:** bullet with its sub-bullets, the IDS strings ⿰..⿻ outside [[links]] (not on the component pages,
which name the IDS of the characters that contain them), the page name and the title of every
content/chinese page, usage pages included). Prints, for each X, the top-level character pages
(bare characters, linked automatically on the site) and the usage pages (X-sh / X-mw ...).
  --md   print the result as the bullet used on the component pages."""
import os, re, sys, glob
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CH = os.path.join(R, 'content/chinese')
IDC = re.compile('[\u2ff0-\u2ffb]')

def ids_at(t, i):
    """the IDS that starts at t[i] (an IDC and exactly its operands), or '' when it is not complete"""
    def walk(j):
        if j >= len(t): return -1
        c = t[j]
        if '\u2ff0' <= c <= '\u2ffb':
            k = j + 1
            for _ in range(3 if c in '\u2ff2\u2ff3' else 2):
                k = walk(k)
                if k < 0: return -1
            return k
        return j + 1 if re.match('[\u2e80-\u2fdf\u3400-\u9fff\uf900-\ufaff\U00020000-\U0003ffff]', c) else -1
    e = walk(i)
    return t[i:e] if e > 0 else ''

class _Ids:
    """IDS strings in a text: an IDC with exactly its operands (so a following character is not taken in)"""
    def findall(self, t):
        out, i = [], 0
        for m in IDC.finditer(t):
            if m.start() < i: continue
            s = ids_at(t, m.start())
            if s: out.append(s); i = m.start() + len(s)
        return out
IDS = _Ids()

def comp_text(path):
    t = open(path, encoding='utf-8').read()
    m = re.search(r'^title:\s*"?(.*?)"?\s*$', t, re.M)
    out = [m.group(1) if m else '']
    ls = t.split('\n')
    for k, l in enumerate(ls):
        if '**Composição' in l:
            ind = len(l) - len(l.lstrip())
            out.append(l)
            for l2 in ls[k + 1:]:
                if l2.strip() and len(l2) - len(l2.lstrip()) > ind: out.append(l2)
                else: break
    if 'Nos nossos caracteres, ' not in t:   # component pages name the IDS of the characters that contain them
        out += IDS.findall(re.sub(r'\[\[[^\]]*\]\]', '', t))   # IDS written on the page, not those of links to other pages
    out.append(os.path.basename(path).split('.')[0])
    return '\n'.join(out)

_pages = None
def pages():
    global _pages
    if _pages is None:
        _pages = []
        for p in sorted(glob.glob(os.path.join(CH, '*.pt-br.md')) + glob.glob(os.path.join(CH, 'usage', '*.pt-br.md'))):
            name = os.path.basename(p)[:-len('.pt-br.md')]
            _pages.append((name, 'usage' in p, comp_text(p)))
    return _pages

def users(x):
    top, use = [], []
    for name, isuse, t in pages():
        if name == x or x not in t: continue
        (use if isuse else top).append(name)
    return top, use

if __name__ == '__main__':
    a = sys.argv[1:]; md = '--md' in a; a = [x for x in a if x != '--md']
    for x in a:
        top, use = users(x)
        if md:
            print(f'* Nos nossos caracteres, {x} aparece em: ' + ' '.join(top) + ('' if not use else '; nos manuscritos: ' + ', '.join(f'[[{u}]]' for u in use)) + '.')
        else:
            print(x, len(top), len(use), ' '.join(top), '|', ' '.join(use))

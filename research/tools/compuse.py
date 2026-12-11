#!/usr/bin/env python3
"""compuse.py X [X...] : the characters of our site that contain the component X, read from their pages
(the **Composição:** bullet with its sub-bullets, the IDS strings ⿰..⿻ outside [[links]], the page name and the title of every
content/chinese page, usage pages included). Prints, for each X, the top-level character pages
(bare characters, linked automatically on the site) and the usage pages (X-sh / X-mw ...).
  --md   print the result as the bullet used on the component pages."""
import os, re, sys, glob
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CH = os.path.join(R, 'content/chinese')
IDS = re.compile(r'[⿰-⿻][^\s,.;:()（）、，。"“”\[\]]*')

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

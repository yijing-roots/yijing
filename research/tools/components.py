#!/usr/bin/env python3
"""components.py: in which of our characters a component appears, from the "Composição" blocks of the pages.

  components.py X...           print, for each component X, the pages whose Composição block (the bullet and its
                               sub-bullets) has X in an IDS string (⿰…) or as the head of a sub-bullet ("* X:")
  components.py --line X...    print the two lines used on the component pages ("Nos nossos caracteres" and,
                               for the usage pages, "Nos manuscritos")
  components.py --write X...   rewrite those lines in research/charmanual/X.md (if it exists) and content/chinese/X.pt-br.md
                               (the lines are outside the @…@ blocks, so the page stays in sync with its template)
Single-character pages are written bare (the generator links them); usage pages (X-sh, ⿰…-mw) as [[wikilinks]].
The list is only as good as the Composição lines: read it before trusting it."""
import os, re, sys, collections
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CH = os.path.join(R, 'content/chinese'); MAN = os.path.join(R, 'research/charmanual')
IDC = '⿰⿱⿲⿳⿴⿵⿶⿷⿸⿹⿺⿻'
TOK = re.compile(r'[⿰-⿻][^\s,.;:()（）、，。*/\]\[]*')
HEAD = re.compile(r'^\s+\*\s+([^\s:：*]{1,8}(?:\s*/\s*[^\s:：*]{1,8})*)\s*[:：]')

def cjk(ch): return ord(ch) > 0x2e7f and ch not in IDC and not re.match(r'[　-〿＀-￯]', ch)

def index():
    m = collections.defaultdict(set)
    for root, ds, fs in os.walk(CH):
        for f in fs:
            if not f.endswith('.pt-br.md'): continue
            stem = f[:-9]; t = open(os.path.join(root, f)).read().split('\n')
            for i, l in enumerate(t):
                if '**Composição' not in l: continue
                ind = len(l) - len(l.lstrip()); blk = [l]
                for l2 in t[i + 1:]:
                    if l2.strip() and len(l2) - len(l2.lstrip()) > ind: blk.append(l2)
                    else: break
                for j, b in enumerate(blk):
                    for tok in TOK.findall(b):
                        for ch in tok:
                            if cjk(ch): m[ch].add(stem)
                    h = HEAD.match(b) if j else None
                    if h:
                        for ch in h.group(1):
                            if cjk(ch): m[ch].add(stem)
    return m

def lines(x, m):
    s = sorted(p for p in m.get(x, ()) if p != x)
    chars = [p for p in s if len(p) == 1]; other = [p for p in s if len(p) > 1]
    out = []
    if chars: out.append('* **Nos nossos caracteres:** ' + ' '.join(chars) + '.')
    if other: out.append('* **Nos manuscritos:** ' + ', '.join(f'[[{p}]]' for p in other) + '.')
    return out

def write(x, m):
    new = lines(x, m)
    for p in (os.path.join(MAN, x + '.md'), os.path.join(CH, x + '.pt-br.md')):
        if not os.path.exists(p): continue
        t = open(p).read().split('\n')
        at = [k for k, l in enumerate(t) if l.startswith(('* **Nos nossos caracteres:**', '* **Nos manuscritos:**'))]
        if not at: print(x, ': no "Nos nossos caracteres" line in', os.path.relpath(p, R)); continue
        t[at[0]:at[-1] + 1] = new
        open(p, 'w').write('\n'.join(t))

if __name__ == '__main__':
    a = sys.argv[1:]; mode = a.pop(0) if a and a[0].startswith('--') else ''
    m = index()
    for x in ''.join(a):
        if mode == '--line': print('\n'.join(lines(x, m)))
        elif mode == '--write': write(x, m)
        else: print(x, len(m.get(x, ())), ' '.join(sorted(m.get(x, ()))))

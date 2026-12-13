#!/usr/bin/env python3
"""pagesync.py: find character pages that a rerun of charpage.py would change (page vs template drift).

usage: pagesync.py [--diff] [--adopt] [--out DIR] [C...]

For every template research/charmanual/C.md (or the ones named), builds the page with charpage.render
(no downloads) into DIR (default: a new temporary dir) and compares it with content/chinese/C.pt-br.md;
the same for the English template C.en.md, when there is one, and content/chinese/C.en.md.
Lists the pages that differ, with the number of changed lines; --diff prints the differences
(- the page, + what charpage.py would write). It also lists the characters whose curated.md section
no longer matches the template (see research/uses/apply.py --drift). Exit code 1 when there is
hand-written drift (a page or curated.md ahead of its template).

A drift means work that the next `charpage.py C` would lose (a hand edit made on the page, forms
added to the page only) or a page that is out of date (the template, forms.yaml, curated.md or the
hexagram files changed after the page was built). The page is the reviewed text: bring the template
(or forms.yaml) in line with it, then rerun this check.

--adopt does that for the text written by hand: every difference that lies outside the filled-in blocks
(@FORMS@, @FORMS:X@, @ZHOUYI@, @TEXTS@) is copied from the page into the template. Differences inside a
block, and lines found only on the page right before or after a block, are only counted ("in a block"):
check them with --diff (a hand-written line after a block goes into the template by hand). Block
differences come from the data (forms.yaml, the zi.tools / CUHK caches, the
hexagram files, the texts), and a rebuild of the page would bring them up to date.
"""
import sys, os, glob, difflib, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import charpage as cp

def hunks(c, page, lang='pt-br'):
    """the differences page -> template: ([(lo, hi, page lines)] to copy into the template, number of block hunks)"""
    gen = cp.render_lines(c, save=False, lang=lang)
    ntpl = len(open(cp.template(c, lang)).read().split('\n'))
    pl = page.split('\n'); gl = [l for l, n in gen]
    edits, left = [], 0
    for op, a, b, i, j in difflib.SequenceMatcher(None, pl, gl, autojunk=False).get_opcodes():
        if op == 'equal': continue
        src = [n for l, n in gen[i:j]]
        if None in src: left += 1; continue
        if src: lo, hi = src[0], src[-1] + 1
        else:   # lines only on the page: before the next template line; next to a block they may belong to it
            nxt = gen[j][1] if j < len(gen) else ntpl
            prv = gen[i - 1][1] if i > 0 else -1
            if nxt is None or prv is None: left += 1; continue
            lo = hi = nxt
        edits.append((lo, hi, pl[a:b]))
    return edits, left

def adopt(c, edits, lang='pt-br'):
    path = cp.template(c, lang); tpl = open(path).read().split('\n')
    for lo, hi, new in sorted(edits, reverse=True): tpl[lo:hi] = new
    open(path, 'w').write('\n'.join(tpl))

def main(a):
    show = '--diff' in a; a = [x for x in a if x != '--diff']
    adopt_ = '--adopt' in a; a = [x for x in a if x != '--adopt']
    out = None
    if '--out' in a: k = a.index('--out'); out = a[k + 1]; del a[k:k + 2]
    out = out or tempfile.mkdtemp(prefix='pagesync-')
    os.makedirs(out, exist_ok=True)
    cs = a or sorted(os.path.basename(f)[:-3] for f in glob.glob(os.path.join(cp.MAN, '*.md')) if '.' not in os.path.basename(f)[:-3])  # C.en.md is C's English template
    hand, data = [], []
    for c, lang in [(c, l) for c in cs for l in cp.langs(c)]:
        name = c if lang == 'pt-br' else f'{c}.{lang}'
        pg = os.path.join(cp.R, 'content/chinese', f'{c}.{lang}.md')
        gen = cp.render(c, save=False, lang=lang)
        open(os.path.join(out, f'{c}.{lang}.md'), 'w').write(gen)
        old = open(pg).read() if os.path.exists(pg) else ''
        if gen == old: continue
        d = list(difflib.unified_diff(old.splitlines(), gen.splitlines(), f'content/chinese/{c}.{lang}.md', f'charpage {name}', n=0, lineterm=''))
        n = sum(1 for l in d if l[:1] in '+-' and not l.startswith(('+++', '---')))
        if not old: print(name, 'no page'); hand.append(name); continue
        edits, left = hunks(c, old, lang)
        (hand if edits else data).append(name)
        print(name, f'{n} line(s):', f'{len(edits)} hand-written hunk(s)' + (' (copied into the template)' if adopt_ and edits else ''), f'{left} in a block' if left else '')
        if adopt_ and edits: adopt(c, edits, lang)
        if show: print('\n'.join(d))
    sys.path.insert(0, os.path.join(cp.R, 'research/uses')); import apply
    cur = apply.drift([c for c in cs if c in apply.sections()] if a else None)
    print(f'{len(hand) + len(data)} of {len(cs)} page(s) differ from their template: {len(hand)} with hand-written text '
          f'(template behind the page), {len(data)} only in the filled-in blocks (data newer or older than the page); '
          f'generated pages in {out}')
    for l in open(os.path.join(cp.MAN, 'titles.tsv')):   # titles.tsv is the record of the page titles
        c, title = (l.rstrip('\n').split('\t') + [''])[:2]
        pg = os.path.join(cp.R, 'content/chinese', c + '.pt-br.md')
        if c in cs and os.path.exists(pg) and f'title: "{title} ' not in open(pg).read(): print('titles.tsv differs from the page title:', c, title)
    if cur: print('curated.md differs from the template block of:', ' '.join(cur), '(research/uses/apply.py --adopt copies the template into curated.md)')
    return 1 if hand or cur else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""check.py: verify the quotations of the "Usos antigos" sections of the character pages.

usage: check.py [C...]     (default: every content/chinese/C.pt-br.md)

A quotation on a page is written "PHRASE ([[Page]], CHAPTER)": Page is the source page of a book of
research/texts/periods.yaml, CHAPTER must start the chapter label that ancientuses.py gives (周頌 執競,
昭公 7, 梁惠王上, 卷79). For each one: the phrase must be in that book and chapter (Chinese characters only
are compared), must contain C (or a character of WRITTEN_AS, or the section has a note line saying how the
text writes it), and, in a bullet of a period (**Zhou do Oeste (…):**), the chapter must be of that period.
Until 2026-12-12 these sections were written from research/uses/curated.md by apply.py (both now in
research/tools/old); the pages are the source now, and this is apply.py's --check on them.
"""
import os, re, sys, glob
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import ancientuses as u
R = u.R
# Quotations that write the character another way, on purpose (the page says how the text writes it)
WRITTEN_AS = {'妄': '望', '巳': '已', '床': '牀', '常': '裳', '木': '株', '係': '繫', '獲': '田', '顛': '顚'}
BOOK = {cfg['page']: b for b, cfg in u.CFG['books'].items()}
PERIOD = {f"{p['name']} ({p['dates']})": k for k, p in u.PER.items()}
Q = re.compile(r'(?:^|\*\* |: |; |, |\* |— )([㐀-鿿\U00020000-\U0003ffff][^(;\[:,"]*?) \(\[\[([^\]]+)\]\], ([^):;]+)[):;]')

def strip(s): s = re.sub(r'〈[^〉]*〉', '', s); return re.sub(r'[^㐀-鿿\U00020000-\U0003ffff]', '', s)

_idx = None
def find(phrase, book, chap):
    global _idx
    if _idx is None:
        _idx = {}
        for per, unc, b, lab, t in u.load(): _idx.setdefault(b, []).append((lab, strip(t), per))
    p = strip(phrase)
    hits = [(lab, per) for lab, t, per in _idx.get(book, []) if p in t]
    ok = [(lab, per) for lab, per in hits if lab.replace(' ', '').startswith(chap.replace(' ', '')) or chap.replace(' ', '') in lab.replace(' ', '')]
    return ok, [h[0] for h in hits]

def section(c):
    p = os.path.join(R, 'content/chinese', c + '.pt-br.md')
    if not os.path.exists(p): return []
    t = open(p, encoding='utf-8').read()
    a = t.find('### Usos antigos')
    if a < 0: return []
    e = min(x for x in (t.find('\n###', a + 5), t.find('\n## ', a + 5), len(t)) if x >= 0)
    return t[a:e].split('\n')[1:]

def check(cs):
    bad = 0
    for c in cs:
        ls = section(c)
        if not any(' ([[' in l for l in ls): continue
        noted = any(l.startswith('* ') and not Q.search(l) for l in ls)
        for l in ls:
            m = re.match(r'\s*\* \*\*(.*?):\*\*', l)
            k = PERIOD.get(m.group(1)) if m else None
            for q in Q.finditer(l):
                ph, page, ch = q.groups()
                b = BOOK.get(page)
                if not b or not strip(ph): continue   # not a quotation of research/texts
                if c not in ph and not any(x in ph for x in WRITTEN_AS.get(c, '')):
                    if noted: print(c, 'char not in phrase (the section has a note):', ph)
                    else: bad += 1; print(c, 'CHAR NOT IN PHRASE (no note in the section; or add it to WRITTEN_AS):', ph)
                ok, hits = find(ph, b, ch)
                if not ok:
                    bad += 1; print(c, 'NOT FOUND' if not hits else 'OTHER CHAPTER', ph, '@', b, ch, hits[:4])
                elif k and k not in {per for lab, per in ok}:
                    bad += 1; print(c, 'PERIOD', k, '!=', {per for lab, per in ok}, ph, '@', b, ch)
    print('problems:', bad)
    return bad

if __name__ == '__main__':
    a = sys.argv[1:]
    cs = list(''.join(a)) if a else sorted(os.path.basename(p).split('.')[0] for p in glob.glob(os.path.join(R, 'content/chinese/*.pt-br.md')))
    sys.exit(1 if check([c for c in cs if len(c) == 1]) else 0)

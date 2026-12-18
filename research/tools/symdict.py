#!/usr/bin/env python3
"""symdict.py WORD [MAXCHARS] : print the entry WORD from Eberhard's A Dictionary of Chinese Symbols (pdf in srcmat;
with the PDF page). The text is extracted once to srcmat/symbols/eberhard.json. symdict.py --list Eberhard : list the headwords.
(Until 2026-12-18 it also read Cirlot, Chevalier & Gheerbrant and Chetwynd; removed with them from the site, by
Cauê's decision: we do not use them.)"""
import sys, os, re, json, glob, html
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'srcmat', 'symbols')
SRC = os.path.dirname(S)

def clean(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip()

def eberhard():
    import pymupdf
    d = pymupdf.open(os.path.join(SRC, 'A dictionary of Chinese symbols.pdf'))
    out = {}; cur = None
    def norm(h):
        h = h.strip()
        p = h.split(' ')
        n = len(p)
        if n % 2 == 0 and p[:n // 2] == p[n // 2:]: return ' '.join(p[:n // 2])
        if len(h) % 2 == 0 and h[:len(h) // 2] == h[len(h) // 2:]: return h[:len(h) // 2]
        return h
    for i in range(10, d.page_count):
        ls = [l.strip() for l in d[i].get_text().split('\n') if l.strip()]
        k = 0
        while k < len(ls):
            l = ls[k]; nx = ls[k + 1] if k + 1 < len(ls) else ''
            if re.fullmatch(r"[A-Z][A-Za-z ,'\-()]{1,60}", l) and re.fullmatch(r"[a-zü][a-zü\- ,/()']{0,40}", nx) and len(l.split()) <= 8:
                cur = {'loc': f'PDF p.{i + 1}', 'text': ''}; out.setdefault(norm(l).lower(), []).append(cur); k += 2; continue
            if cur is not None: cur['text'] += ' ' + l
            k += 1
    return out

def load(name, fn):
    p = os.path.join(S, name + '.json')
    if not os.path.exists(p): json.dump(fn(), open(p, 'w'), ensure_ascii=False)
    return json.load(open(p))

D = {'Eberhard': lambda: load('eberhard', eberhard)}
if __name__ == '__main__':
    if sys.argv[1] == '--list':
        for k in sorted(D[sys.argv[2]]()): print(k)
        sys.exit()
    w = sys.argv[1].lower(); n = int(sys.argv[2]) if len(sys.argv) > 2 else 2500
    for name, f in D.items():
        dd = f(); es = [e for k in sorted(dd) if k == w or k.startswith((w + ',', w + ' (')) for e in dd[k]]
        for e in es:
            print(f'=== {name} [{e["loc"]}] ({len(e["text"])} chars)')
            print(e['text'][:n])
        if not es: print(f'=== {name}: (no entry)')

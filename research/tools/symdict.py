#!/usr/bin/env python3
"""symdict.py WORD [MAXCHARS] : print the entry WORD from the three symbol dictionaries in srcmat:
Cirlot (A Dictionary of Symbols, epub), Chevalier & Gheerbrant (The Penguin Dictionary of Symbols, epub; with the
printed page number when the epub has it) and Chetwynd (Dictionary of Symbols, pdf; with the PDF page).
The texts are extracted once to srcmat/symbols/*.json. symdict.py --list D : list the headwords of D."""
import sys, os, re, json, glob, html
S = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'srcmat', 'symbols')
SRC = os.path.dirname(S)

def clean(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', x))).strip()

def cirlot():
    out = {}
    for f in sorted(glob.glob(os.path.join(S, 'cirlot/epub/OEBPS/Text/*.xhtml'))):
        t = open(f, encoding='utf-8').read()
        for m in re.finditer(r'<p class="entry"[^>]*><span class="entry-title">(.*?)</span>(.*?)</p>((?:\s*<p class="(?:entry-cont|indent|noindent)[^"]*"[^>]*>.*?</p>)*)', t, re.S):
            out.setdefault(clean(m.group(1)).lower(), []).append({'loc': os.path.basename(f), 'text': clean(m.group(2) + ' ' + m.group(3))})
    return out

def penguin():
    out = {}; page = ''; cur = None
    files = sorted(glob.glob(os.path.join(S, 'penguin/epub/OEBPS/part*.html')), key=lambda f: int(re.search(r'(\d+)', os.path.basename(f)).group(1)))
    for f in files:
        for p in re.findall(r'<p[^>]*>(.*?)</p>', open(f, encoding='utf-8').read(), re.S):
            s = clean(p)
            if re.fullmatch(r'\d{1,4}', s): page = s; continue
            if re.fullmatch(r'[A-Z][A-Z \-,\']+', s): continue  # running head
            m = re.match(r"([a-z][a-z'\-]*(?: [a-z'\-]+){0,3}(?:, [a-z'\-() ]+)*) ([A-Z(\[‘'\"].*)", s)
            if not m:
                m = re.match(r"([A-Z][a-z]+, the(?: \([^)]*\))?) (.*)", s)
            if m and '.' not in m.group(1):
                cur = {'loc': 'p. ' + page if page else '', 'text': m.group(2)}
                out.setdefault(m.group(1).lower(), []).append(cur)
            elif cur is not None:
                cur['text'] += '\n' + s
    return out

def chetwynd():
    import pymupdf
    d = pymupdf.open(os.path.join(SRC, 'Dictionary of Symbols - Tom Chetwynd.pdf'))
    return [d[i].get_text() for i in range(d.page_count)]

def chetwynd_entry(pages, w, n=4000):
    """every place where the headword stands alone on a line (not the running head), with the text after it"""
    out = []
    for i, t in enumerate(pages):
        for m in re.finditer(r'\n' + re.escape(w.upper()) + r' ?\n', t):
            if m.start() < 40: continue
            txt = t[m.end():] + ''.join(pages[i + 1:i + 3])
            out.append({'loc': f'PDF p.{i + 1}', 'text': re.sub(r'\s+', ' ', txt)[:n]})
    return out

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

D = {'Eberhard': lambda: load('eberhard', eberhard), 'Cirlot': lambda: load('cirlot', cirlot), 'Chevalier & Gheerbrant': lambda: load('penguin', penguin), 'Chetwynd': lambda: load('chetwynd', chetwynd)}
if __name__ == '__main__':
    if sys.argv[1] == '--list':
        for k in sorted(D[sys.argv[2]]()) if sys.argv[2] != 'Chetwynd' else []: print(k)
        sys.exit()
    w = sys.argv[1].lower(); n = int(sys.argv[2]) if len(sys.argv) > 2 else 2500
    for name, f in D.items():
        if name == 'Chetwynd': es = chetwynd_entry(f(), w)
        else:
            dd = f(); es = [e for k in sorted(dd) if k == w or k.startswith((w + ',', w + ' (')) for e in dd[k]]
        for e in es:
            print(f'=== {name} [{e["loc"]}] ({len(e["text"])} chars)')
            print(e['text'][:n])
        if not es: print(f'=== {name}: (no entry)')

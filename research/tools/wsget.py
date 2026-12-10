#!/usr/bin/env python3
"""Download a classic from zh.wikisource as plain text, one file per sub-page.
usage: wsget.py BOOK [OUTDIR]   (e.g. wsget.py 詩經) -> research/texts/BOOK/*.txt
Follows the [[/sub|..]] and [[BOOK/sub|..]] links of the main page (one level, or two
when a sub-page is itself an index). Only the book name is sent to wikisource."""
import sys, os, re, time, urllib.parse, urllib.request
B = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', 'texts', B)
os.makedirs(OUT, exist_ok=True)
def raw(p):
    u = 'https://zh.wikisource.org/wiki/' + urllib.parse.quote(p) + '?action=raw'
    req = urllib.request.Request(u, headers={'User-Agent': 'classics-text-reader/0.1'})
    for i in range(3):
        try:
            return urllib.request.urlopen(req, timeout=60).read().decode('utf8')
        except Exception as e:
            time.sleep(3)
    return ''
def links(t, base):
    r = []
    for m in re.finditer(r'\[\[([^\]|#]+)', t):
        l = m.group(1).strip()
        if l.startswith('/'): l = base + l
        elif l.startswith('../'): l = base.rsplit('/', 1)[0] + l[2:]
        if l.startswith(B + '/') and l not in r: r.append(l)
    return r
def clean(t):
    t = re.sub(r'\{\{[^{}]*\}\}', '', t); t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S); t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'''?|^=+|=+$", '', t, flags=re.M)
    return t
main = raw(B)
todo = links(main, B); seen = set()
while todo:
    p = todo.pop(0)
    if p in seen: continue
    seen.add(p)
    t = raw(p); time.sleep(0.3)
    sub = links(t, p)
    body = clean(t)
    if len(re.findall(r'[一-鿿]', body)) < 40 and sub and p.count('/') < 2:
        todo = sub + todo; continue
    fn = os.path.join(OUT, p[len(B) + 1:].replace('/', '_') + '.txt')
    open(fn, 'w').write(body)
print(B, len(os.listdir(OUT)), 'files')

#!/usr/bin/env python3
"""Download a classic from zh.wikisource as plain text, one file per sub-page.
usage: wsget.py [--notes] BOOK [OUTDIR] [--pages SUB...]
  (e.g. wsget.py 詩經) -> research/texts/BOOK/*.txt
Follows the [[/sub|..]] and [[BOOK/sub|..]] links of the main page (one level, or two
when a sub-page is itself an index). Only the book name is sent to wikisource.
--notes: for the commentary editions (毛詩正義, 周禮注疏…): the templates that hold the
  text ({{yw|經}}, {{*|注}}, {{green|釋文}}, ...) are unwrapped instead of dropped; the
  commentary is put in （ ）.
--pages SUB...: fetch only these sub-pages of BOOK (e.g. --pages 卷一 卷五)."""
import sys, os, re, time, urllib.parse, urllib.request
A = sys.argv[1:]
NOTES = '--notes' in A
if NOTES: A.remove('--notes')
PAGES = None
if '--pages' in A:
    i = A.index('--pages'); PAGES = A[i + 1:]; A = A[:i]
B = A[0]
OUT = A[1] if len(A) > 1 else os.path.join(os.path.dirname(__file__), '..', 'texts', B)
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
def render(p):
    # pages transcluded from the scans (<pages index=.../>): take the rendered html
    u = 'https://zh.wikisource.org/w/index.php?title=' + urllib.parse.quote(p) + '&action=render'
    req = urllib.request.Request(u, headers={'User-Agent': 'classics-text-reader/0.1'})
    try: h = urllib.request.urlopen(req, timeout=60).read().decode('utf8')
    except Exception: return ''
    h = re.sub(r'<style.*?</style>', '', h, flags=re.S)
    h = re.sub(r'<br\s*/?>|</p>|</div>', '\n', h)
    import html as H
    return H.unescape(re.sub(r'<[^>]+>', '', h))
def links(t, base):
    r = []
    for m in re.finditer(r'\[\[([^\]|#]+)', t):
        l = m.group(1).strip()
        if l.startswith('/'): l = base + l
        elif l.startswith('../'): l = base.rsplit('/', 1)[0] + l[2:]
        if l.startswith(B + '/') and l not in r: r.append(l)
    return r
def unwrap(m):
    parts = m.group(1).split('|')
    name = parts[0].strip().lower()
    if len(parts) < 2 or name in ('header', 'textquality', 'versions', 'further', 'disambig'): return ''
    body = parts[-1]
    if re.match(r'\s*[A-Za-z0-9_ ]+\s*=', body): return ''
    return '（' + body + '）' if name in ('*', 'sm', 'small', 'smaller', '注', '小字') else body
def clean(t):
    if NOTES:
        t = re.sub(r'-\{(?:[A-Za-z]\|)?([^{}]*)\}-', r'\1', t)
        for _ in range(6): t = re.sub(r'\{\{([^{}]*)\}\}', unwrap, t)
    t = re.sub(r'\{\{[^{}]*\}\}', '', t); t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S); t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'''?|^=+|=+$", '', t, flags=re.M)
    return t
main = raw(B)
todo = [B + '/' + p for p in PAGES] if PAGES else links(main, B); seen = set()
while todo:
    p = todo.pop(0)
    if p in seen: continue
    seen.add(p)
    t = raw(p); time.sleep(0.3)
    sub = links(t, p)
    body = clean(t)
    if '<pages ' in t: body = render(p)
    if not t: print('failed:', p); continue
    if len(re.findall(r'[一-鿿]', body)) < 40 and sub and p.count('/') < 2:
        todo = sub + todo; continue
    fn = os.path.join(OUT, p[len(B) + 1:].replace('/', '_') + '.txt')
    open(fn, 'w').write(body)
print(B, len(os.listdir(OUT)), 'files')

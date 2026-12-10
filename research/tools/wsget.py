#!/usr/bin/env python3
"""Download a classic from zh.wikisource as plain text, one file per sub-page.
usage: wsget.py [--notes] BOOK [OUTDIR] [--pages SUB...]
  (e.g. wsget.py 詩經) -> research/texts/BOOK/*.txt
Follows the [[/sub|..]] and [[BOOK/sub|..]] links of the main page (one level, or two
when a sub-page is itself an index). Only the book name is sent to wikisource.
{{:PAGE}} transclusions are fetched and inlined.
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
            if getattr(e, 'code', 0) == 404: return ''
            time.sleep(10 * (i + 1))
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
def transclude(t, depth=0):
    # {{:PAGE}} includes another page (e.g. 春秋左氏傳/襄公 includes 襄公/廿五年): fetch and inline it
    if depth > 2: return t
    def f(m):
        p = m.group(1).strip()
        time.sleep(0.3)
        t = re.sub(r'<noinclude>.*?</noinclude>|\[\[(?:Category|分類|分类):[^\]]*\]\]', '', raw(p), flags=re.S)
        return transclude(t, depth + 1)
    return re.sub(r'\{\{:([^{}|]+)\}\}', f, t)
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
# templates that wrap words of the text itself (names, book titles, rare characters, alternate readings):
# keep their first argument. Before 2026-12-10 they were dropped, and the 史記 lost its proper names
# (曰若稽古帝堯 became 曰若稽古：曰 in the 尚書, {{書|易}}曰 became 曰 in the 史記).
INLINE = {'專', '專名', '书', '書', '書名', '标', '標', 'propernoun', 'proper noun', 'pn', '另', '另2', '僻字', '僻',
          'wavybookmark', 'wavy', '人名', '地名', '異體', '异体', '黑', 'yl', '讀', '加點', '着重', '缺字', '粗'}
UNKNOWN = {}
def conv(m):
    # -{zh:筴;zh-hans:策;zh-hant:筴}- -> the zh-hant (or first) variant; -{X}- -> X
    b = m.group(1)
    if ':' not in b: return b
    v = dict(x.split(':', 1) for x in b.split(';') if ':' in x)
    return v.get('zh-hant', v.get('zh-tw', v.get('zh', next(iter(v.values()), ''))))
COLOR = {'blue', 'red', 'green', 'deeppink', 'quote', 'color'}  # {{blue|text}}, {{color|red|text}}: coloured or quoted passages of the text
def inline(m):
    parts = m.group(1).split('|')
    name = parts[0].strip().lower()
    if name in INLINE and len(parts) > 1: return parts[1]
    if name in COLOR and len(parts) > 1:
        return parts[2] if name == 'color' and len(parts) > 2 else parts[1]
    if NOTES: return unwrap(m)
    if name: UNKNOWN[name] = 1
    return ''  # innermost first, so a note inside a quoted passage is gone before the passage is unwrapped
def clean(t):
    t = re.sub(r'<ref[^>]*/>', '', t); t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S)
    t = re.sub(r'-\{(?:[A-Za-z]\|)?([^{}]*)\}-', conv, t)
    for _ in range(6): t = re.sub(r'\{\{([^{}]*)\}\}', inline, t)
    # the 漢書 marks book titles with <…> (<易>曰): keep them as 《…》 before the html tags are dropped
    t = re.sub(r'<([^<>A-Za-z/!][^<>]{0,20})>', r'《\1》', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'''?|^=+|=+$", '', t, flags=re.M)
    return t
main = raw(B)
todo = [B + '/' + p for p in PAGES] if PAGES else links(main, B); seen = set()
while todo:
    p = todo.pop(0)
    if p in seen: continue
    seen.add(p)
    t = raw(p); time.sleep(1)
    sub = links(t, p)
    t = transclude(t)
    body = clean(t)
    if '<pages ' in t: body = render(p)
    if not t: print('failed:', p); continue
    if len(re.findall(r'[一-鿿]', body)) < 40 and sub and p.count('/') < 2:
        todo = sub + todo; continue
    fn = os.path.join(OUT, p[len(B) + 1:].replace('/', '_') + '.txt')
    open(fn, 'w').write(body)
print(B, len(os.listdir(OUT)), 'files')
if UNKNOWN: print('templates dropped:', ' '.join(sorted(UNKNOWN)), file=sys.stderr)

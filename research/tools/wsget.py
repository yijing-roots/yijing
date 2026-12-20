#!/usr/bin/env python3
"""Download a classic from zh.wikisource as plain text, one file per sub-page.
usage: wsget.py [--notes|--star] BOOK [OUTDIR] [--pages SUB...]
  (e.g. wsget.py 詩經) -> research/texts/BOOK/*.txt
Follows the [[/sub|..]] and [[BOOK/sub|..]] links of the main page (one level, or two
when a sub-page is itself an index). Only the book name is sent to wikisource.
{{:PAGE}} transclusions are fetched and inlined.
--notes: for the commentary editions (毛詩正義, 周禮注疏…): the templates that hold the
  text ({{yw|經}}, {{*|注}}, {{green|釋文}}, ...) are unwrapped instead of dropped; the
  commentary is put in （ ）.
--star: the {{*|…}} template holds the text itself, not a note: kept as plain text (the 公羊傳 and
  穀梁傳 on Wikisource put each 傳 in it, under its 經 entry; without --star only the 經 is left).
--pages SUB...: fetch only these sub-pages of BOOK (e.g. --pages 卷一 卷五).
--selftest: check the reading of the -{…}- conversion markup and exit."""
import sys, os, re, time, urllib.parse, urllib.request
CONV_RX = re.compile(r'-\{(?:([A-Za-z]{1,2}|zh(?:-[A-Za-z]+)?(?:\s*;\s*zh(?:-[A-Za-z]+)?)*\s*;?)\|)?([^{}]*)\}-')
VARIANT = re.compile(r'\s*(zh(?:-[A-Za-z]+)?)\s*[:：]', re.I)
TRAD = ('zh-hant', 'zh-tw', 'zh-hk', 'zh-mo', 'zh')
SIMP = ('zh-hans', 'zh-cn', 'zh-sg', 'zh-my')
def conv(m):
    # Wikisource's conversion markup -> the traditional form, for any spacing and order of the variants:
    # -{zh-hans:余; zh-hant:餘;}- -> 餘; -{zh:筴;zh-hans:策;zh-hant:筴}- -> 筴; -{X}- (protected) -> X.
    # zh-hant, else zh-tw, zh-hk, zh-mo, zh, else the first variant that is not simplified.
    # Before 2026-12-16 a space before a key ('; zh-hant:') hid it, and the simplified form was kept.
    flag, b = m.group(1), m.group(2)
    if flag and flag.upper() in ('H', 'T', 'D'): return ''   # a rule or a title only: nothing shown
    if flag and flag.lower().startswith('zh'):   # -{zh-hant;zh-hans|X}-: X only in those variants
        return b if set(re.split(r'\s*;\s*', flag.lower())) & set(TRAD) else ''
    if flag and flag.upper() == 'R' or not VARIANT.match(b): return b
    v = {}   # split only before a variant code, so a ； of the text inside a value stays
    for x in re.split(r'[;；](?=\s*zh(?:-[A-Za-z]+)?\s*[:：])', b):
        k = VARIANT.match(x)
        v.setdefault(k.group(1).lower(), re.sub(r'[\s;]+$', '', x[k.end():].strip()))
    for k in TRAD:
        if v.get(k): return v[k]
    return next((x for k, x in v.items() if k not in SIMP and x), next(iter(v.values()), ''))
def _selftest():
    c = lambda s: CONV_RX.sub(conv, s)
    for s, want in [('七百-{zh-hans:余; zh-hant:餘;}-里', '七百餘里'), ('-{zh-hans:余;zh-hant:餘}-', '餘'),
                    ('-{zh-hant:餘; zh-hans:余}-', '餘'), ('-{ zh-hans : 余 ; zh-hant : 餘 ; }-', '餘'),
                    ('-{zh:筴;zh-hans:策;zh-hant:筴}-', '筴'), ('-{zh-cn:余；zh-tw:餘}-', '餘'),
                    ('-{zh-hans:余;zh-hk:餘;}-', '餘'), ('-{zh-hans:余\n;zh-hant:餘\n}-', '餘'),
                    ('-{zh-Hans:余;zh-Hant:餘}-', '餘'), ('春秋-{穀}-梁傳', '春秋穀梁傳'),
                    ('-{A|zh-hans:余; zh-hant:餘}-', '餘'), ('-{H|zh-hans:余; zh-hant:餘}-', ''),
                    ('-{R|zh-hans:余}-', 'zh-hans:余'), ('-{zh-hans:余;}-', '余'), ('-{雲}-', '雲'),
                    ('-{zh-hans:甲；乙;zh-hant:丙；丁;}-', '丙；丁'),
                    ('-{zh-hant;zh-hans|甲}-', '甲'), ('-{zh-hans|甲}-', '')]:
        assert c(s) == want, (s, c(s), want)
    print('conv: ok')
A = sys.argv[1:]
if not A: sys.exit(__doc__)
if A == ['--selftest']: _selftest(); sys.exit()
NOTES = '--notes' in A
if NOTES: A.remove('--notes')
STAR = '--star' in A
if STAR: A.remove('--star')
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
        if l.startswith('/'): l = base + '/' + l[1:].strip()     # [[/ 卷一]] (潛夫論)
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
          'wavybookmark', 'wavy', '人名', '地名', '異體', '异体', '黑', 'yl', '讀', '加點', '着重', '缺字', '粗', 'pua'}
UNKNOWN = {}
ALT = []   # {{另|shown|一作…}}: the page shows the first; listed at the end, to check against the received text
COLOR = {'blue', 'red', 'green', 'deeppink', 'quote', 'color'}  # {{blue|text}}, {{color|red|text}}: coloured or quoted passages of the text
def inline(m):
    parts = m.group(1).split('|')
    name = parts[0].strip().lower()
    if name in ('另', '另2') and len(parts) > 2: ALT.append(parts[1] + '|' + '|'.join(parts[2:])[:30])
    if name in INLINE and len(parts) > 1: return parts[1]
    if STAR and name == '*' and len(parts) > 1: return '|'.join(parts[1:])
    if name in COLOR and len(parts) > 1:
        return parts[2] if name == 'color' and len(parts) > 2 else parts[1]
    if NOTES: return unwrap(m)
    if name: UNKNOWN[name] = 1
    return ''  # innermost first, so a note inside a quoted passage is gone before the passage is unwrapped
def clean(t):
    t = re.sub(r'<ref[^>]*/>', '', t); t = re.sub(r'<ref[^>]*>.*?</ref>', '', t, flags=re.S)
    t = CONV_RX.sub(conv, t)
    for _ in range(6): t = re.sub(r'\{\{([^{}]*)\}\}', inline, t)
    # the 漢書 marks book titles with <…> (<易>曰): keep them as 《…》 before the html tags are dropped
    t = re.sub(r'<([^<>A-Za-z/!][^<>]{0,20})>', r'《\1》', t)
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'''?|^=+|=+$", '', t, flags=re.M)
    t = re.sub(r'__[A-Z]+__|\[\[|\]\]', '', t)   # __TOC__, unbalanced [[ in the source
    return t
main = raw(B)
todo = [B + '/' + p for p in PAGES] if PAGES else links(main, B); seen = set()
if re.search(r'\{\{\s*(versions|disambig)', main, re.I) and not todo:
    sys.exit(B + ': a page of editions: pass the edition, e.g. wsget.py "' + B + ' (維基文庫點校本)" research/texts/' + B)
if not todo and not PAGES:   # a book on one page (爾雅): the main page is the text
    open(os.path.join(OUT, B.split('/')[-1] + '.txt'), 'w').write(clean(transclude(main)))
while todo:
    p = todo.pop(0)
    if p in seen: continue
    seen.add(p)
    t = raw(p); time.sleep(1)
    rd = re.match(r'\s*#(?:REDIRECT|重定向)\s*\[\[([^\]|#]+)', t, re.I)
    if rd:
        # 呂氏春秋/卷一 -> 呂氏春秋注/孟春紀 (the text is elsewhere): fetch it; 新序/善謀/卷上 -> 新序/善謀 (a page of
        # the book, fetched under its own name): skip
        tgt = rd.group(1).strip()
        if tgt in seen or tgt in todo or (tgt.startswith(B + '/') and p.startswith(tgt + '/')): continue
        t = raw(tgt); time.sleep(1)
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
if ALT: print(f'{{{{另}}}} ({len(ALT)}, the first form kept):', ' '.join(ALT[:60]), file=sys.stderr)
if UNKNOWN: print('templates dropped:', ' '.join(sorted(UNKNOWN)), file=sys.stderr)

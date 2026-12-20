#!/usr/bin/env python3
"""Uses of a character in the early texts (research/texts), grouped by period, oldest first.

usage: ancientuses.py C [C...]             candidate list per character -> research/uses/C.txt (and stdout with -p)
       ancientuses.py --counts C          counts per period
       ancientuses.py --ctx C BOOK STEM N print occurrence N of C in BOOK/STEM with a wide context
       ancientuses.py --grep REGEX [period]  every match of REGEX with book, chapter and context

The period table is research/texts/periods.yaml (one place). For each period the occurrences
are clustered by the words around the character (the bigram prev+C or C+next that is most
frequent among all its occurrences), and the clusters are listed with their count and the
shortest example from the oldest text, so the different senses show up side by side.
Choose the examples by reading them in context (--ctx): the clustering only proposes.
In Python: load(), occurrences(c), by_period(c), counts(c). The generator counts the character pages' @TEXTS@
with a port of load() and clean_lines() (generator/src/charblocks/texts.rs): change both together.
"""
import os, re, sys, glob, collections, yaml
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
T = os.path.join(R, 'research/texts')
CFG = yaml.safe_load(open(os.path.join(T, 'periods.yaml')))
PER = CFG['periods']
ORDER = ['a', 'b', 'c', 'd', 'x']
PUNCT = '．，。；：！？、「」『』《》〈〉（）()…—　 ,.;:!?\n'

GUOYU = {1: '周語上', 2: '周語中', 3: '周語下', 4: '魯語上', 5: '魯語下', 6: '齊語', 7: '晉語一', 8: '晉語二', 9: '晉語三',
         10: '晉語四', 11: '晉語五', 12: '晉語六', 13: '晉語七', 14: '晉語八', 15: '晉語九', 16: '鄭語', 17: '楚語上',
         18: '楚語下', 19: '吳語', 20: '越語上', 21: '越語下'}
DUKES = {'隱': 722, '桓': 711, '莊': 693, '閔': 661, '僖': 659, '文': 626, '宣': 608, '成': 590, '襄': 572, '昭': 541, '定': 509, '哀': 494}
CN = {'元': 1, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}

def cnum(s):
    if s in ('元', '一'): return 1
    n = 0
    if '十' in s:
        a, _, b = s.partition('十'); n = (CN.get(a, 1) if a else 1) * 10 + (CN.get(b, 0) if b else 0)
    else: n = CN.get(s, 0)
    return n

def clean_lines(raw, book):
    raw = raw.split('註解')[0]
    raw = re.sub(r'-\{(?:[^{}|]*\|)?(.*?)\}-', r'\1', raw)
    raw = re.sub(r'\{\{header.*?\}\}', '', raw, flags=re.S)
    raw = re.sub(r'<[^>]+>', '', raw)
    raw = re.sub(r'（[^（）]*）', '', raw)
    out = []
    # a few 詩經 pages (柏舟 (邶風)) write the poem without the ':' indent: keep their verse lines
    plain = book == '詩經' and not re.search(r'^:', raw, re.M)
    for l in raw.split('\n'):
        if book == '詩經':
            if l.startswith(':') and '《' not in l: out.append(l[1:])
            elif plain and re.search('[，。？！]', l) and not re.match(r'\s*(毛詩序|分類|Category)', l) and '《' not in l and '‧' not in l:
                out.append(l.strip())
            continue
        if re.match(r'\s*(毛詩序|缩略图|分類|Category|\||\{|\}|__|案|\[\[)', l) or re.search('的|原作|整理|版本', l): continue
        out.append(l.lstrip(':').strip())
    return out

_books = None
def load():
    """list of (period, uncertain, book, chapter label, text) units, one per file (or per 左傳 year / 國語 speech)."""
    global _books
    if _books is not None: return _books
    _books = []
    for b, cfg in CFG['books'].items():
        if cfg.get('period') == 'skip': continue
        files = sorted(glob.glob(os.path.join(T, b, '*.txt')))
        stems = [os.path.basename(f)[:-4] for f in files]
        for f, st in zip(files, stems):
            if st in ('全覽', '序') or st in (cfg.get('exclude') or []) or '序' in st and b != '詩經' or st.startswith(('題', '書', '劉向書錄')): continue
            if any(s.startswith(st + '_') for s in stems): continue      # parent of split chapters
            raw = open(f).read()
            per, unc = cfg.get('period'), bool(cfg.get('uncertain'))
            label = st
            m = re.search(r'section\s*=\s*([^\n|]*)', raw)
            if b == '詩經':
                head = next((l for l in raw.split('\n') if '‧' in l), '')
                sec = head.split('‧')[0].strip()
                if sec not in cfg['sections']: sec = '國風'      # 唐, 王, 鄭 and the poems without a header line
                per = cfg['sections'].get(sec, 'b'); unc = sec in cfg.get('uncertain_sections', [])
                label = f"{sec} {st.replace('_(', ' (').replace('_', '')}"   # 柏舟 (邶風) / 柏舟 (鄘風): two poems, one name
            for p, lst in (cfg.get('chapters') or {}).items():   # any book may split by file (尚書, 金文)
                if st in lst: per = p
            if b == '詩經': pass
            elif b == '尚書':
                unc = st in cfg.get('uncertain_chapters', [])
                if st in cfg.get('tsinghua', []): per, label = 'c', st + ' (tiras de 清華, c. 305 AEC)'
                elif per == 'c': unc = True
            elif b == '國語':
                k = int(re.sub(r'\D', '', st) or 0); label = GUOYU.get(k, st)
            elif m and b in ('說苑', '白虎通', '史記'):
                sec = re.sub(r'-\{(?:[^{}|]*\|)?(.*?)\}-', r'\1', m.group(1)).strip()
                label = re.sub(r'\s*第\S+$', '', re.sub(r'^卷\S+\s*', '', sec)) or sec
                if b == '史記': label = re.sub(r'^卷0*', '卷', st) + ' ' + label
            else:
                label = re.sub(r'^卷0*', '卷', st).replace('_', ' ')
            lines = clean_lines(raw, b)
            if b == '春秋左氏傳':
                cur, buf = st, []
                def flush():
                    if buf: _books.append((per, unc, b, cur, '\n'.join(buf)))
                for l in lines:
                    mm = re.fullmatch(r'(隱|桓|莊|閔|僖|文|宣|成|襄|昭|定|哀)公(\S+)年', l)
                    if mm:
                        flush(); buf = []
                        n = cnum(mm.group(2)); y = DUKES[mm.group(1)] - n + 1
                        cur = f'{mm.group(1)}公 {n} ({y} AEC)'
                    else: buf.append(l)
                flush()
            else:
                _books.append((per, unc, b, label, '\n'.join(lines)))
    return _books

def page(b): return CFG['books'][b]['page']

def clause(t, i, j):
    a = max(t.rfind(x, 0, i) for x in PUNCT) + 1
    e = min([t.find(x, j) for x in PUNCT if t.find(x, j) >= 0] or [len(t)])
    return a, e

def occurrences(c):
    out = []
    for per, unc, b, lab, t in load():
        for k, m in enumerate(re.finditer(re.escape(c), t)):
            a, e = clause(t, m.start(), m.end())
            # the sentence: up to 。；！？ on both sides
            sa = max(t.rfind(x, 0, m.start()) for x in '．。；！？\n') + 1
            se = min([t.find(x, m.end()) for x in '．。；！？\n' if t.find(x, m.end()) >= 0] or [len(t)])
            prev = t[m.start() - 1] if m.start() > 0 and t[m.start() - 1] not in PUNCT else ''
            nxt = t[m.end()] if m.end() < len(t) and t[m.end()] not in PUNCT else ''
            out.append(dict(per=per, unc=unc, book=b, ch=lab, clause=t[a:e], sent=t[sa:se + 1].strip(),
                            prev=prev, next=nxt, n=k))
    return out

def by_period(c):
    occ = occurrences(c)
    big = collections.Counter()
    for o in occ:
        if o['prev']: big[o['prev'] + c] += 1
        if o['next']: big[c + o['next']] += 1
    res = collections.OrderedDict((p, collections.OrderedDict()) for p in ORDER)
    for o in occ:
        ks = [k for k in (o['prev'] + c if o['prev'] else '', c + o['next'] if o['next'] else '') if k]
        key = max(ks, key=lambda k: big[k]) if ks else c
        res[o['per']].setdefault(key, []).append(o)
    return res

def counts(c):
    n = collections.Counter(o['per'] for o in occurrences(c))
    return [(p, n[p]) for p in ORDER]

def counts_line(c):
    cs = counts(c)
    if not sum(k for p, k in cs if p != 'x'): return ''
    return '* Quantas vezes aparece nos textos antigos que temos (edições do Wikisource): ' + '; '.join(
        f'{PER[p]["name"]} {k}' for p, k in cs if p != 'x') + '.'

BOOKORDER = list(CFG['books'])
def fmt(o):
    q = '?' if o['unc'] else ''
    cl = o['clause'] if len(o['clause']) <= 24 else '…' + o['clause'][:24] + '…'
    return f"{o['book']}{q} {o['ch']} #{o['n']}: {cl}  ‖ {o['sent'][:70]}"

def candidates(c, per_period={'a': 10, 'b': 7, 'c': 6, 'd': 5}, ex={'a': 2, 'b': 2, 'c': 1, 'd': 1}):
    out = [f'===== {c}  ' + '  '.join(f'{p}:{k}' for p, k in counts(c))]
    for p, cl in by_period(c).items():
        if not cl or p not in per_period: continue
        tot = sum(len(v) for v in cl.values())
        out.append(f'-- {p} {PER[p]["name"]} ({PER[p]["dates"]}): {tot} occurrences, {len(cl)} clusters')
        for key, os_ in sorted(cl.items(), key=lambda kv: -len(kv[1]))[:per_period[p]]:
            os_ = sorted(os_, key=lambda o: (BOOKORDER.index(o['book']), len(o['clause'])))
            seen, picks = set(), []
            for o in os_:
                if o['book'] in seen: continue
                seen.add(o['book']); picks.append(o)
                if len(picks) >= ex[p]: break
            out.append(f'  [{key}] x{len(os_)}')
            for o in picks: out.append('     ' + fmt(o))
    return '\n'.join(out)

def ctx(c, book, stem, n, w=150):
    for per, unc, b, lab, t in load():
        if b == book and lab == stem:
            ms = list(re.finditer(re.escape(c), t))
            m = ms[int(n)]
            return t[max(0, m.start() - w):m.end() + w]
    return None

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--counts':
        for c in a[1:]: print(c, counts(c))
    elif a[0] == '--ctx':
        print(ctx(*a[1:5]))
    elif a[0] == '--grep':
        for per, unc, b, lab, t in load():
            if len(a) > 2 and per != a[2]: continue
            for m in re.finditer(a[1], t):
                print(per, b, lab, ':', t[max(0, m.start() - 30):m.end() + 30].replace('\n', ' '))
    else:
        pr = a[0] == '-p'
        os.makedirs(os.path.join(R, 'research/uses'), exist_ok=True)
        for c in a[1:] if pr else a:
            s = candidates(c)
            open(os.path.join(R, 'research/uses', c + '.txt'), 'w').write(s + '\n')
            if pr: print(s)

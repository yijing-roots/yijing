#!/usr/bin/env python3
"""Check the Chinese quotations of the content pages against research/texts.

usage: quotecheck.py [-v] [FILE...]     (default: content/chinese, yijing/context, tradition,
                                          history and studies *.pt-br.md)
       writes research/quotes/quotecheck.tsv and prints the counts and the problems.

A quotation is a run of Chinese characters (4 or more, punctuation allowed) that is tied to a
[[Source]] link of a book we have: written just before it, "PHRASE ([[Page]], CHAPTER…)" (a
translation in quotes may sit between them), or just after it, "[[Page]] (…): "PHRASE"".
The page names are those of research/texts/periods.yaml, plus the commentaries (Zhouyi Jijie,
Zhouyi Zhengyi, Jingdian Shiwen). "……" / "…" split a quotation into pieces that must all occur
in the same chapter. Status:
  OK            found in the cited book (and chapter, when one is given)
  VARIANT       found only after normalising variant forms (爲/為, 説/說…); the forms are listed
  CHAPTER       found in the book, but not in the cited chapter (the chapters found are listed)
  COMMENTARY    found only in the commentary edition of the book (毛傳/鄭箋, 杜預, 鄭玄…)
  OTHERBOOK     not in the cited book, found in another one
  NOTFOUND      nowhere; the closest passage of the cited book is shown (often one character
                missing or changed)
Only candidates: read each one before changing a page.
"""
import os, re, sys, glob, difflib, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import ancientuses as u

EXTRA = {'Zhouyi Jijie': '周易集解', 'Zhouyi Zhengyi': '周易正義', 'Jingdian Shiwen': '經典釋文',
         'Shuowen Jiezi': '說文解字', 'Erya': '爾雅', 'Shiming': '釋名'}
COMM = {'詩經': '毛詩正義', '春秋左氏傳': '春秋左傳正義', '禮記': '禮記正義', '周禮': '周禮注疏', '儀禮': '儀禮注疏',
        '論語': '論語注疏', '楚辭': '楚辭章句'}
PAGE2BOOK = {c['page']: b for b, c in u.CFG['books'].items()}
PAGE2BOOK.update(EXTRA)
CJK = r'㐀-䶿一-鿿豈-﫿\U00020000-\U0003ffff'
PUN = '「」『』“”‘’，。、；：！？…（）《》〈〉·・　'
SEG = re.compile(r'[' + CJK + PUN + r'][' + CJK + PUN + r' ]*')
VAR = {'爲': '為', '説': '說', '衆': '眾', '敎': '教', '旣': '既', '卽': '即', '吿': '告', '黃': '黄', '淸': '清',
       '靑': '青', '户': '戶', '嘆': '歎', '羣': '群', '脩': '修', '槪': '概', '眞': '真', '嵗': '歲', '於': '于',
       '无': '無', '僞': '偽', '鷄': '雞', '雞': '雞', '徧': '遍', '夀': '壽', '敘': '敍', '叙': '敍', '强': '強',
       '彊': '強', '亾': '亡', '兾': '冀', '竝': '並', '并': '並', '册': '冊', '裏': '裡', '峯': '峰', '絶': '絕',
       '綫': '線', '鉤': '鈎', '卻': '却', '鄕': '鄉', '粧': '妝', '回': '迴', '溼': '濕', '涂': '塗', '昬': '昏',
       '餘': '余', '甯': '寧', '寕': '寧', '兇': '凶', '寳': '寶', '珪': '圭', '冰': '氷', '慎': '愼', '蓋': '盖',
       '虚': '虛', '既': '既', '奬': '獎', '値': '值', '冨': '富', '内': '內', '稟': '禀', '敺': '驅', '旹': '時',
       '啓': '啟', '鉅': '巨', '凖': '準', '辤': '辭', '辞': '辭', '躳': '躬', '迹': '跡', '蹟': '跡', '効': '效',
       '游': '遊', '歴': '歷', '厯': '曆', '隄': '堤', '庻': '庶', '廐': '廄', '廏': '廄', '疎': '疏', '踈': '疏',
       '窻': '窗', '牎': '窗', '牕': '窗', '窓': '窗', '猨': '猿', '蝯': '猿', '岳': '嶽', '睹': '覩', '睪': '睾',
       '凾': '函', '衞': '衛', '鳬': '鳧', '乗': '乘', '髙': '高', '䗫': '蟆', '蟇': '蟆', '遁': '遯', '巳': '已', '己': '已', '罋': '甕', '尪': '尫', '豮': '豶', '侄': '姪',
       '鹹': '咸',   # a conversion slip (鹹 for 咸): our texts are corrected (texts/CORRECTIONS.tsv), page quotes may still have it
       '亙': '亘', '恒': '恆', '珎': '珍', '縂': '總', '揔': '總', '摠': '總', '捴': '總'}
NORM = str.maketrans(VAR)

def only(s): return re.sub('[^' + CJK + ']', '', s)

# ---- the texts: one unit per file (the 左傳 per year, the 國語 and 詩經 as ancientuses.load() labels them):
# (label, header = the first lines of the file, text without punctuation)
_units = {}
EDIT = re.compile(r'（[^（）]*）|〈[^〈〉]*〉|\([^()]*\)')   # notes, readings (X) and corrections 〈X〉 of the editions
def clean(raw):
    raw = re.sub(r'-\{(?:[^{}|]*\|)?(.*?)\}-', r'\1', raw)
    raw = re.sub(r'<[^>]+>', '', raw)
    a, b = only(raw), only(EDIT.sub('', raw))
    return a if a == b else a + '|' + b     # both: with the notes and without them
def units(book):
    if book in _units: return _units[book]
    if book in ('春秋左氏傳', '國語', '詩經'):
        out = [(lab, '', clean(t)) for per, unc, b, lab, t in u.load() if b == book]
    else:
        out = []
        for f in sorted(glob.glob(os.path.join(u.T, book, '*.txt'))):
            st = os.path.basename(f)[:-4]; raw = open(f).read()
            if st == '全覽': continue     # the whole book again, on one page
            out.append((st.replace('_', ' '), raw[:600], clean(raw)))
    _units[book] = out
    return out

def pieces(phrase):
    ps = [only(EDIT.sub('', p)) for p in re.split(r'…+|⋯+|\.\.\.', phrase)]
    return [p for p in ps if len(p) >= 2]

def found(ps, book, norm=False):
    res = []
    for lab, h, t in units(book):
        tt = t.translate(NORM) if norm else t
        if all((p.translate(NORM) if norm else p) in tt for p in ps): res.append((lab, h))
    return res

DUKE = re.compile(r'(隱|桓|莊|閔|僖|文|宣|成|襄|昭|定|哀)公\s*([0-9]+|[元一二三四五六七八九十]+)\s*年?')
NUM = '〇零一二三四五六七八九十百'
def cn2(s):
    if s.isdigit(): return int(s)
    if s in ('〇', '零'): return 0
    if '百' in s:
        a, _, b = s.partition('百'); return (u.cnum(a) or 1) * 100 + (cn2(b.lstrip('零〇')) if b else 0)
    return u.cnum(s)
def canon(t):
    """卷第十 / 卷10 / 010 / 第十 -> 10 (a number) or the CJK text, variants normalised"""
    t = re.sub(r'\s+', '', t).translate(NORM)
    m = re.fullmatch(r'(?:卷)?(?:第)?([0-9]+|[' + NUM + r']+)(?:卷)?([上中下]?)', t)
    if m: return str(cn2(m.group(1))) + m.group(2)
    return t
SINGLE = {'說文解字', '爾雅', '釋名'}   # dictionaries: the chapter given on the page is not checked
def chap_ok(chap, lab, h, book=''):
    if not chap or book in SINGLE or len(units(book)) == 1: return True
    labs = {canon(x) for x in [lab] + lab.split()}
    if book == '國語': labs |= {str(k) for k, v in u.GUOYU.items() if v == lab}
    labs |= {canon(re.sub(r'(第[' + NUM + r']+)$', '', x)) for x in lab.split()}
    L = only(lab.translate(NORM))
    numeric = all(canon(x)[:1].isdigit() for x, _, _ in units(book))   # files named 卷001…: the chapter names are not in our copy
    if numeric and not any(canon(x)[:1].isdigit() for x in re.split(r'[,;，；、/\s]+', chap) if x): return True
    for tok in re.split(r'[,;，；、/]|\be\b', chap):
        tok = tok.strip()
        if not re.search('[' + CJK + '0-9]', tok): continue
        m = DUKE.search(tok)
        if m:
            n = m.group(2); n = int(n) if n.isdigit() else u.cnum(n)
            if lab.startswith(f'{m.group(1)}公 {n} ') or lab == f'{m.group(1)}公 {n}': return True
            continue
        for sub in [tok] + tok.split():
            c = canon(sub)
            if not c: continue
            if c in labs: return True
            oc = only(c)
            if len(oc) >= 2 and (oc in L or oc in only(h.translate(NORM))): return True
    return False

def closest(ps, book):
    p = max(ps, key=len)
    best = (0, '', '')
    grams = {p[i:i + 2] for i in range(len(p) - 1)}
    for lab, h, t in units(book):
        if not any(g in t for g in grams): continue
        for g in grams:
            for m in re.finditer(re.escape(g), t):
                a = max(0, m.start() - len(p)); w = t[a:m.end() + len(p)]
                sm = difflib.SequenceMatcher(None, p, w, autojunk=False)
                blocks = sm.get_matching_blocks()
                n = sum(b.size for b in blocks)
                if n > best[0]:
                    i0 = blocks[0].b; i1 = blocks[-2].b + blocks[-2].size if len(blocks) > 1 else i0
                    best = (n, lab, w[i0:i1])
        if best[0] == len(p): break
    return best

NAME2BOOK = dict(PAGE2BOOK)
NAME2BOOK.update({b: b for b in os.listdir(u.T) if os.path.isdir(os.path.join(u.T, b))})
NAME2BOOK.update({'左傳': '春秋左氏傳', '說文': '說文解字', '公羊傳': '春秋公羊傳', '穀梁傳': '春秋穀梁傳', '詩': '詩經'})
NAMES = '|'.join(sorted(map(re.escape, NAME2BOOK), key=len, reverse=True))
LINK = re.compile(r'\[\[([^\]|]+)\]\]')
def quotes(path):
    for ln, line in enumerate(open(path), 1):
        if line.startswith(('title', 'pinyin', 'inline_', '---', '![')): continue
        links = [(m.start(), m.end(), m.group(1)) for m in LINK.finditer(line)]
        # spans of the citation parentheses "([[X]], chapter…)": not quotations
        cites = []
        for a, e, name in links:
            if line[max(0, a - 1):a] == '(':
                z = line.find(')', e); cites.append((a, z if z > 0 else len(line)))
        for m in SEG.finditer(line):
            s, e = m.start(), m.end()
            if any(a <= s < z for a, z in cites): continue
            if any(a <= s < z for a, z, _ in links): continue
            ph = m.group(0).strip()
            if len(only(ph)) < 4: continue
            book = chap = None
            for a, z, name in links:          # the link right after
                if a < e: continue
                gap = line[e:a]
                if re.fullmatch(r'[\s"”」\'’)]*\(?', gap) or re.fullmatch(r'["”\s]*[,;:]?\s*["“][^"“”]*["”]\s*\(', gap):
                    if name in PAGE2BOOK:
                        book = PAGE2BOOK[name]
                        if line[z:z + 2] == ', ' and line[a - 1:a] == '(':
                            q = line.find(')', z); chap = line[z + 2:q if q > 0 else len(line)]
                break
            if not book:                      # or the link just before: [[Erya]] (…): "PHRASE", (via [[X]], 卷10): PHRASE
                for a, z, name in reversed(links):
                    if z > s: continue
                    gap = line[z:s]
                    mm = (re.fullmatch(r'\s*(?:\(([^()]{0,40})\))?\s*[,:]\s*["“「]?\s*', gap) or
                          re.fullmatch(r',\s*([^()\[\]]{0,30})\)\s*:\s*["“「]?\s*', gap) or
                          (re.fullmatch(r'[^\[\]' + CJK + r']{0,60}[:"“]\s*["“]?\s*', gap) and re.match(r'()', gap)))
                    if mm and name in PAGE2BOOK:
                        book = PAGE2BOOK[name]
                        if mm.group(1) and re.search('[' + CJK + ']', mm.group(1)): chap = mm.group(1)
                    break
            if not book:                      # a book named in plain text: "Shijing: PHRASE", "segundo o 爾雅: PHRASE"
                mm = re.search(r'(?:^|[\s(*])(' + NAMES + r')\**(?:\s*\(([^()]{0,30})\))?\s*:\s*["“「]?\s*$', line[:s])
                if mm:
                    book = NAME2BOOK[mm.group(1)]
                    if mm.group(2) and re.search('[' + CJK + ']', mm.group(2)): chap = mm.group(2)
            if book and os.path.isdir(os.path.join(u.T, book)) and any(only(ph) in only(l) for l, h, t in units(book)): continue   # a chapter name
            if book: yield ln, ph, book, chap, {PAGE2BOOK[n] for a, z, n in links if n in PAGE2BOOK}

_xxt = None
def xxt_shuowen():
    """the 說文 entries of the 小學堂 pages we have (the Wikisource 說文 lacks many head and rare characters)"""
    global _xxt
    if _xxt is None:
        import html
        _xxt = []
        for f in glob.glob(os.path.join(R, 'srcmat/web/xxt/yanbian-*.html')):
            t = html.unescape(re.sub(r'<[^>]+>', ' ', open(f, encoding='utf-8', errors='replace').read()))
            m = re.search(r'《說文》(.*?)(?:相關解說|字體)', re.sub(r'\s+', ' ', t))
            if m: _xxt.append(only(EDIT.sub('', m.group(1))))
    return _xxt

# phrases that look like quotations but are not (a formula applied by a modern author…): (file name, phrase)
NOTQUOTE = {('Changing lines.pt-br.md', '遇剝之比'),        # 李學勤's reading of a bronze, in the 左傳's manner
            ('孚.pt-br.md', '鳥之孚卵皆如其期，不失信也。鳥袌恆以爪反覆其卵也'),   # 徐鍇's note, not the 說文
            ('Early quotations.pt-br.md', '何楷《古周易訂詁》'),
            ('Early quotations.pt-br.md', '范雎蔡澤傳'), ('History and customs.pt-br.md', '衞康叔世家')}  # chapter names

def check(ph, book, chap, others=()):
    ps = pieces(ph)
    if not ps: return 'SKIP', ''
    if not os.path.isdir(os.path.join(u.T, book)): return 'NOTEXT', ''
    for norm in (False, True):
        hits = found(ps, book, norm)
        if hits:
            ok = [l for l, h in hits if chap_ok(chap, l, h, book)]
            if ok:
                if not norm: return 'OK', ok[0]
                t = next(t for l, h, t in units(book) if l == ok[0]); tn = t.translate(NORM); d = []
                for p in ps:
                    i = tn.find(p.translate(NORM))
                    d += [f'{a}/{b}' for a, b in zip(p, t[i:i + len(p)]) if a != b and f'{a}/{b}' not in d]
                return 'VARIANT', f'{ok[0]}; page/text: {" ".join(d)}'
            return 'CHAPTER', '; '.join(l for l, h in hits[:5])
    if book == '說文解字':
        for t in xxt_shuowen():
            if all(p.translate(NORM) in t.translate(NORM) for p in ps): return 'OK', 'in the 小學堂 說文'
    if book in COMM and found(ps, COMM[book], True): return 'COMMENTARY', COMM[book]
    for b in sorted(others):     # a passage given "via [[A]] e [[B]]": found in another source linked on the same line
        if b != book and os.path.isdir(os.path.join(u.T, b)) and found(ps, b, True): return 'OK', 'in ' + b
    for b in sorted(os.listdir(u.T)):
        if b != book and os.path.isdir(os.path.join(u.T, b)) and found(ps, b, True):
            return 'OTHERBOOK', b + ': ' + '; '.join(l for l, h in found(ps, b, True)[:3])
    n, lab, w = closest(ps, book)
    return 'NOTFOUND', f'closest ({n}/{len(max(ps, key=len))}) in {lab}: {w}'

def main():
    a = sys.argv[1:]
    verbose = '-v' in a
    files = [x for x in a if x != '-v']
    if not files:
        for d in ('chinese', 'yijing/context', 'tradition', 'history', 'studies'):
            files += sorted(glob.glob(os.path.join(R, 'content', d, '*.pt-br.md')))
    rows, cnt = [], {}
    for f in files:
        for ln, ph, book, chap, others in quotes(f):
            if any(os.path.basename(f) == a and only(b) == only(ph) for a, b in NOTQUOTE): continue
            st, info = check(ph, book, chap, others)
            cnt[st] = cnt.get(st, 0) + 1
            rows.append((os.path.relpath(f, R), ln, st, book, chap or '', ph, info))
            if st != 'OK' and (verbose or st not in ('VARIANT',)):
                print(f'{st}\t{os.path.relpath(f, R)}:{ln}\t{book} {chap or ""}\t{ph}\t{info}')
    with open(os.path.join(R, 'research/quotes/quotecheck.tsv'), 'w') as o:
        o.write('file\tline\tstatus\tbook\tchapter\tquote\tinfo\n')
        for r in rows: o.write('\t'.join(map(str, r)) + '\n')
    print('counts:', ' '.join(f'{k} {v}' for k, v in sorted(cnt.items())))

if __name__ == '__main__':
    main()

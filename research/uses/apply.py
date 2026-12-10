#!/usr/bin/env python3
"""Write the curated text examples (research/uses/curated.md) into the character pages.

usage: apply.py --check [C...]   verify every quoted phrase in the named book and chapter
       apply.py [C...]           write the "Nos textos antigos" block into content/chinese/C.pt-br.md
                                 and into the template research/charmanual/C.md

curated.md: one "## C" section per character; lines starting with "a:", "b:", "c:", "d:" are the
periods of research/texts/periods.yaml, "o:" is "Outros usos", other lines are written as they are
(indented as sub-bullets). A quotation is written {PHRASE @BOOK CHAPTER}: BOOK is an abbreviation
from ABBR (or the book's name), CHAPTER must start the chapter label that ancientuses.py gives
(e.g. 周頌 執競, 昭公 7, 梁惠王上, 卷79). It is rendered "PHRASE ([[Page]], CHAPTER)".
On the page, the block replaces everything from the line "* Nos clássicos:" (or an older
"* Nos textos antigos" block) to the end of the "Usos antigos" section; in the template it
replaces the same lines, keeping @TEXTS@ (the counts line, now per period) at the end.
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import ancientuses as u
R = u.R
ABBR = {'詩': '詩經', '書': '尚書', '左': '春秋左氏傳', '國': '國語', '論': '論語', '孟': '孟子', '墨': '墨子', '莊': '莊子',
        '荀': '荀子', '韓': '韓非子', '管': '管子', '呂': '呂氏春秋', '禮': '禮記', '周禮': '周禮', '儀': '儀禮', '公羊': '春秋公羊傳',
        '穀': '春秋穀梁傳', '策': '戰國策', '晏': '晏子春秋', '淮': '淮南子', '史': '史記', '漢': '漢書', '說苑': '說苑', '新序': '新序',
        '外傳': '韓詩外傳', '繁露': '春秋繁露', '鹽': '鹽鐵論', '白': '白虎通', '衡': '論衡', '法': '法言', '潛': '潛夫論',
        '後漢': '後漢書', '家語': '孔子家語', '列': '列子'}
HEAD = '* Nos textos antigos (o mais antigo primeiro; as épocas são aproximadas):'
# Quotations that write the character another way, on purpose (the page says how the text writes it):
# the check accepts these characters for C. 妄: the 史記 writes the name 无妄 as 毋望; 巳: the 大誥 writes
# the exclamation 已 (the bronzes do not tell 巳 and 已 apart). 顛: the 論語 of Wikisource writes 顚.
WRITTEN_AS = {'妄': '望', '巳': '已', '顛': '顚'}
Q = re.compile(r'\{([^{}@]+?)\s*@(\S+)\s+([^{}]+?)\}')

def strip(s): s = re.sub(r'〈[^〉]*〉', '', s); return re.sub(r'[^㐀-鿿\U00020000-\U0003ffff]', '', s)

def sections():
    t = open(os.path.join(R, 'research/uses/curated.md')).read()
    out = {}
    for m in re.finditer(r'^## (\S+)\n(.*?)(?=^## |\Z)', t, re.M | re.S):
        out[m.group(1)] = [l for l in m.group(2).strip('\n').split('\n') if l.strip() and not l.startswith('<!--')]
    return out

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

def render(c, lines):
    if all(l.startswith('* ') for l in lines): return Q.sub(lambda m: f'{m.group(1)} ([[{u.page(ABBR.get(m.group(2), m.group(2)))}]], {m.group(3).strip()})', '\n'.join(lines))
    out = [HEAD]
    for l in lines:
        m = re.match(r'([abcdo]):\s*(.*)', l)
        if m:
            k, body = m.groups()
            lab = 'Outros usos' if k == 'o' else f"{u.PER[k]['name']} ({u.PER[k]['dates']})"
            out.append(f'    * **{lab}:** {body}')
        else:
            out.append('    ' + l if not l.startswith('    ') else '        ' + l.strip())
    s = '\n'.join(out)
    def rq(m):
        ph, bk, ch = m.groups(); b = ABBR.get(bk, bk)
        return f'{ph} ([[{u.page(b)}]], {ch.strip()})'
    return Q.sub(rq, s)

def check(cs):
    secs = sections(); bad = 0
    for c in cs or secs:
        for l in secs.get(c, []):
            k = l[0] if re.match(r'[abcd]:', l) else None
            for m in Q.finditer(l):
                ph, bk, ch = m.groups(); b = ABBR.get(bk, bk)
                if b not in u.CFG['books']: print(c, 'UNKNOWN BOOK', bk); bad += 1; continue
                if c not in ph and not c.startswith('_') and not any(x in ph for x in WRITTEN_AS.get(c, '')): print(c, 'char not in phrase:', ph)
                ok, hits = find(ph, b, ch)
                if not ok:
                    bad += 1; print(c, 'NOT FOUND' if not hits else 'OTHER CHAPTER', ph, '@', b, ch, hits[:4])
                elif k and k not in {per for lab, per in ok}:
                    bad += 1; print(c, 'PERIOD', k, '!=', {per for lab, per in ok}, ph, '@', b, ch)
    print('problems:', bad)

def section_span(t):
    a = t.find('### Usos antigos')
    if a < 0: return None
    e = t.find('\n###', a + 5)
    e2 = t.find('\n## ', a + 5)
    e = min(x for x in (e, e2, len(t)) if x >= 0)
    return a, e

def apply(cs):
    secs = sections()
    for c in cs or secs:
        block = render(c, secs[c])
        for path, counts in ((os.path.join(R, 'content/chinese', c + '.pt-br.md'), u.counts_line(c)),
                             (os.path.join(R, 'research/charmanual', c + '.md'), '@TEXTS@')):
            if not os.path.exists(path): print('missing', path); continue
            t = open(path).read()
            a, e = section_span(t)
            sec = t[a:e]
            i = sec.find('\n* Nos clássicos:')
            if i < 0: i = sec.find('\n' + HEAD)
            if i < 0: i = sec.find('\n* Não aparece nos clássicos baixados')
            if i < 0: i = sec.find('\n* Nos clássicos baixados')
            if i < 0: print('no anchor in', path); continue
            new = sec[:i + 1] + block + '\n' + (counts + '\n' if counts else '')
            t = t[:a] + new + '\n' + t[e:].lstrip('\n')
            open(path, 'w').write(t)
        print('wrote', c)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--check': check(a[1:])
    else: apply(a)

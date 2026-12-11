#!/usr/bin/env python3
"""Indirect echoes of the Zhouyi lines in the early texts.

For every line (and judgement) of the received text, find the phrases of 3+ characters that
also occur in research/texts, keep the rare ones, and drop the explicit quotations (易曰,
易稱, 周易有之, the 左傳 consultations 遇X之Y…, already in yiyue.tsv / on the Citações page).

usage: echoes.py            writes echoes.tsv beside this script (best first)
       echoes.py -n 80      also prints the best N

echoes.tsv columns: score, line, phrase, matched length, places in the corpus, period, book,
chapter, context. Score = length of the shared phrase minus log2 of the number of places it
occurs; formulaic phrases (无咎, 利貞, 君子, 利涉大川…) are removed from the line first, and a
3-character phrase needs two characters that are not grammar words.
The hits are only candidates: each must be read (most are coincidences). echoes_images.py
searches a list of short images (亢龍, 括囊, 牽羊…) the same way. The echoes kept are on the page
"Early quotations" (Citações antigas do Zhouyi), section "Ecos indiretos".
"""
import os, re, sys, glob, math, collections, yaml
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(R, 'research', 'tools'))
import ancientuses as u

FORMULAS = sorted('''无咎 無咎 利貞 貞吉 貞凶 貞厲 貞吝 君子 小人 大人 有孚 悔亡 无悔 元吉 終吉 利見大人
利涉大川 不利涉大川 无不利 无攸利 利有攸往 不利有攸往 勿用 往吝 元亨 小亨 光亨 吉 凶 亨 厲 吝 悔
可貞 不可貞 安貞 居貞 有慶 有喜 有終 无終 征凶 征吉 利用 有咎 何咎 匪咎 无譽 有言'''.split(), key=len, reverse=True)
GRAM = set('之其而以也於于者不有無无為爲所則乃此是曰矣乎哉焉與亦或若如可得自至往來大小一二三四五六七八九十人子')
NORM = str.maketrans({'无': '無', '於': '于', '爲': '為', '羣': '群', '係': '繫', '旡': '既'})
EXPLICIT = re.compile(r'易傳|易經|經稱|易曰|易稱|易云|易之|易有|易著|易言|周易|《易》|易》|筮|遇\S{1,3}之\S|卦|爻|繇')
LATE_NOTE = re.compile(r'集解|索隱|正義|注曰|師古曰|李賢')

def zhouyi_lines():
    out = {}
    for f in glob.glob(os.path.join(R, 'content/yijing/hex/Hex*.md')):
        k = os.path.basename(f)[:-3]
        if not re.fullmatch(r'Hex\d\d(L\d|_ALL)?', k): continue
        s = open(f).read()
        d = yaml.safe_load(s.split('---')[1] if s.startswith('---') else s) or {}
        t = ((d.get('zhouyi') or {}).get('sources') or {}).get('re')
        if t: out[k] = re.sub(r'^\s*([初上][六九]|[六九][二三四五]|用[六九])\s*[：，]', '', str(t).strip())
    return out

def segments(t):
    t = t.translate(NORM)
    for f in FORMULAS: t = t.replace(f.translate(NORM), '|')
    return [s for s in re.split(r'[^㐀-鿿\U00020000-\U0003ffff]+', t) if len(s) >= 3]

def main():
    n_print = int(sys.argv[sys.argv.index('-n') + 1]) if '-n' in sys.argv else 0
    units = [(per, b, lab, t.translate(NORM)) for per, unc, b, lab, t in u.load()]
    lines = zhouyi_lines()
    # all candidate n-grams (3..10) of the lines
    grams = collections.defaultdict(set)
    for k, t in lines.items():
        for s in segments(t):
            for n in range(3, min(10, len(s)) + 1):
                for i in range(len(s) - n + 1): grams[s[i:i + n]].add(k)
    # corpus places of each n-gram (one per unit and position)
    found = collections.defaultdict(list)
    tri = {g[:3] for g in grams}
    for ui, (per, b, lab, t) in enumerate(units):
        for i in range(len(t) - 2):
            if t[i:i + 3] not in tri: continue
            for n in range(3, 11):
                g = t[i:i + n]
                if len(g) < n: break
                if g in grams: found[g].append((ui, i))
    # n-grams that also occur in other lines of the Zhouyi are formulas of the text itself
    rows = {}
    for g, places in found.items():
        L = len(g)
        if L == 3 and sum(ch not in GRAM for ch in g) < 2: continue
        if L == 3 and len(places) > 6 or len(places) > 15: continue
        if len(grams[g]) > 2: continue
        score = L - math.log2(len(places))
        for ui, pos in places:
            per, b, lab, t = units[ui]
            before = t[max(0, pos - 150):pos]
            sa = max(t.rfind(x, 0, pos) for x in '．。；！？\n') + 1
            se = min([t.find(x, pos + L) for x in '．。；！？\n' if t.find(x, pos + L) >= 0] or [len(t)])
            sent = t[sa:se + 1]
            if EXPLICIT.search(before) or EXPLICIT.search(sent) or LATE_NOTE.search(t[max(0, pos - 80):pos + L]): continue
            ctx = t[max(0, pos - 40):pos + L + 30].replace('\n', ' ')
            for k in sorted(grams[g]):
                key = (k, ui, pos)
                # keep the longest phrase at a place (a longer match contains the shorter ones)
                old = rows.get(key)
                if old and old[2] >= L: continue
                rows[key] = (score, k, L, g, len(places), per, b, lab, ctx)
    # drop shorter phrases covered by a longer one of the same line in the same unit
    byunit = collections.defaultdict(list)
    for (k, ui, pos), r in rows.items(): byunit[(k, ui)].append((pos, r))
    best = {}
    for (k, ui), lst in byunit.items():
        for pos, r in lst:
            if not any(r2[2] > r[2] and p <= pos and pos + r[2] <= p + r2[2] for p, r2 in lst):
                best[(k, ui, pos)] = r
    out = sorted(best.values(), key=lambda r: (-r[0], r[1]))
    with open(os.path.join(HERE, 'echoes.tsv'), 'w') as f:
        f.write('score\tline\tphrase\tlen\tplaces\tperiod\tbook\tchapter\tcontext\n')
        for sc, k, L, g, np_, per, b, lab, ctx in out:
            f.write(f'{sc:.2f}\t{k}\t{g}\t{L}\t{np_}\t{per}\t{b}\t{lab}\t{ctx}\n')
    print(len(out), 'candidates written to echoes.tsv')
    for sc, k, L, g, np_, per, b, lab, ctx in out[:n_print]:
        print(f'{sc:5.2f} {k:8} {g:10} {per} {b} {lab} | {ctx}')

if __name__ == '__main__':
    main()

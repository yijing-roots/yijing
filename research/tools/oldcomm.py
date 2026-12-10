#!/usr/bin/env python3
"""The oldest commentaries on a hexagram, line by line, to write the "Comentários antigos"
sections of the context pages.
usage: oldcomm.py NN [--full]
  For the judgement and each line (and 用九/用六): the 周易集解 (李鼎祚: 子夏傳, 馬融, 鄭玄,
  荀爽, 虞翻, 干寶…), the 周易正義 (王弼's notes in （ ）; 孔穎達's 疏 shortened to its first
  sentences and the sentences that quote someone, unless --full), and the 經典釋文 周易音義
  entries of the hexagram (陸德明).
  Reads research/texts/周易集解, 周易正義, 經典釋文 (wsget.py). The Wikisource 集解 has
  conversion slips (幹寶 = 干寶, 雲 = 云, 兇 = 凶, 於 for 于): check before quoting."""
import sys, os, re, glob
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
T = os.path.join(R, 'texts')
A = sys.argv[1:]
FULL = '--full' in A
N = int([a for a in A if not a.startswith('--')][0])
def hexname(n):
    t = open(os.path.join(R, '..', 'content/yijing/hex/Hex%02d.md' % n)).read()
    return re.search(r'^name:\n  sources:\n    re: (\S+)', t, re.M).group(1)
ALT = {'无妄': ['無妄', '无妄'], '恆': ['恒', '恆'], '既濟': ['既濟', '旣濟'], '兌': ['兌', '兊'],
       '遯': ['遯', '遁'], '剝': ['剝', '剥'], '未濟': ['未濟'], '噬嗑': ['噬嗑'], '大過': ['大過'], '頤': ['頤']}
def alts(n): return ALT.get(n, [n])
LINE = re.compile(r'^(初[六九]|[六九][二三四五]|上[六九]|用[六九])[：:，,]')
CAP = 9999 if FULL else 300

def jijie(name):
    for f in sorted(glob.glob(os.path.join(T, '周易集解', '*.txt'))):
        ps = [p.strip() for p in open(f).read().split('\n') if p.strip()]
        for i, p in enumerate(ps):
            if re.match(r'^\(.{1,3}[下上].{1,3}上\)。(%s)' % '|'.join(alts(name)), p) or \
               (name == '乾' and p.startswith('(乾下乾上)')):
                out = []
                for q in ps[i:]:
                    if out and re.match(r'^\(.{1,3}[下上].{1,3}上\)', q): break
                    if out and name in ('乾', '坤') and q.startswith('《文言》'): break
                    out.append(q)
                return out
    return []

def split(ps):
    """[(label, [paragraphs])]: the judgement first, then each line."""
    secs = [('卦辭', [])]
    skip = False
    for p in ps:
        m = LINE.match(p)
        if m: secs.append((m.group(1), [])); skip = False
        elif re.match(r'^(《彖》|彖曰|《象》|象曰|\[疏\]「?彖|\[疏\]「?象)', p) and not FULL: skip = True
        if not skip: secs[-1][1].append(p)
    return secs

def zhengyi(name):
    fs = [f for f in glob.glob(os.path.join(T, '周易正義', '0*.txt'))
          if re.sub(r'^\d+', '', os.path.basename(f))[:-4] in alts(name)]
    if not fs: return []
    ps = [p.strip() for p in open(fs[0]).read().split('\n') if p.strip()]
    if name == '乾':
        # the 文言 repeats the lines: stop there
        for i, p in enumerate(ps):
            if p.startswith('《文言》') or p.startswith('文言曰'): ps = ps[:i]; break
    if name == '坤':
        for i, p in enumerate(ps):
            if p.startswith('文言曰') or p.startswith('《文言》'): ps = ps[:i]; break
    return ps

WHO = re.compile(r'(鄭|馬融|馬云|荀|虞|王肅|子夏|褚|周氏|莊氏|張氏|何氏|說文|爾雅|古者|即今|俗)')
def shu(p):
    if FULL: return p
    body = p
    ss = re.split(r'(?<=[。；])', body)
    keep = [s for s in ss if WHO.search(s)]
    t = ''.join(keep)
    return t[:CAP] + ('…' if len(t) > CAP else '')

def shiwen(name, nxt):
    t = open(os.path.join(T, '經典釋文', '卷第二.txt')).read()
    t = re.sub(r'\s+', '', t)
    starts = []
    pos = 0
    for k in range(1, 65):
        nm = hexname(k)
        best = None
        for a in alts(nm) + ([nm[-1]] if len(nm) > 1 else []):
            for m in re.finditer(re.escape(a) + '〈', t[pos:]):
                w = t[pos + m.end():pos + m.end() + 300].split('〉')
                if k == 1 or re.search('宫|純卦', '〉'.join(w[:2])):
                    j = pos + m.start()
                    if best is None or j < best: best = j
                    break
            if best is not None: break
        if best is None: best = pos
        starts.append(best); pos = best + 1
    a = starts[N - 1]; b = starts[N] if N < 64 else a + 2500
    seg = t[a:b]
    if FULL: return seg
    def f(m):
        n = re.sub(r'.{1,2}反|音.|如字|[下注卦內内末並并皆]+同|餘放此|下及注同', '', m.group(2))
        return m.group(0) if n.strip() else m.group(1)
    return re.sub(r'([^〈〉]*)〈([^〉]*)〉', f, seg)

name = hexname(N)
print('#### Hex%02d %s' % (N, name))
jj = dict(split(jijie(name)))
zy = dict(split(zhengyi(name)))
labels = list(dict.fromkeys(list(zy.keys()) + list(jj.keys())))
for lab in labels:
    print('\n======== %s' % lab)
    print('-- 集解')
    for p in jj.get(lab, []):
        print('  ' + (p[:CAP] + '…' if len(p) > CAP else p))
    print('-- 正義')
    for p in zy.get(lab, []):
        m = re.match(r'^:?[\[【]疏[\]】]', p)
        if m:
            t = shu(p[m.end():])
            if t: print('  [疏] ' + t)
        else: print('  ' + p)
print('\n======== 釋文')
print(shiwen(name, None))

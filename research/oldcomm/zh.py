#!/usr/bin/env python3
"""The Chinese passages of the "Comentários antigos" bullets of the context pages (content/yijing/context/
HexNNLk+.pt-br.md; until 2026-12-12 they were written from drafts, research/oldcomm/HexNN.md, by apply.py:
both are in research/tools/old/oldcomm now, and this reads and writes the pages themselves).
Each commentator's segment is written `HEAD: 原文…… — resumo`: the commentator's own words,
exactly as in our copy (the relevant sentences only, …… for cuts), then the summary.
usage:
  zh.py --show NN        the draft's bullets of hexagram NN, numbered, with the sources
                         (集解 notes, 王弼's notes, 疏 sentences that quote someone, 釋文)
  zh.py --put FILE...    insert passages into the pages. FILE has blocks "@HexNNLk" and lines
                         "KEY<TAB>PASSAGE[<TAB>-PREFIX]": KEY is a name (the first segment
                         headed **NAME** (…): , or a bullet starting **NAME**: , that has no
                         passage yet; NAME#2 = the second), 釋文 for [[Jingdian Shiwen]]: , or
                         a bullet number (n, or n.k for its k-th head). -PREFIX: text removed
                         from the start of the summary (a Chinese quote now redundant).
                         Every passage is checked first; nothing is written if one fails.
  zh.py --check [NN...]  check every passage of the pages against the sources; list the
                         segments still without a passage.
A passage is checked piece by piece (split on ……): the pieces must be found, in order, in
the hexagram's (in one paragraph, or each piece in some paragraph) 集解 / 周易正義 (full 疏) / 經典釋文 (as oldcomm.py --full
prints them), or else in one paragraph of any book of research/texts (reported as OTHER)."""
import sys, os, re, glob, subprocess
D = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(D, '..')
TOOL = os.path.join(R, 'tools', 'oldcomm.py')
CJK = r'㐀-鿿豈-﫿\U00020000-\U0003ffff'
HEADRE = re.compile(r'(\*\*[^*\n]+\*\*(?:(?:, | e )\*\*[^*\n]+\*\*)*(?: \([^()\n]*(?:\([^()\n]*\)[^()\n]*)*\))?|\[\[Jingdian Shiwen\]\]): ')
PASS = re.compile(r'([%s，。、；：「」『』？！〈〉（）《》·…＝・\[\]　]+?) — ' % CJK)

_corp = {}
def corpus(n):
    if n not in _corp:
        out = subprocess.run([sys.executable, TOOL, str(n), '--full'], capture_output=True, text=True).stdout
        _corp[n] = [l.strip() for l in out.split('\n') if l.strip()]
    return _corp[n]
_all = None
def allparas():
    global _all
    if _all is None:
        _all = []
        for f in glob.glob(os.path.join(R, 'texts', '**', '*.txt'), recursive=True):
            for p in open(f).read().split('\n'):
                if p.strip(): _all.append((os.path.relpath(f, os.path.join(R, 'texts')), p))
    return _all
def inorder(pieces, para):
    i = 0
    for p in pieces:
        j = para.find(p, i)
        if j < 0: return False
        i = j + len(p)
    return True
def verify(n, passage):
    pieces = [p for p in passage.split('……') if p]
    if not pieces: return 'EMPTY'
    for p in corpus(n):
        if inorder(pieces, p): return 'OK'
    if all(any(x in q for q in corpus(n)) for x in pieces): return 'OK'
    for f, p in allparas():
        if inorder(pieces, p): return 'OTHER ' + f
    bad = [p for p in pieces if not any(p in q for q in corpus(n))]
    return 'NOTFOUND ' + ' | '.join(bad or ['(order)'])

CTX = os.path.join(R, '..', 'content', 'yijing', 'context')
SEC = '## Comentários antigos\n'
def _pages(n):
    """the context pages of hexagram N that have the section, in the order judgement, lines, 用九/用六"""
    out = []
    for h in ['Hex%02d' % n] + ['Hex%02dL%d' % (n, k) for k in range(1, 7)] + ['Hex%02d_ALL' % n]:
        p = os.path.join(CTX, h + '+.pt-br.md')
        if os.path.exists(p) and SEC in open(p).read(): out.append((h, p))
    return out
def _span(t):
    a = t.index(SEC) + len(SEC); e = t.find('\n## ', a)
    return a, (len(t) if e < 0 else e + 1)
def blocks(n):
    """(None, [(page, the bullets of its section)])"""
    bl = []
    for h, p in _pages(n):
        t = open(p).read(); a, e = _span(t); bl.append((h, t[a:e]))
    return None, bl
def write(n, pre, bl):
    for h, b in bl:
        p = os.path.join(CTX, h + '+.pt-br.md'); t = open(p).read(); a, e = _span(t)
        if t[a:e] != b: open(p, 'w').write(t[:a] + b + t[e:])
def heads(line):
    """the segment heads of a bullet line: [(start, end_of_head)]"""
    out = []
    for m in HEADRE.finditer(line):
        h = m.group(1)
        if m.start() == 2 or '(' in h or h.startswith('[['): out.append((m.start(), m.end()))
    return out
def has_passage(line, end):
    return bool(PASS.match(line, end))

def show(n):
    _, bl = blocks(n)
    out = subprocess.run([sys.executable, TOOL, str(n)], capture_output=True, text=True).stdout
    secs = re.split(r'\n======== ', out)
    labs = [s.partition('\n')[0] for s in secs[1:]]
    body = {s.partition('\n')[0]: s.partition('\n')[2] for s in secs[1:]}
    lines = [l for l in labs if l not in ('卦辭', '釋文')]
    for h, b in bl:
        m = re.match(r'Hex\d+(L(\d)|_ALL)?$', h)
        lab = '卦辭' if not m.group(1) else (lines[int(m.group(2)) - 1] if m.group(2) else lines[-1])
        print('@' + h)
        for i, l in enumerate([l for l in b.split('\n') if l.startswith('* ')], 1):
            print('%d. %s' % (i, l[2:]))
        names = set(re.findall(r'\*\*([^*]+)\*\*', b)) | ({'李鼎祚'} if '李鼎祚' in b else set())
        if '干寶' in names: names.add('幹寶')
        keep = []
        for p in body.get(lab, '').split('\n'):
            q = p.strip()
            if not q or q.startswith('--'): continue
            m = re.match(r'^《?([^《》曰：]{1,4})》?曰[：，]', q)
            if m: ok = m.group(1) in names
            elif q.startswith('案') or q.startswith('[案]'): ok = '李鼎祚' in names
            elif q.startswith('[疏]'): ok = bool(names - {'王弼', '虞翻', '荀爽', '干寶', '幹寶', '九家易', '侯果', '崔覲', '何妥', '李鼎祚', '翟玄', '宋衷', '盧氏', '姚信'})
            elif '（' in q: ok = '王弼' in names; q = '王弼注：' + '｜'.join(re.findall(r'（([^（）]*)）', q))
            else: ok = False
            if ok: keep.append('  ' + q)
        print('\n'.join(keep))
        print()
    full = subprocess.run([sys.executable, TOOL, str(n), '--full'], capture_output=True, text=True).stdout
    print('======== 釋文 (full)\n' + full.split('======== 釋文')[-1].strip())

def find_anchor(lines, key):
    """(line index, head end) for KEY"""
    if re.match(r'^\d+(\.\d+)?$', key):
        a, _, k = key.partition('.')
        bi = [i for i, l in enumerate(lines) if l.startswith('* ')][int(a) - 1]
        return bi, heads(lines[bi])[int(k or 1) - 1][1]
    name, _, nth = key.partition('#')
    nth = int(nth or 1)
    c = 0
    for i, l in enumerate(lines):
        if not l.startswith('* '): continue
        for s, e in heads(l):
            h = l[s:e]
            ok = h.startswith('[[Jingdian Shiwen]]') if name == '釋文' else \
                re.match(r'\*\*%s\*\*' % re.escape(name), h) is not None
            if ok and not has_passage(l, e):
                c += 1
                if c == nth: return i, e
    raise KeyError(key)

def put(files):
    todo = {}
    for f in files:
        cur = None
        for l in open(f).read().split('\n'):
            if l.startswith('@'): cur = l[1:].strip(); continue
            if not l.strip() or l.startswith('#'): continue
            k, p, *x = l.split('\t')
            todo.setdefault(cur, []).append((k.strip(), p.strip(), x[0][1:] if x else ''))
    bad = 0
    for h, items in todo.items():
        n = int(re.match(r'Hex(\d+)', h).group(1))
        for k, p, _ in items:
            v = verify(n, p)
            if not v.startswith('OK'):
                print(h, k, v, p); bad += v.startswith('NOTFOUND') or v == 'EMPTY'
            if ' — ' in p or not PASS.match(p + ' — '): print(h, k, 'BAD CHARS', p); bad += 1
    if bad: print('nothing written'); return 1
    byfile = {}
    for h in todo: byfile.setdefault(int(re.match(r'Hex(\d+)', h).group(1)), []).append(h)
    for n, hs in byfile.items():
        pre, bl = blocks(n)
        bl = [list(x) for x in bl]
        for blk in bl:
            if blk[0] not in hs: continue
            lines = blk[1].split('\n')
            for k, p, pref in todo[blk[0]]:
                try: i, e = find_anchor(lines, k)
                except (KeyError, IndexError): print(blk[0], k, 'NO ANCHOR'); return 1
                rest = lines[i][e:]
                if pref:
                    if not rest.startswith(pref): print(blk[0], k, 'PREFIX NOT AT START:', pref); return 1
                    rest = rest[len(pref):].lstrip(' ,;:')
                lines[i] = lines[i][:e] + p + ' — ' + rest
            blk[1] = '\n'.join(lines)
        write(n, pre, [tuple(x) for x in bl])
    print('written', sum(len(v) for v in todo.values()))
    return 0

def check(ns):
    ok = miss = bad = other = 0
    for n in range(1, 65):
        if ns and n not in ns: continue
        for h, b in blocks(n)[1]:
            for l in b.split('\n'):
                if not l.startswith('* '): continue
                for s, e in heads(l):
                    m = PASS.match(l, e)
                    if not m:
                        miss += 1; print('NOPASSAGE', h, l[s:e][:60]); continue
                    v = verify(n, m.group(1))
                    if v == 'OK': ok += 1
                    elif v.startswith('OTHER'): other += 1; print(v, h, m.group(1)[:40])
                    else: bad += 1; print(v, h, m.group(1)[:60])
    print('ok %d, other book %d, not found %d, no passage %d' % (ok, other, bad, miss))
    return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--show': [show(int(x)) for x in a[1:]]
    elif a[0] == '--put': sys.exit(put(a[1:]))
    elif a[0] == '--check': sys.exit(check([int(x) for x in a[1:]]))

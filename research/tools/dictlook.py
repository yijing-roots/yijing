#!/usr/bin/env python3
"""dictlook.py C [C...]: the entries of C in the old dictionaries we have in research/texts, to write
the "O desenho" / "Outros dicionários antigos" bullets of a character page.

  說文 (from the 小學堂 cache, xxt.py), every 爾雅 line that has C (with its chapter), and the 釋名 entries
  that start with C or have it as a glossed word; plus a summary of the zi.tools forms (srcmat/.tmp/chars/C.zt,
  from zt.py) by kind and period, for the second reference of the forms.
Only proposals: read the lines before quoting them.
"""
import os, re, sys, glob, collections
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.dirname(__file__))

def clean(s):
    s = re.sub(r'-\{(?:[^{}|]*\|)?(.*?)\}-', r'\1', s)
    s = re.sub(r'\{\{[^{}]*\|([^{}|]*)\}\}', r'\1', s)
    s = re.sub(r'<[^>]+>', '', s); s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)
    return s.strip()

def erya(c):
    t = open(os.path.join(R, 'research/texts/爾雅/爾雅.txt')).read()
    chap = ''
    for l in t.split('\n'):
        m = re.match(r'==\s*(.*?)\s*==', l)
        if m: chap = m.group(1); continue
        l = clean(l)
        if c in l: yield chap, l

def shiming(c):
    for f in sorted(glob.glob(os.path.join(R, 'research/texts/釋名/*.txt'))):
        chap = ''
        for l in open(f).read().split('\n'):
            l = clean(l.lstrip('*'))
            if re.match(r'^\s*釋\S+第', l): chap = l.strip(); continue
            if l.startswith(c) or re.search(r"(^|[。；，：])" + re.escape(c) + "[，、]", l): yield os.path.basename(f)[:-4], chap, l[:200]

def zt_summary(c):
    f = os.path.join(R, 'srcmat/.tmp/chars', c + '.zt')
    if not os.path.exists(f): return 'no .zt (run zt.py %s > srcmat/.tmp/chars/%s.zt)' % (c, c)
    cnt = collections.Counter(); per = collections.defaultdict(list)
    for l in open(f):
        m = re.match(r'\s+(\S+)\s+(\S+)\s+(\S+)\s+(.*)', l)
        if m and m.group(3) == c:
            k = m.group(1); cnt[k] += 1; per[k].append(m.group(4).split('/')[-1].strip())
    return '; '.join(f'{k} {n} ({", ".join(sorted(set(per[k]))[:6])})' for k, n in cnt.items())

if __name__ == '__main__':
    import xxt
    for c in sys.argv[1:]:
        print('=====', c)
        try:
            t = xxt.page(c, 'yanbian')
            m = re.search(r'《說文》[^<]*', xxt.html.unescape(t))
            print('說文:', m.group(0) if m else '-')
        except Exception as e: print('說文: ?', e)
        for ch, l in erya(c): print('爾雅', ch, ':', l)
        for f, ch, l in shiming(c): print('釋名', f, ch, ':', l)
        print('zi.tools:', zt_summary(c))

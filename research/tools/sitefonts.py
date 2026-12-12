#!/usr/bin/env python3
"""sitefonts.py DIST: characters of the built site (text of the html, js, css) missing from the subset fonts
(DIST/assets/LXGW*.woff2, read with fc-query) or from the site font itself (drawn by the reader's fonts)."""
import os,sys,re,subprocess,collections,html,unicodedata
dist=sys.argv[1]
def charset(f):
    out=subprocess.run(['fc-query','--format=%{charset}',f],capture_output=True,text=True).stdout
    s=set()
    for part in out.split():
        if '-' in part: a,b=part.split('-'); s.update(range(int(a,16),int(b,16)+1))
        else: s.add(int(part,16))
    return s
reg=charset(os.path.join(dist,'assets/LXGWWenKaiMonoTC-Regular.woff2'))
med=charset(os.path.join(dist,'assets/LXGWWenKaiMonoTC-Medium.woff2'))
ttf=charset(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../content/assets/LXGWWenKaiMonoTC-Regular.ttf'))
def cjk(o):
    return (0x2E80<=o<=0x2FFF) or (0x3000<=o<=0x9FFF) or (0xF900<=o<=0xFAFF) or (0x20000<=o<=0x3FFFF) or (0xE000<=o<=0xF8FF) or (0xFF00<=o<=0xFFEF) or (0xFE00<=o<=0xFE0F) or (0xE0100<=o<=0xE01EF)
used=collections.defaultdict(set)
tagre=re.compile(r'<[^>]*>',re.S)
for dp,dn,fn in os.walk(dist):
    for f in fn:
        p=os.path.join(dp,f)
        if f.endswith('.html'):
            t=open(p,encoding='utf8').read()
            t=re.sub(r'<script.*?</script>','',t,flags=re.S); t=re.sub(r'<head>.*?</head>','',t,flags=re.S); t=re.sub(r'<span class="hidden-text">.*?</span>','',t)
            t=re.sub(r'<style.*?</style>','',t,flags=re.S)
            text=html.unescape(tagre.sub(' ',t))
        elif f.endswith('.js') or f.endswith('.css'):
            text=open(p,encoding='utf8').read()
        else: continue
        for ch in set(text):
            if cjk(ord(ch)): used[ch].add(os.path.relpath(p,dist))
print('reg',len(reg),'med',len(med),'ttf',len(ttf),'used',len(used))
miss_sub=[c for c in used if ord(c) in ttf and ord(c) not in reg]
miss_ttf=[c for c in used if ord(c) not in ttf]
print('== in the ttf but not in the subset (Regular):',len(miss_sub))
for c in sorted(miss_sub): print(f' U+{ord(c):X} {c}', len(used[c]), sorted(used[c])[:4])
print('== used but not in the ttf at all:',len(miss_ttf))
for c in sorted(miss_ttf): print(f' U+{ord(c):X} {c} {unicodedata.name(c,"?")}', len(used[c]), sorted(used[c])[:4])
mm=[c for c in used if ord(c) in reg and ord(c) not in med]
print('== in Regular subset not in Medium:',len(mm), ''.join(sorted(mm))[:200])

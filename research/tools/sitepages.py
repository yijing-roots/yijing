#!/usr/bin/env python3
"""sitepages.py DIST: pages whose body is (almost) empty, links rendered as broken, images and links that do not exist in DIST."""
import os,re,html,urllib.parse,collections,sys
dist=sys.argv[1]
empty=[];broken=collections.Counter();brokenpages=collections.defaultdict(set);missimg=collections.defaultdict(set);deadhref=collections.defaultdict(set)
for dp,dn,fn in os.walk(dist):
    for f in fn:
        if not f.endswith('.html'): continue
        p=os.path.join(dp,f); rel=os.path.relpath(p,dist)
        t=open(p,encoding='utf8').read()
        m=re.search(r'<main.*?</main>',t,re.S)
        if m:
            body=m.group(0)
            b=re.sub(r'<header.*?</header>','',body,flags=re.S)
            b=re.sub(r'<h1.*?</h1>','',b,flags=re.S)
            txt=html.unescape(re.sub(r'<[^>]+>','',b)).strip()
            if len(txt)<15 and '<img' not in b: empty.append((rel,txt))
        for x in re.findall(r'<a class="broken">(.*?)</a>',t): broken[x]+=1; brokenpages[x].add(rel)
        for src in re.findall(r'<img[^>]*src="([^"]+)"',t):
            if src.startswith('http'): continue
            q=urllib.parse.unquote(src.split('#')[0])
            path=os.path.join(dist,q.lstrip('/')) if q.startswith('/') else os.path.join(dp,q)
            if not os.path.exists(path): missimg[q].add(rel)
        for href in re.findall(r'<a [^>]*href="([^"#]+)',t):
            if href.startswith(('http','mailto','javascript')): continue
            q=urllib.parse.unquote(href)
            path=os.path.join(dist,q.lstrip('/')) if q.startswith('/') else os.path.join(dp,q)
            if os.path.isdir(path): path=os.path.join(path,'index.html')
            if not os.path.exists(path): deadhref[q].add(rel)
print('EMPTY',len(empty))
for e in sorted(empty): print('  ',e)
print('BROKEN',len(broken))
for k,v in broken.most_common(): print('  ',v,k,sorted(brokenpages[k])[:3])
print('MISSIMG',len(missimg))
for k,v in missimg.items(): print('  ',k,sorted(v)[:3])
print('DEADHREF',len(deadhref))
for k,v in list(deadhref.items())[:60]: print('  ',k,sorted(v)[:3])

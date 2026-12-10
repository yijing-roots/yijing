import sys,re
F=['/src/compartilhado/iching/srcmat/web/babelstone/IDS-2025.TXT','/src/compartilhado/iching/srcmat/web/babelstone/IDS.TXT','/src/compartilhado/iching/srcmat/ids.txt']
seen={}
for f in F:
    for l in open(f,encoding='utf-8',errors='ignore'):
        if l.startswith('#') or '\t' not in l: continue
        p=l.rstrip('\n').split('\t')
        if len(p)<3: continue
        ch=p[1]; seen.setdefault(ch,set()).update(re.sub(r'\[.*?\]|\^|\$\(.*?\)','',x) for x in p[2:])
for q in sys.argv[1:]:
    if q.startswith('='):
        print(q, [c for c,s in seen.items() if q[1:] in s]); continue
    parts=q.split('+')
    hits=[(c,sorted(s)[0]) for c,s in seen.items() if any(all(pp in x for pp in parts) for x in s)]
    print(q, ' '.join(f'{c}({i})' for c,i in hits[:40]), len(hits))

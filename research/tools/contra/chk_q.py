import re,glob,os,collections
CJ=r'㐀-鿿\U00020000-\U0003ffff'
NORM=str.maketrans('爲眞户黄絶吕説内兑衆旣靑敎卽緖鄕强羣','為真戶黃絕呂說內兌眾既青教即緒鄉強群')
segs=collections.defaultdict(set)
files=[f for f in glob.glob('content/**/*.pt-br.md',recursive=True)]
for f in files:
    t=open(f).read()
    t=re.sub(r'\[\[[^\]]*\]\]','',t)
    for m in re.finditer('['+CJ+']{6,}',t):
        s=m.group(0).translate(NORM)
        segs[s].add(f.replace('content/',''))
keys=list(segs)
idx=collections.defaultdict(list)
for s in keys:
    for i in range(len(s)):
        idx[(len(s),s[:i]+'_'+s[i+1:])].append(s)
seen=set();out=[]
for k,v in idx.items():
    v=sorted(set(v))
    if len(v)>1 and tuple(v) not in seen:
        seen.add(tuple(v)); out.append(v)
out.sort()
for v in out:
    print(' / '.join(f"{s}[{len(segs[s])}:{sorted(segs[s])[0]}]" for s in v))
print(len(out))

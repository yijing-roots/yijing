import re,glob,os,yaml,sys,json
HEX={}
def clean(v):
    v=re.sub(r'\[\[([^\]|]+?)(-mw|-sh|-fu|-dh|-xp|-tsi)?\]\]',lambda m:m.group(1),str(v))
    return re.sub(r'[：，。；、！？「」『』\s　]','',v)
for f in sorted(glob.glob('content/yijing/hex/Hex*.md')):
    y=yaml.safe_load(open(f).read().split('---')[1]); n=os.path.basename(f)[:-3]
    d={}
    for sec in ('name','zhouyi'):
        s=(y.get(sec) or {}).get('sources') or {}
        for k,v in s.items(): d[(sec,k)]=clean(v)
    HEX[n]=d
json.dump({n:{a+'.'+b:v for (a,b),v in d.items()} for n,d in HEX.items()},open('srcmat/.tmp/contra/hex.json','w'),ensure_ascii=False)
SRC={'Mawangdui':'mw','Xangai':'sh','Fuyang':'fu','Dunhuang':'dh','Xiping':'xp'}
allv={k:''.join('|'+v for n,d in HEX.items() for (sec,kk),v in d.items() if kk==k) for k in SRC.values()}
CJK=r'[㐀-鿿\U00020000-\U0003ffff⿰-⿿-□＝乚]+'
out=[]
for f in sorted(glob.glob('content/chinese/*.pt-br.md')+glob.glob('content/chinese/usage/*.pt-br.md')+glob.glob('content/yijing/context/*.pt-br.md')+glob.glob('content/studies/*.pt-br.md')):
    c=os.path.basename(f).split('.')[0]
    for ln,l in enumerate(open(f),1):
        if not any(s in l for s in SRC): continue
        for cl in re.split(r'[;.](?:\s|$)',l):
            subs=[s for s in SRC if s in cl]
            if len(subs)!=1: continue
            k=SRC[subs[0]]
            m=re.search(subs[0]+r'[^;.]*?\b(escreve|escrevem|tem|têm|traz|trazem|lê|dá)\b\s*(?:só\s*)?(?:\*\*)?(?:\[\[)?('+CJK+')',cl)
            if not m: continue
            x=m.group(2)
            if x not in allv[k]:
                out.append((f,ln,subs[0],x,cl.strip()[:200]))
for o in out: print(*o,sep=' | ')
print(len(out))

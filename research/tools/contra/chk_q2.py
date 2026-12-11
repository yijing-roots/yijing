import re,glob,os,collections,json
CJ=r'㐀-鿿\U00020000-\U0003ffff'
NORM=str.maketrans('爲眞户黄絶吕説内兑衆旣靑敎卽緖鄕强羣於乍虛竝戸','為真戶黃絕呂說內兌眾既青教即緒鄉強群于作墟並戶')
H=json.load(open('srcmat/.tmp/contra/hex.json'))
# received-text 4-grams, to drop zhouyi lines (ms variants are expected there)
zy=set()
for n,d in H.items():
    for k,v in d.items():
        v=v.translate(NORM)
        for i in range(len(v)-3): zy.add(v[i:i+4])
W=11
idx=collections.defaultdict(dict)
for f in glob.glob('content/**/*.pt-br.md',recursive=True):
    if 'sources/Unearthing' in f or '/hex/' in f: continue
    t=open(f).read()
    t=re.sub(r'\[\[[^\]]*\]\]','',t)
    # chinese runs allowing chinese punctuation inside
    for m in re.finditer('['+CJ+'，。；：、？！「」『』《》〈〉]{'+str(W)+',}',t):
        s=re.sub('[^'+CJ+']','',m.group(0)).translate(NORM)
        for i in range(len(s)-W+1):
            w=s[i:i+W]
            if any(w[j:j+4] in zy for j in range(W-3)): continue
            for j in range(3,W-3):
                idx[w[:j]+'_'+w[j+1:]].setdefault(w[j],set()).add(f.replace('content/',''))
res={}
for k,v in idx.items():
    if len(v)>1:
        a,b=k.split('_')
        key=(a[-3:],b[:3],tuple(sorted(v)))
        if key not in res: res[key]=(k,v)
for key,(k,v) in sorted(res.items(),key=lambda x:x[1][0]):
    print(k,' | ',' / '.join(f"{c}[{len(fs)}:{sorted(fs)[0]}]" for c,fs in v.items()))
print(len(res))

import re,sys
t=open('research/texts/經典釋文/卷第二.txt').read()
t=re.sub(r'[\s​]+','',t)
t=t.replace('〉〈','')
# entries: lemma〈note〉
ents=[(m.group(1),m.group(2),m.start()) for m in re.finditer(r'([^〈〉]*)〈([^〈〉]*)〉',t)]
NORM=str.maketrans('爲眞户黄絶吕𤣥竒説鄉内兑','為真戶黃絕呂玄奇說鄕內兌')
def n(s): return s.translate(NORM)
rows=[l.rstrip('\n').split('\t') for l in open('research/variants/variants.tsv') if not l.startswith('#') and l.strip()]
bad=0;tot=0
for r in rows:
    f,s,e,rc,v,p=(r+['']*6)[:6]
    if s!='jd': continue
    tot+=1
    v0=re.sub(r'\[\[|\]\]|-\w+','',v)
    cands=[(a,b) for a,b,_ in ents if any(c in n(a) for c in n(rc))]
    full=[(a,b) for a,b in cands if n(v0) in n(b)]
    if not full:
        # any note with all chars of v
        bad+=1
        print(f,e,rc,'->',v,'p.'+p,'| cands:',' || '.join(a[-4:]+'〈'+b+'〉' for a,b in cands if '作' in b or '本' in b)[:400])
        continue
    # check attribution: e's name appears before 作v
    if e and not any(n(e) in n(b) for a,b in full):
        print('ATTR?',f,e,rc,'->',v,'p.'+p,'|',' || '.join(a[-4:]+'〈'+b+'〉' for a,b in full)[:300])
print(tot,bad)

"""Replace chars in sh values only. usage: shrepl.py OLD NEW [files...]"""
import sys,re,yaml,glob
old,new=sys.argv[1],sys.argv[2]
files=sys.argv[3:] or sorted(glob.glob('content/yijing/hex/*.md'))
def shvals(d,out,path=''):
    if isinstance(d,dict):
        for k,v in d.items():
            if k=='sh' and isinstance(v,str): out[path]=v
            else: shvals(v,out,path+'/'+str(k))
    elif isinstance(d,list):
        for i,x in enumerate(d): shvals(x,out,path+f'[{i}]')
    return out
def others(d,path=''):
    if isinstance(d,dict):
        return {k:(None if k=='sh' and isinstance(v,str) else others(v)) for k,v in d.items()}
    if isinstance(d,list): return [others(x) for x in d]
    return d
tot=0
for f in files:
    t=open(f).read(); lines=t.split('\n'); out=[]; i=0; ch=0
    while i<len(lines):
        L=lines[i]
        m=re.match(r'^(\s*)sh:(.*)$',L)
        if m:
            ind=len(m.group(1))
            if m.group(2).strip() in ('|','|-','>'):
                out.append(L); i+=1
                while i<len(lines) and (lines[i].strip()=='' or len(lines[i])-len(lines[i].lstrip())>ind):
                    if lines[i].strip()=='' : break
                    ch+=lines[i].count(old); out.append(lines[i].replace(old,new)); i+=1
                continue
            ch+=L.count(old); out.append(L.replace(old,new)); i+=1; continue
        out.append(L); i+=1
    if not ch: continue
    nt='\n'.join(out)
    a=yaml.safe_load(t.split('---')[1]); b=yaml.safe_load(nt.split('---')[1])
    sa,sb=shvals(a,{}),shvals(b,{})
    assert others(a)==others(b), f
    for k in sa: assert sa[k].replace(old,new)==sb[k], (f,k)
    open(f,'w').write(nt); tot+=ch; print(f,ch)
print('total',tot)

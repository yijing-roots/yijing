import re,sys,json
new=json.load(open(sys.argv[1]))
for f,(mw,sh2) in new.items():
    p='content/yijing/hex/%s.md'%f; t=open(p).read()
    z=t.index('zhouyi:'); e=t.index('tuanzhuan:') if 'tuanzhuan:' in t else len(t)
    seg=t[z:e]
    for k in ('mw','sh2'):
        seg=re.sub(r'    %s: [|>]\n(      .*\n)+'%k,'',seg)
        seg=re.sub(r'    %s: .*\n'%k,'',seg)
    def fmt(k,v):
        if v.startswith('[['): return '    %s: |\n      %s\n'%(k,v)
        return '    %s: %s\n'%(k,v)
    seg=seg.rstrip('\n')+'\n'+fmt('mw',mw)+(fmt('sh2',sh2) if sh2 else '')
    t=t[:z]+seg+t[e:]
    open(p,'w').write(t)

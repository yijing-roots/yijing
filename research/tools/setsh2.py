import re,sys,json
new=json.load(open(sys.argv[1]))
for f,sh2 in new.items():
    p='content/yijing/hex/%s.md'%f; t=open(p).read()
    z=t.index('zhouyi:'); e=t.index('tuanzhuan:') if 'tuanzhuan:' in t else len(t)
    seg=t[z:e]; old=seg
    seg=re.sub(r'    sh2: [|>]\n(      .*\n)+','',seg)
    seg=re.sub(r'    sh2: .*\n','',seg)
    v=('    sh2: |\n      %s\n'%sh2) if sh2.startswith('[[') else ('    sh2: %s\n'%sh2)
    seg=seg.rstrip('\n')+'\n'+v
    t=t[:z]+seg+t[e:]
    open(p,'w').write(t); print(f, sh2)

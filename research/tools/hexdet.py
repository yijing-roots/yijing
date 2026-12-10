import sys,glob,os
from PIL import Image
def bars(f,lo=11,hi=17):
    im=Image.open(f).convert('L'); W,H=im.size; px=im.load()
    D=lambda x,y: px[x,y]<120
    found={}  # x0 -> list of y
    for y in range(H):
        row=[D(x,y) for x in range(W)]
        x=0
        while x<W:
            if row[x]:
                s=x
                while x<W and row[x]: x+=1
                e=x  # run s..e
                # candidate yang bar
                if lo<=e-s<=hi and (s==0 or not row[s-1]):
                    found.setdefault(s,[]).append((y,'-'))
                # candidate yin: run 4-7, gap 2-5, run 4-7
                elif 4<=e-s<=7:
                    g=e
                    while g<W and not row[g] and g-e<=5: g+=1
                    if 2<=g-e<=5 and g<W:
                        s2=g
                        while g<W and row[g]: g+=1
                        if 4<=g-s2<=7 and lo<=g-s<=hi: found.setdefault(s,[]).append((y,'_'))
            else: x+=1
    res=[]
    xs=sorted(found)
    used=set()
    for x0 in xs:
        ys=[]
        for dx in (-1,0,1): ys+=found.get(x0+dx,[])
        ys.sort()
        # merge consecutive rows into bars
        b=[]
        for y,t in ys:
            if b and y-b[-1][1]<=1: b[-1][1]=y; b[-1][2].add(t)
            else: b.append([y,y,{t}])
        # find runs of 6 bars with gaps 2..6
        i=0
        while i<len(b):
            j=i
            while j+1<len(b) and 2<=b[j+1][0]-b[j][1]<=6: j+=1
            if j-i+1>=6 and (x0,b[i][0]) not in used:
                code=''.join('1' if '-' in bb[2] else '0' for bb in b[i:i+6])
                res.append((x0,b[i][0],code)); 
                for dx in (-1,0,1): used.add((x0+dx,b[i][0]))
            i=j+1
    # dedupe near
    out=[]
    for r in sorted(res,key=lambda t:-t[0]):
        if not any(abs(r[0]-o[0])<4 and abs(r[1]-o[1])<6 for o in out): out.append(r)
    return out
for f in sorted(glob.glob(sys.argv[1]+'/*.png')):
    print(os.path.basename(f)[2:-4],bars(f))

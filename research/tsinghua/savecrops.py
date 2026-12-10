import sys, os
sys.path.insert(0,'/home/machina/.claude/jobs/093c431c/tmp/scripts')
from pages import P, where
import numpy as np
from PIL import Image
T='/home/machina/.claude/jobs/093c431c/tmp/tsi'
O='/src/compartilhado/iching/content/chinese/pict'
W=[(165,480),(720,1040),(1200,1520),(1710,2060),(2200,2500),(2720,3120),(3380,3740)]
pm={l.split()[0]:l.split()[1] for l in open('/home/machina/.claude/jobs/093c431c/tmp/scripts/pmap.txt')}
def trim_rows(im,thr):
    a=np.asarray(im.convert('L')).astype(int); h,w=a.shape
    rows=np.where((a[:,10:w-10]<thr).sum(axis=1)>2)[0]
    if len(rows)==0: return im
    return im.crop((0,max(0,rows.min()-20),w,min(h,rows.max()+20)))
for h,(x,rec,n) in P.items():
    k,i=where(h); a,b=W[i-1]
    a,b={35:(660,960),28:(3450,9999)}.get(h,(a,b))
    for suf,thr,tag in (('',105,'original'),('i',110,'ir-original')):
        f=f'{T}/strip{k}{suf}.png'
        if not os.path.exists(f): continue
        im=Image.open(f).convert('RGB'); im=im.crop((0,a,im.size[0],min(b,im.size[1])))
        (im if h in (35,28) else trim_rows(im,thr)).save(f'{O}/{x}-tsi-{tag}.png')
    g0=Image.open(f'{T}/g{pm["%02d"%h]}.png').convert('L')
    g=Image.new('L',(g0.width+40,g0.height+40),255); g.paste(g0,(20,20))
    arr=np.asarray(g); rows=np.where((arr<160).sum(axis=1)>0)[0]
    runs=[[rows[0],rows[0]]]
    for y in rows[1:]:
        if y-runs[-1][1]>25: runs.append([y,y])
        else: runs[-1][1]=y
    r0,r1=max(runs,key=lambda r:r[1]-r[0])
    sub=arr[r0:r1+1]; xs=np.where((sub<160).sum(axis=0)>0)[0]
    g=g.crop((xs.min()-6,r0-6,xs.max()+7,r1+7))
    hh=100; g=g.resize((max(1,int(g.width*hh/g.height)),hh),Image.LANCZOS)
    g=g.point(lambda v: 255 if v>215 else v)
    g.save(f'{O}/{x}-tsi-transcr-wbg.png')
    print(h,x,k,i)

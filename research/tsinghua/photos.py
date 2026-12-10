import numpy as np
from PIL import Image, ImageDraw
order={'1':[12,33,10,6,13,25,44],'2':[26,23,41,4,22,27,18],'4':[34,16,62,54,40,55,32],
 '5':[11,15,19,7,36,24,46],'6':[43,45,31,47,49,17,28],'7':[14,35,56,38,64,21,50],'8':[9,20,53,61,59,37,42]}
W=[(165,480),(720,1040),(1200,1520),(1710,2060),(2200,2500),(2720,3120),(3380,3740)]
def trim(im,thr):
    a=np.asarray(im.convert('L')).astype(int); h,w=a.shape
    m=a[:,8:w-8]<thr
    rows=np.where(m.sum(axis=1)>1)[0]
    if len(rows)==0: return im
    y0,y1=max(0,rows.min()-15),min(h,rows.max()+15)
    return im.crop((0,y0,w,y1))
import os
os.makedirs('ph',exist_ok=True)
for k,hs in order.items():
    for i,h in enumerate(hs):
        a,b=W[i]
        for suf,thr in (('',105),('i',110)):
            f=f'strip{k}{suf}.png'
            if not os.path.exists(f): continue
            im=Image.open(f); im=im.crop((0,a,im.size[0],min(b,im.size[1])))
            im.save(f'ph/H{h:02d}{suf}.png')

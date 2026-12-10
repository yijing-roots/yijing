import sys, json
from PIL import Image
import numpy as np
res={}
for k in sys.argv[1:]:
    a=np.asarray(Image.open(f'strip{k}.png').convert('L')).astype(float)
    h,w=a.shape; c=a[:,12:w-12]
    thr=110
    wide=((c<thr).sum(axis=1)> c.shape[1]*0.45)
    ys=np.where(wide)[0]
    blocks=[]
    for y in ys:
        if blocks and y-blocks[-1][1]<70: blocks[-1][1]=y
        else: blocks.append([int(y),int(y)])
    blocks=[b for b in blocks if b[1]-b[0]>25]
    res[k]=blocks
    print(k,len(blocks),blocks)
json.dump(res,open('tri.json','w'))

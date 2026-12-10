import sys
from PIL import Image
import numpy as np
for k in sys.argv[1:]:
    a=np.asarray(Image.open(f'strip{k}.png').convert('L')).astype(float)
    w=a.shape[1]; c=a[:,15:w-15]
    r=(c<100).sum(axis=1)
    on=r>2
    runs=[];s=None
    for y,v in enumerate(on):
        if v and s is None: s=y
        if not v and s is not None: runs.append([s,y]); s=None
    if s is not None: runs.append([s,len(on)])
    # merge gaps < 25
    m=[]
    for s,e in runs:
        if m and s-m[-1][1]<25: m[-1][1]=e
        else: m.append([s,e])
    m=[x for x in m if x[1]-x[0]>15]
    print(k,len(m),m)

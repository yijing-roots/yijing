import sys
from PIL import Image
import numpy as np
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f).convert('L')).astype(float)
    h=a.shape[0]
    col=(a[int(h*0.05):int(h*0.75)]<200).mean(axis=0)
    on=col>0.5
    runs=[];s=None
    for x,v in enumerate(on):
        if v and s is None: s=x
        if not v and s is not None:
            if x-s>40: runs.append((s,x))
            s=None
    # vertical extent of each run
    out=[]
    for s,e in runs:
        r=(a[:,s:e]<200).mean(axis=1)>0.5
        ys=np.where(r)[0]
        out.append((s,e,ys.min(),ys.max()))
    print(f,out)

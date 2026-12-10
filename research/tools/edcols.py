# find gray (non-yellow) printed text columns on a Shanghai strip page; print x-ranges as page fractions
import sys,subprocess,numpy as np
from PIL import Image
pdf,page=sys.argv[1],int(sys.argv[2])
subprocess.run(['pdftoppm','-r','60','-f',str(page),'-l',str(page),'-png',pdf,'srcmat/.tmp/_ed'],check=True)
import glob
f=sorted(glob.glob('srcmat/.tmp/_ed*.png'))[-1]
a=np.array(Image.open(f).convert('RGB')).astype(int)
r,g,b=a[...,0],a[...,1],a[...,2]
gray=(abs(r-b)<25)&(r<190)
H,W=gray.shape
y0,y1=int(H*0.06),int(H*0.9)
col=gray[y0:y1].sum(0)
xs=np.where(col>2)[0]
runs=[];s=None;p=None
for x in xs:
  if s is None: s=x
  elif x-p>3: runs.append((s,p)); s=x
  p=x
if s is not None: runs.append((s,p))
for s,e in runs:
  ys=np.where(gray[y0:y1,s:e+1].sum(1)>0)[0]
  print('%.3f %.3f  y %.3f-%.3f n=%d'%(s/W-0.005,(e+1)/W+0.005,(ys[0]+y0)/H-0.01,(ys[-1]+y0)/H+0.01,col[s:e+1].sum()))
import os; os.remove(f)

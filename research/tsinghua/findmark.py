# findmark.py PAGE OUT : find coloured (reddish) or dark square marks on the strips: crop red-ish blobs
import sys,pymupdf,numpy as np
from PIL import Image
pg=int(sys.argv[1]);d=pymupdf.open('srcmat/bambu-shanghai-2.pdf')[pg-1]
pix=d.get_pixmap(dpi=100);a=np.array(Image.frombytes('RGB',(pix.width,pix.height),pix.samples)).astype(int)
r,g,b=a[...,0],a[...,1],a[...,2]
red=(r-g>60)&(r-b>60)&(r<230)
ys,xs=np.nonzero(red);print(len(ys))
if len(ys):
  import scipy.ndimage as nd
  lab,n=nd.label(nd.binary_dilation(red,iterations=3))
  for i in range(1,n+1):
    yy,xx=np.nonzero(lab==i)
    if len(yy)<30: continue
    print('blob',xx.min()/pix.width,yy.min()/pix.height,xx.max()/pix.width,yy.max()/pix.height,len(yy))

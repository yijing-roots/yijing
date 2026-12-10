# edcrop.py PAGE X0 Y0 X1 Y1 OUT : printed glyph crop, gray, trimmed, height 64
import sys,pymupdf,numpy as np
from PIL import Image
pg,x0,y0,x1,y1,out=int(sys.argv[1]),*map(float,sys.argv[2:6]),sys.argv[6]
d=pymupdf.open('srcmat/bambu-shanghai-2.pdf')[pg-1];r=d.rect
pix=d.get_pixmap(dpi=800,clip=pymupdf.Rect(r.width*x0,r.height*y0,r.width*x1,r.height*y1),colorspace=pymupdf.csGRAY)
im=Image.frombytes('L',(pix.width,pix.height),pix.samples);a=np.array(im)
ys,xs=np.nonzero(a<200);im=im.crop((max(0,xs.min()-4),max(0,ys.min()-4),min(im.width,xs.max()+5),min(im.height,ys.max()+5)))
im=im.resize((max(1,round(im.width*64/im.height)),64));im.save(out);print(out,im.size)

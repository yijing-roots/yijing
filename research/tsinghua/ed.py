# ed.py PAGE OUT [NSPLIT]: the editors' printed column(s) on PAGE, split into segments side by side (read top->bottom, right->left segments order: first segment leftmost)
import sys,subprocess,pymupdf
from PIL import Image
pg=int(sys.argv[1]);out=sys.argv[2];n=int(sys.argv[3]) if len(sys.argv)>3 else 4
o=subprocess.run(['python3','-I','research/tools/edcols.py','srcmat/bambu-shanghai-2.pdf',str(pg)],capture_output=True,text=True).stdout
cols=[]
for L in o.split('\n'):
    p=L.split()
    if len(p)>=4 and float(p[1])-float(p[0])<0.045:
        y0,y1=map(float,p[3].split('-')); cols.append((float(p[0]),float(p[1]),y0,y1))
d=pymupdf.open('srcmat/bambu-shanghai-2.pdf')[pg-1];r=d.rect;segs=[]
for x0,x1,y0,y1 in sorted(cols,reverse=True):
    pix=d.get_pixmap(dpi=300,clip=pymupdf.Rect(r.width*(x0-0.005),r.height*(y0-0.005),r.width*(x1+0.005),r.height*(y1+0.005)))
    im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    h=im.height; k=n
    for i in range(k): segs.append(im.crop((0,i*h//k-10 if i else 0,im.width,min(h,(i+1)*h//k+10))))
W=sum(s.width+15 for s in segs);H=max(s.height for s in segs)
m=Image.new('RGB',(W,H),'white');x=0
for s in segs: m.paste(s,(x,0));x+=s.width+15
m.save(out);print(len(cols),'cols')

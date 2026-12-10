"""sheet PAGE OUT  |  crop PAGE PIECE GLYPH OUT   (pieces numbered right to left from 1)"""
import sys, subprocess, pymupdf, numpy as np, re, os
from PIL import Image, ImageDraw
PDF='srcmat/bambu-shanghai-2.pdf'; T='research/tools/'
def pieces(page):
    p=pymupdf.open(PDF)[page-1]; r=p.rect
    pix=p.get_pixmap(dpi=60, clip=pymupdf.Rect(0,r.height*0.05,r.width,r.height*0.95))
    a=np.array(Image.frombytes('RGB',(pix.width,pix.height),pix.samples).convert('L'))
    ink=(a<200).sum(0); W=a.shape[1]; runs=[]; s=None
    for i,v in enumerate(ink):
        if v>0 and s is None: s=i
        if v==0 and s is not None: runs.append((s,i)); s=None
    runs=[(s/W,e/W) for s,e in runs if ink[s:e].sum()>300 and (e-s)/W>0.03]
    return sorted(runs, reverse=True)
def seg(page, x0, x1, out, save=None):
    cmd=['python3','-I',T+'segment.py',PDF,str(page),str(x0),'0.05',str(x1),'0.95',out,'--dpi','120','--thr','160','--ink','165']
    if save: cmd+=['--save',save]
    return subprocess.run(cmd,capture_output=True,text=True).stdout
if sys.argv[1]=='sheet':
    page=int(sys.argv[2]); ps=pieces(page); ims=[]
    for k,(a,b) in enumerate(ps,1):
        f='srcmat/.tmp/_shp%d.png'%k; seg(page,a,b,f); im=Image.open(f).convert('RGB')
        c=Image.new('RGB',(im.width+40,im.height),'white'); c.paste(im,(40,0)); ImageDraw.Draw(c).text((2,2),'P%d'%k,fill='red'); ims.append(c)
    W=max(i.width for i in ims); c=Image.new('RGB',(W,sum(i.height+6 for i in ims)),'white'); y=0
    for i in ims: c.paste(i,(0,y)); y+=i.height+6
    c.save(sys.argv[3]); print(len(ps),'pieces', ps)
else:
    page,pc,g,out=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    a,b=pieces(page)[pc-1]; o=seg(page,a,b,'srcmat/.tmp/_shc.png','%d:srcmat/.tmp/_shg.png'%g)
    y0,y1=map(float,re.search(r'page-frac y ([\d.]+)-([\d.]+)',o).groups()); pad=0.006
    subprocess.run(['python3','-I',T+'glyph.py',PDF,str(page),str(a+0.002),str(y0-pad),str(b-0.002),str(y1+pad),out,'--dpi',os.environ.get('SHDPI','300'),'--height',os.environ.get('SHH','120')],check=True)

"""Jicheng III commentaries reader: render PDF pages A..B rotated upright, keep only the main-text
lines (row runs at least MINH px tall at 200 dpi; the notes are ~20 px) and stack them with page labels.
Usage: python3 -I research/tools/jcmain.py A B OUT [MINH=28] [half]
Writes OUT_n.png (or OUTL_n / OUTR_n halves in half mode) in the current directory.
"""
import pymupdf, sys, numpy as np
from PIL import Image, ImageDraw, ImageOps
d=pymupdf.open('/src/compartilhado/iching/srcmat/mawangdui-jicheng.pdf')
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
minh=int(sys.argv[4]) if len(sys.argv)>4 else 28
strips=[]
for p in range(a,b+1):
    pix=d[p-1].get_pixmap(dpi=200,colorspace=pymupdf.csGRAY)
    im=Image.frombytes('L',(pix.width,pix.height),pix.samples).rotate(90,expand=True)
    arr=np.array(im)<128
    rows=arr.sum(1)>2
    runs=[];y=0;H=len(rows)
    while y<H:
        if rows[y]:
            s=y
            while y<H and rows[y]: y+=1
            runs.append((s,y))
        else: y+=1
    # merge runs separated by tiny gaps (<6px)
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1]<6: m[-1]=(m[-1][0],r[1])
        else: m.append(r)
    keep=[(s,e) for s,e in m if e-s>=minh]
    lab=Image.new('L',(im.width,40),255); ImageDraw.Draw(lab).text((10,5),f'--- PDF p.{p} ---',fill=0)
    strips.append(lab)
    for s,e in keep: strips.append(im.crop((0,max(0,s-4),im.width,e+4)))
W=strips[0].width; Ht=sum(s.height for s in strips)
o=Image.new('L',(W,Ht),255);y=0
for s in strips: o.paste(s,(0,y)); y+=s.height
# crop horizontal margins
bb=ImageOps.invert(o).getbbox(); o=o.crop((max(0,bb[0]-10),0,bb[2]+10,o.height))
half=len(sys.argv)>5
if half:
    w=o.width//2
    L=o.crop((0,0,w+20,o.height)); R=o.crop((w-20,0,o.width,o.height))
    for nm,q in (('L',L),('R',R)):
        for k,y0 in enumerate(range(0,q.height,1100)):
            q.crop((0,y0,q.width,min(q.height,y0+1100))).save(f'{out}{nm}_{k}.png')
    print('half',o.size); sys.exit()
if o.width>1568: o=o.resize((1568,int(o.height*1568/o.width)))
# split into chunks of max 1100 px height
n=0
for y0 in range(0,o.height,1100):
    o.crop((0,y0,o.width,min(o.height,y0+1100))).save(f'{out}_{n}.png'); n+=1
print(n, o.size)

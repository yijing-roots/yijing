import sys, io, pymupdf
import numpy as np
from PIL import Image, ImageDraw
d=pymupdf.open(sys.argv[1]); p=d[141]; r=p.rect; W,H=r.width,r.height
X={'1':0.817,'2':0.784,'4':0.711,'5':0.675,'6':0.635,'7':0.599,'8':0.562}
for k,x in X.items():
    pm=p.get_pixmap(dpi=600,clip=pymupdf.Rect(W*(x-0.02),H*0.09,W*(x+0.02),H*0.86),colorspace=pymupdf.csGRAY)
    im=Image.open(io.BytesIO(pm.tobytes('png'))).convert('L')
    a=np.asarray(im)
    rows=(a<140).sum(axis=1)>0
    runs=[];s=None
    for y,v in enumerate(rows):
        if v and s is None: s=y
        if not v and s is not None: runs.append([s,y]); s=None
    m=[]
    for s,e in runs:
        if m and s-m[-1][1]<12: m[-1][1]=e
        else: m.append([s,e])
    m=[b for b in m if b[1]-b[0]>20]
    tiles=[]
    for i,(s,e) in enumerate(m):
        g=im.crop((0,max(0,s-6),im.size[0],e+6)); g.save(f'g{k}_{i:02d}.png'); tiles.append(g)
    # sheet
    th=max(t.size[1] for t in tiles); tw=im.size[0]
    cols=10; rowsn=(len(tiles)+cols-1)//cols
    sheet=Image.new('L',(cols*(tw+10),rowsn*(th+40)),255); dr=ImageDraw.Draw(sheet)
    for i,t in enumerate(tiles):
        x0=(i%cols)*(tw+10); y0=(i//cols)*(th+40)
        sheet.paste(t,(x0,y0+30)); dr.text((x0+5,y0+5),str(i),fill=0)
    sheet=sheet.resize((sheet.size[0]//2,sheet.size[1]//2)); sheet.save(f'gsheet{k}.png')
    print(k,len(m))

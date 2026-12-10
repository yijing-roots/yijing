import sys, pymupdf
d=pymupdf.open(sys.argv[1]); p=d[141]; r=p.rect; W,H=r.width,r.height
X={'1':0.817,'2':0.784,'4':0.711,'5':0.675,'6':0.635,'7':0.599,'8':0.562}
from PIL import Image
import io
for k,x in X.items():
    pm=p.get_pixmap(dpi=500,clip=pymupdf.Rect(W*(x-0.022),H*0.09,W*(x+0.022),H*0.84))
    im=Image.open(io.BytesIO(pm.tobytes('png')))
    w,h=im.size; n=8
    parts=[im.crop((0,int(h*i/n),w,int(h*(i+1)/n)+40)) for i in range(n)]
    out=Image.new('RGB',(n*(w+20),parts[0].size[1]),'white')
    for i,q in enumerate(parts): out.paste(q,(i*(w+20),0))
    out.save(f'sw_{k}.png')

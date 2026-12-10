import sys
from PIL import Image, ImageDraw
for k in sys.argv[1:]:
    im=Image.open(f'strip{k}.png'); w,h=im.size
    half=(h+1)//2
    out=Image.new('RGB',(2*(w+90),half+20),'white'); dr=ImageDraw.Draw(out)
    for i in range(2):
        p=im.crop((0,i*half,w,min(h,(i+1)*half)))
        x=i*(w+90)+60; out.paste(p,(x,0))
        for y in range(0,half,100):
            yy=y+i*half; dr.line((x-15,y,x,y),fill='red'); dr.text((x-58,y-5),str(yy),fill='red')
    out=out.resize((out.size[0]*3//5,out.size[1]*3//5))
    out.save(f'rul{k}.png')

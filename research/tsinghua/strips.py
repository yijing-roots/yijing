import sys
from PIL import Image
S={'1':('full67.png',1709,1839,338,4093),'2':('full67.png',836,961,341,4107),'2i':('full67.png',610,717,341,4102),
   '4':('full68.png',1843,1967,439,4198),'5':('full68.png',952,1081,443,4203),'5i':('full68.png',718,840,442,4204),
   '6':('full69.png',1694,1817,345,4118),'7':('full69.png',596,716,353,4115),
   '8':('full70.png',2110,2237,440,4207),'8i':('full70.png',1866,1989,444,4204)}
for k,(f,x0,x1,y0,y1) in S.items():
    im=Image.open(f).crop((x0-10,y0-10,x1+10,y1+10))
    im.save(f'strip{k}.png')
    # split into 3 parts side by side
    w,h=im.size; parts=[im.crop((0,int(h*i/3)-20 if i else 0,w,min(h,int(h*(i+1)/3)+20))) for i in range(3)]
    ph=max(p.size[1] for p in parts)
    out=Image.new('RGB',(w*3+40,ph),'white')
    for i,p in enumerate(parts): out.paste(p,(i*(w+20),0))
    out.save(f'view{k}.png')

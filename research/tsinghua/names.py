import sys
from PIL import Image
W=[(120,550),(660,1075),(1180,1585),(1690,2070),(2180,2560),(2680,3190),(3300,3800)]
for k in sys.argv[1:]:
    im=Image.open(f'strip{k}.png'); w,h=im.size
    out=Image.new('RGB',(7*(w+15),520),'white')
    for i,(a,b) in enumerate(W):
        c=im.crop((0,a,w,min(b,h))); c.save(f'name{k}_{i+1}.png')
        out.paste(c,(i*(w+15),0))
    out.save(f'names{k}.png')

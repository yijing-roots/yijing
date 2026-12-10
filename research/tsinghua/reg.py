# reg.py PAGE X0 Y0 X1 Y1 OUT [DPI]  region crop (fractions)
import sys,pymupdf
pg,x0,y0,x1,y1,out=int(sys.argv[1]),*map(float,sys.argv[2:6]),sys.argv[6]
dpi=int(sys.argv[7]) if len(sys.argv)>7 else 200
d=pymupdf.open('srcmat/bambu-shanghai-2.pdf')[pg-1];r=d.rect
d.get_pixmap(dpi=dpi,clip=pymupdf.Rect(r.width*x0,r.height*y0,r.width*x1,r.height*y1)).save(out)

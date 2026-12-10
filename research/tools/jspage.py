"""jspage.py OUTDIR P1 [P2 ...]: render 集釋 vol.3 pages (PDF numbering) as png, margins cropped."""
import sys, pymupdf
d = pymupdf.open('/src/compartilhado/iching/srcmat/books/jishi3.pdf')
for p in sys.argv[2:]:
    pg = d[int(p)-1]; r = pg.rect
    pg.get_pixmap(dpi=150, clip=pymupdf.Rect(r.width*0.12, r.height*0.08, r.width*0.88, r.height*0.93)).save('%s/p%s.png' % (sys.argv[1], p))

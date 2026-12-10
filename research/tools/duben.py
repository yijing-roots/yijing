#!/usr/bin/env python3
"""讀本 (Shangbo Duben III) helper. Printed page = PDF page - 8.

  duben.py moz YE OUT [DPI]        render 〈周易〉隸定及摹字 頁YE (1..21; 頁一 = PDF 321, read backwards)
  duben.py page BOOKPAGE OUT [DPI] render a page by its printed number
  duben.py crop BOOKPAGE X0 Y0 X1 Y1 OUT [DPI]  crop (fractions of the page) at DPI (default 400)

Strip N of the Zhouyi is on about 頁 N/2.8 of the 摹字. Each strip: a small-type column
(隸定, the transcription) beside a column of hand tracings (摹字, by 季旭昇), right to left;
strip numbers in 【 】 at the end of each strip.
"""
import sys, pymupdf
F = "srcmat/《上海博物館藏戰國楚竹書(三)》讀本 (2005, 萬卷樓).pdf"
d = pymupdf.open(F)
def render(pdfpage, out, dpi, clip=None):
    pg = d[pdfpage - 1]
    if clip:
        r = pg.rect
        clip = pymupdf.Rect(r.width*clip[0], r.height*clip[1], r.width*clip[2], r.height*clip[3])
    pg.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY, clip=clip).save(out)
    print(out, "pdf page", pdfpage)
a = sys.argv[1:]
if a[0] == "moz":
    render(322 - int(a[1]), a[2], int(a[3]) if len(a) > 3 else 100)
elif a[0] == "page":
    render(int(a[1]) + 8, a[2], int(a[3]) if len(a) > 3 else 100)
elif a[0] == "crop":
    render(int(a[1]) + 8, a[6], int(a[7]) if len(a) > 7 else 400, [float(x) for x in a[2:6]])

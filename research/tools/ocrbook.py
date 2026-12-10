"""OCR an image-only book: ocrbook.py PDF OUTDIR DPI [LANG] [FIRST LAST] -> OUTDIR/pNNN.txt (tesseract, horizontal)."""
import sys, os, subprocess, pymupdf, tempfile
pdf, out, dpi = sys.argv[1], sys.argv[2], int(sys.argv[3]); lang = sys.argv[4] if len(sys.argv) > 4 else 'chi_tra'
d = pymupdf.open(pdf); a = int(sys.argv[5]) if len(sys.argv) > 5 else 1; b = int(sys.argv[6]) if len(sys.argv) > 6 else d.page_count
os.makedirs(out, exist_ok=True)
tmp = tempfile.mkdtemp()
for p in range(a, b + 1):
    o = os.path.join(out, 'p%03d.txt' % p)
    if os.path.exists(o): continue
    img = os.path.join(tmp, 'pg.png'); d[p-1].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY).save(img)
    r = subprocess.run(['tesseract', img, '-', '-l', lang, '--psm', '3'], capture_output=True, text=True)
    open(o, 'w').write(r.stdout)
print('done', a, b)

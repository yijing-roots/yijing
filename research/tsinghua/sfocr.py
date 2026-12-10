import pymupdf,sys,subprocess
d=pymupdf.open(sys.argv[1])
for i in range(86,139):
    d[i].get_pixmap(dpi=150).save(f'p{i}.png')
    subprocess.run(['tesseract',f'p{i}.png',f'o{i}','-l','chi_tra_vert','--psm','5'],capture_output=True)

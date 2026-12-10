#!/usr/bin/env python3
"""Render a page of 韓自強《阜陽漢簡〈周易〉研究》 (srcmat/阜阳汉简《周易》研究.pdf; the page images are stored inverted, and the PDF pages are rotated).
fupage.py PDFINDEX OUT.png [PARTS] -> OUT-1.png ... (the page cut into PARTS vertical slices, right to left)"""
import sys, io, pymupdf
from PIL import Image, ImageOps
d = pymupdf.open(__file__.rsplit('/', 3)[0] + '/srcmat/阜阳汉简《周易》研究.pdf')
i, out = int(sys.argv[1]), sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 1
p = d[i]; x = d.extract_image(p.get_images()[0][0]); im = Image.open(io.BytesIO(x['image'])).convert('L')
if im.getpixel((5, 5)) < 128 and sum(im.resize((50, 50)).get_flattened_data()) / 2500 < 128: im = ImageOps.invert(im)
w, h = im.size
for k in range(n):
    im.crop((w - (k + 1) * w // n, 0, w - k * w // n, h)).save(out if n == 1 else out.replace('.png', f'-{k+1}.png'))

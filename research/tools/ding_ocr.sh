#!/bin/bash
# OCR one book page of 丁四新's 校注 (book page = PDF index - 15) into srcmat/ocr/ding/pNNN.txt
cd "$(dirname "$0")/.."
P=$1; I=$((P+15)); mkdir -p .tmp; T=$(mktemp -d -p .tmp)
python3 -I -c "
import pymupdf,sys; d=pymupdf.open('books/dingsixin-jiaozhu.pdf')
d[$I].get_pixmap(dpi=300,colorspace=pymupdf.csGRAY).save('$T/p.png')"
tesseract $T/p.png ocr/ding/p$(printf %03d $P) -l chi_tra >/dev/null 2>&1
rm -rf $T

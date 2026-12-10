#!/bin/bash
# edsheet.sh PAGE OUT : segment all narrow editors' columns on PAGE into one sheet
S=srcmat/.tmp
B=srcmat/bambu-shanghai-2.pdf
i=0; rm -f $S/_es_*.png
python3 -I research/tools/edcols.py $B $1 | awk '$2-$1<0.045' | while read x0 x1 y ys rest; do
  y0=$(echo $ys | cut -d- -f1); y1=$(echo $ys | cut -d- -f2)
  python3 -I research/tools/segment.py $B $1 $x0 $y0 $x1 $y1 $S/_es_$i.png --dpi 250 --gap 1 --gray --thr 190 --ink 200 >/dev/null 2>&1
  i=$((i+1))
done
python3 -I -c "
from PIL import Image; import glob
fs=sorted(glob.glob('$S/_es_*.png'),reverse=True); ims=[Image.open(f) for f in fs]
c=Image.new('RGB',(max(i.width for i in ims),sum(i.height+10 for i in ims)),'white');y=0
for i in ims: c.paste(i,(0,y)); y+=i.height+10
c.save('$2')"

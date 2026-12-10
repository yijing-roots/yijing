#!/bin/bash
# usage: zz.sh PDF PAGE X0 X1 Y1 N OUT [DPI]
S=srcmat/.tmp
y=$(python3 -I research/tools/segment.py $1 $2 $3 0.12 $4 $5 $S/t.png --dpi 300 --gap 1 --gray --thr 190 --ink 200 --save $6:$S/g.png | grep -o 'y [0-9.]*-[0-9.]*' | sed 's/y //')
a=${y%-*}; b=${y#*-}
python3 -I research/tools/glyph.py $1 $2 $3 $(python3 -c "print($a-0.002)") $4 $(python3 -c "print($b+0.003)") $7 --dpi ${8:-900} >/dev/null

#!/bin/bash
# silkseg.sh PAGE X0PX X1PX OUT [extra segment args]  (px at 150 dpi, as silk.py prints)
P=$1; A=$2; B=$3; O=$4; shift 4
W=$(python3 -I -c "import pymupdf;print(pymupdf.open('/src/compartilhado/iching/srcmat/mawangdui-hi.pdf')[$P-1].rect.width*150/72)")
x0=$(python3 -c "print(($A+4)/$W)"); x1=$(python3 -c "print(($B-4)/$W)")
python3 -I /src/compartilhado/iching/research/tools/segment.py /src/compartilhado/iching/srcmat/mawangdui-hi.pdf $P $x0 0.03 $x1 0.97 $O --dpi 200 --gap 1 --ink 120 --gray "$@"

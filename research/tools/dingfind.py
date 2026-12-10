#!/usr/bin/env python3
"""dingfind.py HexNN mw|sh STRING... : print the OCR paragraphs of 丁四新's section for a hexagram
that contain any STRING (OCR in srcmat/ocr/ding/pNNN.txt; book pages). Rare characters are often misread."""
import sys, os, re
sys.argv[0]
here = os.path.dirname(__file__)
src = open(os.path.join(here, "ding.py")).read().split("def render")[0]; exec(src)
n = int(sys.argv[1].replace("Hex", "")); name = NAMES[n-1]; tab = MW if sys.argv[2] == "mw" else SH
start = tab[name]; end = min(p for p in tab.values() if p > start)
for p in range(start, end):
    f = os.path.join(here, "..", "..", "srcmat", "ocr", "ding", f"p{p:03d}.txt")
    if not os.path.exists(f): print("missing", p); continue
    t = open(f).read()
    paras = re.split(r"\n\s*\n", t)
    for para in paras:
        flat = para.replace("\n", "")
        if any(s in flat for s in sys.argv[3:]):
            print(f"--- p.{p}"); print(flat)

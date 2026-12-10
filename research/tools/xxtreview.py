#!/usr/bin/env python3
"""xxtreview.py CHAR... : one review sheet per character (srcmat/web/xxt/CHAR-review.png) with every
小學堂 oracle-bone and bronze form and the first Chu/Qin forms, numbered as xxt.py --save expects."""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import xxt
fnt = ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', ':lang=zh-tw'], capture_output=True, text=True).stdout, 11)
for c in sys.argv[1:]:
    rows = []
    for db, lim in (('jiaguwen', 200), ('jinwen', 200), ('chuwenzi', 12), ('qinwenzi', 6)):
        fs = xxt.forms(c, db)[:lim]
        rows += [({'jiaguwen': 'jg', 'jinwen': 'jw', 'chuwenzi': 'ch', 'qinwenzi': 'qi'}[db], k, f) for k, f in enumerate(fs)]
    if not rows: print(c, 'none'); continue
    W = 14; cw, ch = 80, 112
    s = Image.new('L', (W * cw, ((len(rows) + W - 1) // W) * ch), 255); d = ImageDraw.Draw(s)
    for i, (db, k, f) in enumerate(rows):
        a = xxt.img(f[0], f[1]); a.thumbnail((70, 70)); x, y = (i % W) * cw, (i // W) * ch
        s.paste(a, (x + 4, y + 2)); d.text((x + 2, y + 74), f'{db}{k}' + (' R' if xxt.rubbing(f[0], f[1]) else ''), font=fnt, fill=0)
        d.text((x + 2, y + 87), f[2][:7], font=fnt, fill=0); d.text((x + 2, y + 99), f[2][7:14], font=fnt, fill=0)
    s.save(os.path.join(xxt.D, c + '-review.png')); print(c, len(rows))

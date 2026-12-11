#!/usr/bin/env python3
"""zt.py CHAR [CHAR...] : fetch zi.tools historical forms (tubrief), print the list, write web/<char>-sheet.png.
zt.py --save CHAR ID OUTPNG : save one form (by id) as a PNG on white, height 96."""
import sys, os, json, base64, io, subprocess, urllib.parse
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'srcmat', 'web')
os.makedirs(D, exist_ok=True)

def get(c):
    p = os.path.join(D, c + '.json')
    if not os.path.exists(p) or os.path.getsize(p) < 100:
        u = 'https://zi.tools/api/zi/' + urllib.parse.quote(c)
        subprocess.run(['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0', '-o', p, u], check=True)
        __import__('time').sleep(2)   # be gentle with the site (>= 2 s between requests)
    return json.load(open(p))['yi'].get('tubrief', [])

def img(e):
    a = Image.open(io.BytesIO(base64.b64decode(e[4]))).convert('RGBA')
    bg = Image.new('RGBA', a.size, 'white'); bg.alpha_composite(a)
    return bg.convert('L')

FONT = None
for f in ['/usr/share/fonts/google-noto-cjk/NotoSansCJK-Regular.ttc', '/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc']:
    if os.path.exists(f): FONT = ImageFont.truetype(f, 13)
if FONT is None:
    out = subprocess.run(['fc-match', '-f', '%{file}', ':lang=zh-tw'], capture_output=True, text=True).stdout
    FONT = ImageFont.truetype(out, 13)

if sys.argv[1] == '--save':
    c, i, out = sys.argv[2:5]
    e = [e for e in get(c) if e[1] == i][0]
    a = img(e); a = a.resize((max(1, int(a.width * 64 / a.height)), 64), Image.LANCZOS)
    a.save(out); print(out, e[0], e[5:8]); sys.exit()

for c in sys.argv[1:]:
    tb = get(c)
    print('==', c, len(tb))
    cells = []
    for e in tb:
        if e[0] in ('standard', 'kangxi', 'guangyun', 'zengyun', 'hongwuzhengyun', 'kaichengshijing'): continue
        print('  %-14s %-12s %s %s' % (e[0], e[1], e[3], ' / '.join(x for x in e[5:8] if x)))
        cells.append((e, img(e)))
    if not cells: continue
    W = 8; cw, ch = 120, 150
    s = Image.new('L', (W * cw, ((len(cells) + W - 1) // W) * ch), 255); d = ImageDraw.Draw(s)
    for k, (e, a) in enumerate(cells):
        a.thumbnail((100, 100)); x, y = (k % W) * cw, (k // W) * ch
        s.paste(a, (x + 10, y + 4))
        d.text((x + 2, y + 108), e[1], font=FONT, fill=0)
        d.text((x + 2, y + 124), ' '.join(e[6:8])[:9], font=FONT, fill=0)
    s.save(os.path.join(D, c + '-sheet.png'))

#!/usr/bin/env python3
"""xxt.py: historical forms from 小學堂 (xiaoxue.iis.sinica.edu.tw, Academia Sinica).
  xxt.py CHAR...            fetch the databases (yanbian 字形演變, jiaguwen 甲骨文, jinwen 金文, chuwenzi 楚系簡帛,
                            qinwenzi 秦系簡牘), print the forms with their references, the 說文 and the 相關解說,
                            and write srcmat/web/xxt/CHAR-DB-sheet.png
  xxt.py --save CHAR DB N OUT.png   save form N of database DB, black on white, height 64
The forms are drawn by the site from its own fonts (traced forms, 摹本). Only the character is sent to the site."""
import sys, os, re, html, subprocess, urllib.parse, time
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'srcmat', 'web', 'xxt')
os.makedirs(D, exist_ok=True)
B = 'https://xiaoxue.iis.sinica.edu.tw'
DBS = ['yanbian', 'jiaguwen', 'jinwen', 'chuwenzi', 'qinwenzi']
SHEETS = ['jiaguwen', 'jinwen']

def page(c, db, n=1):
    p = os.path.join(D, f'{db}-{c}-{n}.html')
    if not os.path.exists(p) or os.path.getsize(p) < 500:
        subprocess.run(['curl', '-s', '-m', '90', '-A', 'Mozilla/5.0', '-X', 'POST', '--data-urlencode', 'EudcFontChar=' + c,
                        '-d', f'ZiOrder=&PageNo={"" if n == 1 else n}&HeJiOrder=&Reference=&Category=&PaginalZiNum=100&ImageSize=36',
                        '-o', p, f'{B}/{db}/PageResult/PageResult'], check=True)
        time.sleep(2)   # be gentle with the site (>= 2 s between requests)
    return open(p, encoding='utf-8', errors='replace').read()

IMG = re.compile(r'<img[^>]*ShowImage\.ashx\?text=([^&]*)&(?:amp;)?font=([^&"]*)[^>]*>')
def forms(c, db):
    t = page(c, db)
    m = re.search(r'共搜尋到(\d+)字(?:／(\d+)頁)?', html.unescape(re.sub('<[^>]+>', '', t)))
    pages = int(m.group(2)) if m and m.group(2) else 1
    out = []
    for n in range(1, pages + 1):
        t = page(c, db, n)
        a = t.find('點選字形') if '點選字形' in t else len(t)
        body = t[:a]
        ims = list(IMG.finditer(body))
        for k, im in enumerate(ims):
            font = urllib.parse.unquote(im.group(2))
            if '中研院' not in font and '北師大' not in font: continue
            if '標楷' in font: continue
            end = ims[k + 1].start() if k + 1 < len(ims) else len(body)
            lab = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', body[im.end():end]))).strip().rstrip(' (')
            out.append((urllib.parse.unquote(im.group(1)), font, lab))
    # drop the header glyph (the searched character in 說文小篆, before the count)
    return [f for f in out if f[2] and not f[2].startswith('(')]

def info(c):
    t = page(c, 'yanbian')
    s = html.unescape(re.sub(r'<[^>]+>', ' ', t)); s = re.sub(r'\s+', ' ', s)
    sw = re.search(r'說文解字 (《說文》.*?)(?: 相關解說| 字體)', s)
    jj = re.search(r'相關解說 (.*?) 字體', s)
    return (sw.group(1) if sw else ''), (jj.group(1) if jj else '')

def img(code, font, size=96):
    q = urllib.parse.urlencode({'text': code, 'font': font, 'size': size, 'style': 'regular', 'color': '#000000'})
    p = os.path.join(D, 'img-%s-%04x-%d.png' % (re.sub(r'\W', '', font)[-8:], ord(code[0]), size))
    if not os.path.exists(p) or os.path.getsize(p) < 50:
        subprocess.run(['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0', '-o', p, f'{B}/ImageText2/ShowImage.ashx?{q}'], check=True)
        time.sleep(2)   # gentle with the images too
    a = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', a.size, 'white'); bg.alpha_composite(a)
    g = bg.convert('L'); bb = Image.eval(g, lambda v: 255 - v).getbbox()
    return g.crop(bb) if bb else g

def rubbing(code, font):
    """True when the image is a rubbing (white on black): its border is dark."""
    img(code, font)
    p = os.path.join(D, 'img-%s-%04x-%d.png' % (re.sub(r'\W', '', font)[-8:], ord(code[0]), 96))
    a = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', a.size, 'white'); bg.alpha_composite(a); g = bg.convert('L')
    bb = Image.eval(g, lambda v: 255 - v).getbbox()
    if bb: g = g.crop(bb)
    w, h = g.size; px = g.load()
    if min(w, h) < 12: return False
    dark = 0
    for cx, cy in ((2, 2), (w - 5, 2), (2, h - 5), (w - 5, h - 5)):
        v = [px[cx + dx, cy + dy] for dx in range(3) for dy in range(3)]
        dark += sum(v) / len(v) < 110
    return dark >= 3

if __name__ == '__main__':
    if sys.argv[1] == '--save':
        c, db, n, out = sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
        f = forms(c, db)[n]
        a = img(f[0], f[1], 128); h = 64
        a = a.resize((max(1, int(a.width * h / a.height)), h), Image.LANCZOS)
        pad = Image.new('L', (a.width + 8, h + 8), 255); pad.paste(a, (4, 4)); pad.save(out)
        print(out, f[2]); sys.exit()
    fnt = ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', ':lang=zh-tw'], capture_output=True, text=True).stdout, 12)
    for c in sys.argv[1:]:
        sw, jj = info(c)
        print('==', c); print('  說文:', sw); print('  解說:', jj)
        for db in DBS:
            fs = forms(c, db); print(' --', db, len(fs))
            for k, f in enumerate(fs): print('   %3d %s' % (k, f[2]))
            if not fs or db not in SHEETS: continue
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(4) as ex: list(ex.map(lambda f: img(f[0], f[1]), fs))
            W = 10; cw, ch = 110, 150
            s = Image.new('L', (W * cw, ((len(fs) + W - 1) // W) * ch), 255); d = ImageDraw.Draw(s)
            for k, f in enumerate(fs):
                a = img(f[0], f[1]); a.thumbnail((95, 95)); x, y = (k % W) * cw, (k // W) * ch
                s.paste(a, (x + 6, y + 2)); d.text((x + 2, y + 100), '%d' % k, font=fnt, fill=0)
                d.text((x + 2, y + 115), f[2][:9], font=fnt, fill=0); d.text((x + 2, y + 130), f[2][9:18], font=fnt, fill=0)
            s.save(os.path.join(D, f'{c}-{db}-sheet.png'))

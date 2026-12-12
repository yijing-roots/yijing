#!/usr/bin/env python3
"""cuhk.py CHAR : fetch the CUHK 漢語多功能字庫 page, list the forms (section, label, image url),
print 形義通解, write web/<char>-cuhk-sheet.png.
cuhk.py --save CHAR N OUT.png : save form number N (as listed) on white, height 96."""
import sys, os, re, html, subprocess, urllib.parse, io, time
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '..', 'srcmat', 'web')
BASE = 'https://humanum.arts.cuhk.edu.hk/Lexis/lexi-mf/'

def fetch(u, p):
    if not os.path.exists(p) or os.path.getsize(p) < 50:
        time.sleep(2)  # be gentle with the server: on 2026-12-09 we sent ~1000 requests an hour, and the site stopped answering us
        subprocess.run(['curl', '-s', '-m', '60', '-A', 'Mozilla/5.0', '-e', BASE + 'search.php', '-o', p, u], check=True)
    return p

def page(c):
    return open(fetch(BASE + 'search.php?word=' + urllib.parse.quote(c), os.path.join(D, c + '-cuhk.html')), encoding='utf-8', errors='replace').read()

def forms(c):
    t = page(c)
    a = t.find('>小篆</th>'); b = t.find('>《說文》</th>')
    if a < 0 or b < 0: return t, []
    heads = [(m.start(), m.group(1)) for m in re.finditer(r'<th[^>]*>([^<]+)</th>', t) if a <= m.start() < b]
    out = []
    for m in re.finditer(r"<img src=['\"]([^'\"]+)['\"]((?:\s+on\w+=\"[^\"]*\")*)", t[a:b]):
        pos = a + m.start(); sec = [h for p, h in heads if p <= pos and '部件' not in h]
        mo = re.search(r"mouseoverlayer\(1, *'(.*?)'\)", m.group(2))
        lab = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', mo.group(1)))).strip() if mo else ''
        out.append((sec[-1] if sec else '?', lab, urllib.parse.urljoin(BASE, m.group(1))))
    return t, out

def img(c, n, u):
    p = fetch(u, os.path.join(D, '%s-cuhk-%d.img' % (c, n)))
    a = Image.open(p).convert('RGBA'); bg = Image.new('RGBA', a.size, 'white'); bg.alpha_composite(a)
    return bg.convert('L')

def text(t):
    s = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    s = html.unescape(re.sub(r'<[^>]+>', '', s)); s = re.sub(r'[ \t\r]+', '', s); s = re.sub(r'\n+', '\n', s)
    i = s.find('形義通解'); j = s.find('粵語音節', i)
    return s[i:j if j > 0 else i + 3000] if i >= 0 else ''

if __name__ == '__main__':
    if sys.argv[1] == '--save':
        c, n, out = sys.argv[2], int(sys.argv[3]), sys.argv[4]
        t, fs = forms(c); s, l, u = fs[n]
        a = img(c, n, u); a = a.resize((max(1, int(a.width * 96 / a.height)), 96), Image.LANCZOS); a.save(out)
        print(out, s, l); sys.exit()
    if sys.argv[1] == '--text':
        # only the html page (one request), no images: what charpage.py needs in C.cuhk
        for c in sys.argv[2:]:
            t, fs = forms(c)
            print('==', c, len(fs))
            for k, (s, l, u) in enumerate(fs): print('  %2d %-6s %s' % (k, s, l))
            print(text(t).replace('\n', ' ')[:2500])
        sys.exit()
    out = subprocess.run(['fc-match', '-f', '%{file}', ':lang=zh-tw'], capture_output=True, text=True).stdout
    F = ImageFont.truetype(out, 12)
    for c in sys.argv[1:]:
        t, fs = forms(c)
        print('==', c, len(fs))
        for k, (s, l, u) in enumerate(fs): print('  %2d %-6s %s' % (k, s, l))
        print(text(t).replace('\n', ' ')[:2500])
        if not fs: continue
        W = 8; cw, ch = 130, 165
        sh = Image.new('L', (W * cw, ((len(fs) + W - 1) // W) * ch), 255); d = ImageDraw.Draw(sh)
        for k, (s, l, u) in enumerate(fs):
            try: a = img(c, k, u)
            except Exception: continue
            a.thumbnail((110, 110)); x, y = (k % W) * cw, (k // W) * ch
            sh.paste(a, (x + 8, y + 2)); d.text((x + 2, y + 114), '%d %s' % (k, s), font=F, fill=0)
            d.text((x + 2, y + 130), l[:10], font=F, fill=0); d.text((x + 2, y + 146), l[10:20], font=F, fill=0)
        sh.save(os.path.join(D, c + '-cuhk-sheet.png'))

#!/usr/bin/env python3
"""段玉裁《說文解字注》 for one or more characters, from zdic.net (which reproduces the text
under each character's 說文解字注 heading). Only the character is sent. Cached in
srcmat/web/zdic/C.html. usage: duanzhu.py [--full] C...   (default: first 400 characters)
Wikisource has no 段注 text (checked 2026-12-10). Read the passage before quoting."""
import sys, os, re, time, urllib.parse, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
CACHE = os.path.join(ROOT, 'srcmat', 'web', 'zdic')
def page(c):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, c + '.html')
    if not os.path.exists(f):
        u = 'https://www.zdic.net/hant/' + urllib.parse.quote(c)
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        h = urllib.request.urlopen(req, timeout=40).read().decode('utf8', 'ignore')
        open(f, 'w', encoding='utf8').write(h)
        time.sleep(1.5)
    return open(f, encoding='utf8').read()
def duanzhu(c):
    t = re.sub(r'<[^>]+>', '', page(c))
    m = re.search(r'說文解字注\s*(.*?)(反饋|\(adsbygoogle)', t, re.S)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''
if __name__ == '__main__':
    a = sys.argv[1:]
    full = '--full' in a
    for c in [x for x in a if x != '--full']:
        for ch in c:
            try: d = duanzhu(ch)
            except Exception as e: d = 'ERR %s' % e
            print('=====', ch); print(d if full else d[:400])

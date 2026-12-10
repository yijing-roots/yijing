#!/usr/bin/env python3
"""Create content/chinese/<char>.md + pict/<char>-wbg.png for characters the site
font lacks, rendering the glyph from Noto Serif CJK (TC face).

  python3 -I fontpage.py CHARS [--pinyin CHAR=pinyin ...]
Skips characters that already have a page.
"""
import os, sys, argparse
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
C = os.path.join(ROOT, 'content', 'chinese')
NOTO = '/usr/share/fonts/google-noto-serif-cjk-vf-fonts/NotoSerifCJK-VF.ttc'

ap = argparse.ArgumentParser()
ap.add_argument('chars'); ap.add_argument('--pinyin', nargs='*', default=[])
a = ap.parse_args()
py = dict(p.split('=', 1) for p in a.pinyin)
# face index: find the TC face
font = None
for i in range(10):
    try:
        f = ImageFont.truetype(NOTO, 96, index=i)
    except OSError:
        break
    if 'TC' in ' '.join(f.getname()):
        font = f; break
font = font or ImageFont.truetype(NOTO, 96, index=0)
for ch in a.chars:
    md = os.path.join(C, ch + '.md')
    if os.path.exists(md):
        print('exists', ch); continue
    im = Image.new('L', (140, 140), 255)
    ImageDraw.Draw(im).text((20, 0), ch, font=font, fill=0)
    bb = ImageOps.invert(im).getbbox()
    if not bb:
        print('NO GLYPH', ch); continue
    im = im.crop((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4))
    im = im.resize((round(im.width * 64 / im.height), 64), Image.LANCZOS)
    im.save(os.path.join(C, 'pict', ch + '-wbg.png'))
    lines = ['---', 'title:', f'  en: Chinese Character {ch}', f'  pt-br: Caractere Chinês {ch}']
    if ch in py: lines.append(f'pinyin: {py[ch]}')
    lines += [f'inline_img: "/chinese/pict/{ch}-wbg.png"', '---', '']
    open(md, 'w', encoding='utf-8').write('\n'.join(lines))
    print('created', ch)

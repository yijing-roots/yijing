#!/usr/bin/env python3
"""List characters used in hexagram sources that the site site font and the OS fallback fonts all lack and that
have no content/chinese/<char>.md page (they would render as tofu), plus
wikilinks in hexagram files that point to missing pages.

  python3 -I check_chars.py [HexNN ...]
"""
import os, re, sys, glob
import pymupdf

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
C = os.path.join(ROOT, 'content')
# site font + the OS fallback fonts: only characters none of them has need an image page
FONTS = [pymupdf.Font(fontfile=f) for f in (os.path.join(C, 'assets', 'LXGWWenKaiMonoTC-Regular.ttf'),
         '/usr/share/fonts/google-noto-sans-cjk-vf-fonts/NotoSansCJK-VF.ttc',
         '/usr/share/fonts/google-droid-sans-fonts/DroidSansFallbackFull.ttf') if os.path.exists(f)]
pages = set()
for f in glob.glob(os.path.join(C, '**', '*.md'), recursive=True):
    b = os.path.basename(f)
    b = re.sub(r'(\.[a-z]{2}(-[a-z]{2})?)?\.md$', '', b)
    pages.add(b)
pats = sys.argv[1:] or ['Hex']
files = [f for f in sorted(glob.glob(os.path.join(C, 'yijing', 'hex', '*.md')))
         if any(os.path.basename(f).startswith(p) for p in pats)]
missing = {}; badlinks = {}
for f in files:
    s = open(f, encoding='utf-8').read().split('---')[1]
    for m in re.finditer(r'\[\[([^\]|]+)', s):
        if m.group(1) not in pages: badlinks.setdefault(m.group(1), set()).add(os.path.basename(f))
    s2 = re.sub(r'\[\[[^\]]+\]\]', '', s)
    for ch in s2:
        o = ord(ch)
        if (0x3400 <= o <= 0x9fff or o >= 0x20000) and not any(f.has_glyph(o) for f in FONTS) and ch not in pages:
            missing.setdefault(ch, set()).add(os.path.basename(f))
for ch, fs in sorted(missing.items()):
    print(f'NOFONT {ch} U+{ord(ch):X}: {" ".join(sorted(fs))}')
for l, fs in sorted(badlinks.items()):
    print(f'NOPAGE [[{l}]]: {" ".join(sorted(fs))}')

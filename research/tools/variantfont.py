#!/usr/bin/env python3
"""variantfont.py IANSUI.ttf OUT.ttf: the small helper font for the variant forms (2026-12-12).
LXGW WenKai TC draws some pairs of code points with one glyph (為 and 爲 both as 爲, 眞/真…).
Iansui (芫荽, same Klee One base, OFL) tells them apart: this keeps from Iansui only the members
of those pairs, among the characters of our content, and prints the css unicode-range for them.
户 is left out (Iansui draws it as a coriander leaf, on purpose). Needs FT_PATH (fontTools)."""
import sys,os,glob,collections
if os.environ.get('FT_PATH'): sys.path.insert(0,os.environ['FT_PATH'])
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.pens.recordingPen import RecordingPen
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')
SKIP={'户'}
used=set()
for f in glob.glob(R+'/content/**/*.md',recursive=True):
    used.update(c for c in open(f,encoding='utf8').read() if ord(c)>=0x3400)
def glyphs(p):
    f=TTFont(p,lazy=True); cm=f.getBestCmap(); gs=f.getGlyphSet()
    def o(c):
        pen=RecordingPen(); gs[cm[ord(c)]].draw(pen); return repr(pen.value)
    return cm,o
ca,oa=glyphs(R+'/content/assets/LXGWWenKaiMonoTC-Regular.ttf'); cb,ob=glyphs(sys.argv[1])
byg=collections.defaultdict(list)
for c in used:
    if ord(c) in ca: byg[oa(c)].append(c)
keep=set()
for cs in byg.values():
    if len(cs)>1 and all(ord(c) in cb for c in cs) and len({ob(c) for c in cs})>1:
        keep.update(c for c in cs if c not in SKIP)
keep=sorted(keep)
opt=subset.Options(); opt.layout_features=['*']; opt.name_IDs=['*']; opt.notdef_outline=False
font=TTFont(sys.argv[1]); s=subset.Subsetter(opt); s.populate(unicodes=[ord(c) for c in keep]); s.subset(font); font.save(sys.argv[2])
print(len(keep),'characters:',''.join(keep))
print('unicode-range: '+', '.join('U+%X'%ord(c) for c in keep)+';')

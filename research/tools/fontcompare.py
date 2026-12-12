#!/usr/bin/env python3
"""fontcompare.py FONT_A FONT_B [OUT.png]: compare two fonts on the CJK characters of our content
(content/**/*.md): coverage of each, and the pairs of different code points that FONT_A draws with
one glyph but FONT_B tells apart (e.g. 為/爲). With OUT.png, draws those pairs in both fonts.
Uses fontTools (set FT_PATH to an unzipped fonttools wheel) and Pillow."""
import sys,os,glob,collections
if os.environ.get("FT_PATH"): sys.path.insert(0,os.environ["FT_PATH"])
from fontTools.ttLib import TTFont
A,B=sys.argv[1],sys.argv[2]
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')
def cjk(o): return (0x2E80<=o<=0x2FFF) or (0x3000<=o<=0x9FFF) or (0x20000<=o<=0x3FFFF) or (0xFF00<=o<=0xFFEF)
cnt=collections.Counter()
for f in glob.glob(R+'/content/**/*.md',recursive=True):
    for ch in open(f,encoding='utf8').read():
        if cjk(ord(ch)): cnt[ch]+=1
def load(p):
    f=TTFont(p,lazy=True); cm=f.getBestCmap(); gs=f.getGlyphSet()
    def outline(g):
        from fontTools.pens.recordingPen import RecordingPen
        pen=RecordingPen(); gs[g].draw(pen); return repr(pen.value)
    return cm,outline
ca,oa=load(A); cb,ob=load(B)
used=set(cnt)
ina={c for c in used if ord(c) in ca}; inb={c for c in used if ord(c) in cb}
print(f'characters used: {len(used)} ({sum(cnt.values())} occurrences)')
print(f'{os.path.basename(A)}: {len(ina)} covered; {os.path.basename(B)}: {len(inb)} covered')
onlya=sorted(ina-inb,key=lambda c:-cnt[c]); onlyb=sorted(inb-ina,key=lambda c:-cnt[c])
print(f'in A only: {len(onlya)} chars, {sum(cnt[c] for c in onlya)} occurrences:', ''.join(onlya[:120]))
print(f'in B only: {len(onlyb)} chars:', ''.join(onlyb[:60]))
# same glyph in A for different code points
byg=collections.defaultdict(list)
for c in ina: byg[oa(ca[ord(c)])].append(c)
pairs=[]
for g,cs in byg.items():
    if len(cs)>1:
        bs={ob(cb[ord(c)]) for c in cs if c in inb}
        pairs.append((sorted(cs),len(bs)>1))
print(f'groups drawn alike by A: {len(pairs)}; told apart by B: {sum(1 for p in pairs if p[1])}')
print(' '.join('/'.join(cs)+('' if d else '(=)') for cs,d in sorted(pairs)))
if len(sys.argv)>3:
    from PIL import Image,ImageDraw,ImageFont
    sample=[cs for cs,d in sorted(pairs,key=lambda p:-sum(cnt[c] for c in p[0])) if d][:24]
    fa=ImageFont.truetype(A,56); fb=ImageFont.truetype(B,56); lab=ImageFont.truetype(B,22)
    W=220; H=90; im=Image.new('RGB',(W*4,H*(len(sample)//2+2)),'white'); d=ImageDraw.Draw(im)
    for k in range(2):
        d.text((k*2*W+10,10),'atual (LXGW)',fill='black',font=lab); d.text((k*2*W+W+10,10),'Iansui',fill='black',font=lab)
    for i,cs in enumerate(sample):
        x=(i%2)*2*W; y=H*(i//2+1)
        d.text((x+10,y),''.join(cs[:3]),fill='black',font=fa); d.text((x+W+10,y),''.join(cs[:3]),fill='black',font=fb)
    im.save(sys.argv[3]); print('wrote',sys.argv[3])

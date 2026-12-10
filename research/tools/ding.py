#!/usr/bin/env python3
"""ding.py HexNN mw|sh [OUTPREFIX] [--dpi N] [--pages K]
Render the pages of 丁四新《楚竹書與漢帛書〈周易〉校注》 (books/dingsixin-jiaozhu.pdf)
for one hexagram's section (mw = 帛書 part, sh = 楚竹書 part), as top/bottom halves.
Book page = 0-based PDF index - 15.  Also: ding.py --book P OUT [--dpi N] renders one book page."""
import sys, pymupdf, os
KW = "乾坤屯蒙需訟師比小畜履泰否同人大有謙豫隨蠱臨觀噬嗑賁剝復无妄大畜頤大過坎離咸恒遯大壯晉明夷家人睽蹇解損益夬姤萃升困井革鼎震艮漸歸妹豐旅巽兌渙節中孚小過既濟未濟"
NAMES = ["乾","坤","屯","蒙","需","訟","師","比","小畜","履","泰","否","同人","大有","謙","豫","隨","蠱","臨","觀","噬嗑","賁","剝","復","无妄","大畜","頤","大過","坎","離","咸","恒","遯","大壯","晉","明夷","家人","睽","蹇","解","損","益","夬","姤","萃","升","困","井","革","鼎","震","艮","漸","歸妹","豐","旅","巽","兌","渙","節","中孚","小過","既濟","未濟"]
SH = {"蒙":3,"需":7,"訟":13,"師":20,"比":27,"大有":35,"謙":37,"豫":41,"隨":49,"蠱":54,"復":58,"无妄":59,"大畜":65,"頤":74,"咸":81,"恒":87,"遯":92,"睽":97,"蹇":105,"解":110,"夬":114,"姤":121,"萃":127,"困":131,"井":135,"革":145,"艮":149,"漸":155,"豐":160,"旅":167,"渙":171,"小過":178,"既濟":180,"未濟":183,"_end":187}
MW = {"乾":187,"否":197,"遯":201,"履":205,"訟":210,"同人":214,"无妄":217,"姤":220,"艮":224,"大畜":228,"剝":232,"損":238,"蒙":243,"賁":249,"頤":253,"蠱":257,"坎":261,"需":271,"比":274,"蹇":278,"節":281,"既濟":284,"屯":290,"井":298,"震":303,"大壯":310,"豫":316,"小過":321,"歸妹":327,"解":336,"豐":340,"恒":348,"坤":351,"泰":358,"謙":364,"臨":366,"師":369,"明夷":373,"復":380,"升":386,"兌":390,"夬":393,"萃":399,"咸":404,"困":408,"革":413,"隨":416,"大過":419,"離":424,"大有":431,"晉":435,"旅":441,"睽":445,"未濟":450,"噬嗑":454,"鼎":459,"巽":464,"小畜":469,"觀":475,"漸":479,"中孚":484,"渙":490,"家人":494,"益":499,"_end":505}
OFF = 15
def render(d, book, out, dpi):
    pg = d[book + OFF]; r = pg.rect
    for half, (y0, y1) in (("t", (0.03, 0.53)), ("b", (0.47, 0.97))):
        pg.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY,
                      clip=pymupdf.Rect(r.width*0.05, r.height*y0, r.width*0.95, r.height*y1)).save(f"{out}-{book}{half}.png")
def main():
    a = sys.argv[1:]
    dpi = 130
    if "--dpi" in a: i = a.index("--dpi"); dpi = int(a[i+1]); del a[i:i+2]
    npages = None
    if "--pages" in a: i = a.index("--pages"); npages = int(a[i+1]); del a[i:i+2]
    d = pymupdf.open(os.path.join(os.path.dirname(__file__), "..", "..", "srcmat", "books", "dingsixin-jiaozhu.pdf"))
    if a[0] == "--book":
        render(d, int(a[1]), a[2], dpi); return
    n = int(a[0].replace("Hex", "")); name = NAMES[n-1]; tab = MW if a[1] == "mw" else SH
    if name not in tab: print("no", a[1], "section for", name); return
    start = tab[name]; nxt = min([p for p in tab.values() if p > start])
    out = a[2] if len(a) > 2 else f"ding-{a[0]}-{a[1]}"
    pages = range(start, nxt if npages is None else min(nxt, start+npages))
    for p in pages: render(d, p, out, dpi)
    print(name, a[1], "book pages", start, "-", nxt-1, "->", out)
main()

import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', 'tools')); import srcnames
import sys, os, json
sys.path.insert(0,'/home/machina/.claude/jobs/093c431c/tmp/scripts')
from pages import P, where, PDFPAGE
from data import D
C='/src/compartilhado/iching/content/chinese'
H=json.load(open('/home/machina/.claude/jobs/093c431c/tmp/hist.json'))
PY={4:'méng',9:'xiǎo xù',10:'lǚ',11:'tài',13:'tóng rén',14:'xiǎo yǒu',17:'suí',18:'gǔ',19:'lín',21:'shì',22:'bì',
 24:'fù',25:'wú wàng',26:'dà xù',27:'yí',28:'dà guò',31:'xián',32:'héng',34:'dà zhuàng',35:'jìn',36:'míng yí',37:'sàn',
 38:'kuí',40:'xiè',41:'sǔn',42:'yì',43:'guài',44:'gòu',45:'cuì',46:'shēng',49:'gé',53:'jiàn',54:'guī mèi',56:'lǚ',
 59:'huàn',62:'xiǎo guò',64:'jì'}
ORD=['1º','2º','3º','4º','5º','6º','7º']
IR={'2','5','8'}
DBN={'jg':'Ossos oraculares (dinastia Shang)','jw':'Bronze (dinastia Zhou)','ch':'Escrita de Chu (Reinos Combatentes)'}
ALT={'jg':'ossos oraculares','jw':'bronze','ch':'escrita de Chu'}
for h,(x,rec,_) in sorted(P.items()):
    d=D[h]; k,i=where(h); pg=PDFPAGE[k]; hx='Hex%02d'%h
    stub=f"""---
title:
  en: {x} for {rec} (Tsinghua Bie Gua)
pinyin: {PY[h]}
inline_img: "/chinese/pict/{x}-tsi-transcr-wbg.png"
---
"""
    L=[f"---\ntitle: {x} por {rec} (manuscrito de Tsinghua)\n---",
       f"O nome do [[{hx}]] ({rec}) no [[Tsinghua Biegua]] (o 《別卦》 das tiras de Tsinghua, c. 300 AEC): tira {k}, {ORD[i-1]} nome da tira.",
       "",f"![Manuscrito](/chinese/pict/{x}-tsi-original.png)","","::: figcaption",
       f"[[Tsinghua IV]] \\[p.{pg} do PDF, fotos ampliadas, tira {k}, {ORD[i-1]} nome]","::: "[:-1]]
    if k in IR:
        L+=["",f"![Manuscrito, foto infravermelha](/chinese/pict/{x}-tsi-ir-original.png)","","::: figcaption",
            f"[[Tsinghua IV]] \\[p.{pg} do PDF, a mesma tira em foto infravermelha]",":::"]
    L+=["","## Fatos",f"* Os editores do [[Tsinghua IV]] imprimem esta forma e a leem {rec}:","",
        f"  ![Transcrito](/chinese/pict/{x}-tsi-transcr-wbg.png) — [[Tsinghua IV]] (p.142 do PDF)",""]
    L.append("* **Composição:** "+d['comp'][0])
    L+=d['comp'][1:]
    if d.get('foto'): L.append("* **Na foto:** "+d['foto'].replace('Na foto, o','O').replace('Na foto, a','A').replace('Na foto, à','À').replace('Na foto, ',''))
    if d.get('extra'): L.append("* "+d['extra'])
    n=d.get('note')
    if n: L.append(f"* Na nota {n} dos editores ([[Tsinghua IV]], pp.142-146 do PDF): "+d['notetext'])
    else: L.append("* "+d['notetext'])
    L.append(f"* Os outros textos: veja o [[{hx}]], onde os nomes estão lado a lado.")
    L+=["","### Formas antigas","Imagens do [[Xiaoxuetang]] (a primeira forma de cada tipo de escrita que ele lista; não é uma seleção de todas as variantes).",""]
    for c in d['hist']:
        r=H.get(c,{})
        imgs=[t for t in ('jg','jw','ch') if t in r]
        if not imgs: L.append(f"* {c}: o [[Xiaoxuetang]] não dá formas antigas com este caractere (podem estar sob outro)."); continue
        L.append(f"* {c}:")
        for t in imgs:
            name,src,cnt=r[t]; src=src.replace('','').strip()
            L.append(f"    * {DBN[t]}: ![{ALT[t]}](/chinese/pict/hist/{name}) — [[Xiaoxuetang]], {src} ({cnt} {'forma' if cnt==1 else 'formas'} no total).")
        if r.get('sw'): L.append(f"    * {r['sw']}")
    L+=["","### Na literatura",f"* [[Tsinghua IV]]"+(f", nota {n}" if n else "")+": "+d['ed'].replace('(Editores) ','')+" Ainda não lemos outros estudos sobre esta forma.",
        "","## Interpretações"]
    if d.get('ours'): L.append("* "+d['ours']+" (interpretação nossa)")
    else: L.append("* Nenhuma ainda.")
    open(f'{C}/usage/{x}-tsi.md','w').write(stub)
    open(f'{C}/usage/{x}-tsi.pt-br.md','w').write(srcnames.convert('\n'.join(L)+'\n'))  # 說文 -> [[Shuowen Jiezi]]…
print('ok')

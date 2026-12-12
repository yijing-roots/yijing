import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', 'tools')); import srcnames
import sys,os,re
sys.path.insert(0,'/home/machina/.claude/jobs/093c431c/tmp/scripts')
from pages import P
C='/src/compartilhado/iching/content/chinese/pict'
SAME="É a mesma forma que os editores do [[Tsinghua IV]] imprimem (comparada por nós, em tamanho pequeno)."
M={}
for l in open('/tmp/old.txt'):
    h,o=l.split(); M.setdefault(o,[]).append(int(h))
for o,hs in M.items():
    if o in ('unk-char-mang','𰠄','𰻇'): continue
    md=open(f'{C}/{o}.md').read()
    t=re.search(r'pt-br:\s*(.+)',md); t=t.group(1).strip() if t else re.search(r'en:\s*(.+)',md).group(1).strip()
    hexes=' e '.join(f'[[Hex{h:02d}]]' for h in hs)
    L=[f'---\ntitle: {t}\n---',
       f'Forma impressa por [[Unearthing the Changes]] para o nome do {hexes} no [[Tsinghua Biegua]] (as tiras de Tsinghua).','']
    if o=='unk-char-shi':
        L.append('É o caractere 帀 (U+5E00), o mesmo que os editores do [[Tsinghua IV]] imprimem; desde 2026-12-10 o nome do [[Hex07]] no [[Tsinghua Biegua]] é escrito 帀. O 歸藏 de 王家臺 (fonte wj) também usa esta página.')
    elif o=='unk-char-lü':
        L.append('Esta forma está errada para o [[Hex10]]: é a mesma que [[Unearthing the Changes]] dá para o [[Hex27]] (頤, veja [[unk-char-yi]]). Os editores do [[Tsinghua IV]] imprimem 𩕎 (a forma antiga de 履 no 說文), e a foto da tira 1 concorda com eles: veja [[𩕎-tsi]].')
    elif o=='unk-char-gui':
        L.append('É só a primeira parte do 合文 (dois caracteres num só bloco): 歸 escrito com 辶. Na tira, 歸 e 妹 estão juntos, com a marca ＝: veja [[⿱⿺辶⿰𠂤帚妹-tsi]], com a foto.')
    elif o in ('unk-char-guo','unk-char-cang','unk-char-yi-2'):
        L.append('É a mesma forma que a dos editores do [[Tsinghua IV]], mas só uma parte do 合文 (dois caracteres num só bloco, com a marca ＝): na tira, a outra parte ('+{'unk-char-guo':'大 ou 少','unk-char-cang':'大','unk-char-yi-2':'亡'}[o]+') está no mesmo bloco. A foto, a nota dos editores e a composição estão em '+', '.join(f'[[{P[h][0]}-tsi]]' for h in hs)+'.')
    else:
        L.append(SAME+' A foto da tira, a nota dos editores e a composição estão em '+', '.join(f'[[{P[h][0]}-tsi]]' for h in hs)+'.')
    open(f'{C}/{o}.pt-br.md','w').write(srcnames.convert('\n'.join(L)+'\n'))  # 說文 -> [[Shuowen Jiezi]]…
    print(o, hs)

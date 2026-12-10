"""xangai_page.py > 'content/sources/Unearthing the Changes - Xangai.pt-br.md': Shaughnessy's Shanghai text vs ours, with differences. Run from the repo root."""
import json, re, os, sys, difflib, glob
import yaml
# Shaughnessy's values (field 'sh') from srcmat/sh_shaughnessy.json; ours (field 'sh2' here) re-read from the hexagram pages.
E = json.load(open('srcmat/sh_shaughnessy.json'))
for e in E:
    y = yaml.safe_load(open('content/yijing/hex/%s.md' % e['page']).read().split('---')[1])
    e['sh2'] = ((y.get(e['field']) or {}).get('sources') or {}).get('sh')
def tok(s):
    s = (s or '').replace('\n', '')
    return [t for t in re.findall(r'\[\[[^\]]+\]\]|\S', s)]
# PUA -> usage page it stands for (same form)
same = {}
for f in glob.glob('content/chinese/usage/*.md'):
    if f.endswith('.pt-br.md'): continue
    m = re.search(r'inline_img: "/chinese/pict/(.)-wbg', open(f).read())
    if m and 0xE000 <= ord(m.group(1)) <= 0xF8FF: same.setdefault(m.group(1), set()).add(os.path.basename(f)[:-3])
for f in glob.glob('content/chinese/custom/*.pt-br.md') + glob.glob('content/chinese/*.pt-br.md'):
    c = os.path.basename(f)[0]
    if not 0xE000 <= ord(c) <= 0xF8FF: continue
    t = open(f).read()
    for m in re.finditer(r'(?:mesmo caractere|mesma forma)([^.]*)', t):
        for l in re.findall(r'\[\[([^\]]+)\]\]', m.group(1)):
            if not l.startswith(('Hex', 'Shangbo')): same.setdefault(c, set()).add(l)
def base(x):
    if x.startswith('[[') and x.endswith(']]'):
        x = x[2:-2]; x = x[:-3] if x.endswith('-sh') else x
    return x
def eq(a, b):
    if a == b or base(a) == base(b): return True
    for x, y in ((a, b), (b, a)):
        if len(x) == 1 and y.startswith('[['): 
            if y[2:-2] in same.get(x, ()): return True
    return False
class T(str):
    def __eq__(s, o): return eq(str(s), str(o))
    def __hash__(s): return 0
rows = []; ndiff = 0
for e in E:
    if e['sh'] is None: continue
    a = [T(x) for x in tok(e['sh'])]; b = [T(x) for x in tok(e['sh2'])]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    d = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        x = ''.join(a[i1:i2]) or '—'; y = ''.join(b[j1:j2]) or '—'
        d.append(f'{x} → {y}')
    rows.append((e, d)); ndiff += bool(d)
print(len(rows), 'with sh;', ndiff, 'differ', file=sys.stderr)
FN = {'name': 'nome', 'zhouyi': 'texto'}
out = ['---', 'title: A transcrição de Shaughnessy do manuscrito de Xangai', '---',
 'Até 2026-12-08, as páginas dos hexagramas mostravam duas transcrições do Manuscrito de Xangai: a de [[Unearthing the Changes]], de Edward L. Shaughnessy (2014), e a nossa, feita a partir da foto e da impressão dos editores do [[Shangbo III]]. Agora mostram só a nossa, como fazemos com o Manuscrito de Mawangdui. As leituras de Shaughnessy ficam aqui, linha por linha, e nas páginas de uso dos caracteres.',
 '',
 'Para cada linha: o texto de Shaughnessy, o nosso, e as diferenças (Shaughnessy → nosso). Não contamos como diferença um caractere de uso privado de Shaughnessy que tem a mesma forma que o caractere da nossa página de uso. Muitas diferenças são só de grafia: Shaughnessy escreve 其 onde os editores imprimem (e nós escrevemos) 丌, e escreve 𥝢 onde os editores imprimem 利 (desde 2026-12-10 nós também escrevemos 𥝢, a forma da tira; veja [[𥝢-sh]]), e às vezes escreve texto onde nós marcamos uma perda (…), ou não marca a perda. Os espaços do texto dele foram ignorados; o sinal / que ele às vezes escreve entre os caracteres aparece aqui como diferença (não conferimos o que ele marca; talvez o fim de uma tira).', '']
cur = None
for e, d in rows:
    hx = e['page'][:5]
    if hx != cur: out += ['', f'## [[{hx}]]', '']; cur = hx
    p = e['page']; lab = f'[[{p}]]' + (f' ({FN.get(e["field"], e["field"])})' if e['field'] != 'zhouyi' or p == hx else '')
    out.append(f'* {lab}')
    out.append(f'    * Shaughnessy: {"".join(tok(e["sh"]))}')
    out.append(f'    * Nosso: {"".join(tok(e["sh2"]))}')
    out.append('    * ' + ('Diferenças: ' + '; '.join(d) if d else 'Sem diferenças.'))
print('\n'.join(out))

#!/usr/bin/env python3
"""addforms.py: add a second reference (zi.tools or 小學堂) to a "Formas antigas" section.

  addforms.py zt C [ID ...] [--as S]   save zi.tools forms of C (default: one oracle bone (賓組 first), the oldest
                                       bronze, one Chu slip, one Qin/Han slip) to content/chinese/pict/hist/C-ID-wbg.png
                                       and print the markdown sub-bullets (--as S: the forms are shown for S)
  addforms.py xxt C [DB:N ...]         same for 小學堂 (DB = jg, jw, ch, qi); default: jg 賓組 first, the oldest
                                       non-rubbing bronze, ch 0, qi 0
  addforms.py sheet OUT.png FILE ...   the images side by side with their names, to check them by eye
  addforms.py merge PAGE C SRC         insert the lines printed by `zt`/`xxt` for C (read from stdin) into the
                                       bullet "* C:" of PAGE's Formas antigas, ordered by script (oracle bones,
                                       bronzes, Chu, Qin, Han, the rest), and name SRC in the section's first line
Only the character is sent to the sites (through zt.py / xxt.py)."""
import sys, os, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import charpage as cp
R = cp.R; HIST = cp.HIST; T = os.path.join(R, 'research/tools')

def zt_list(c):
    out = subprocess.run([sys.executable, os.path.join(T, 'zt.py'), c], capture_output=True, text=True, timeout=200).stdout
    fs = []
    for l in out.splitlines():
        m = re.match(r'\s+(jiaguwen|jinwen|chujian|qinjian|hanjian|chuanchao)\s+(\S+)\s+(\S+)\s+(.*)', l)
        if m: fs.append((m.group(1), m.group(2), m.group(3), [x.strip() for x in m.group(4).split('/')]))
    return fs

DYN = {'東漢': 'Han do Leste', '宋': 'dinastia Song', '唐': 'dinastia Tang', '漢': 'dinastia Han', '明': 'dinastia Ming', '清': 'dinastia Qing'}
HEAD = {'chuanchao': 'Forma transmitida', 'jiaguwen': 'Ossos oraculares', 'jinwen': 'Bronze', 'chujian': 'Tiras de Chu', 'qinjian': 'Tiras de Qin', 'hanjian': 'Tiras de Han'}
def zt_line(f, c, q=None):
    q = q or c
    k, i, ch, p = f
    w = p[-1]
    if k == 'jiaguwen': d = (cp.OBI.get(w, w)) if w != '西周' else cp.OBI[w]
    elif k == 'jinwen': d = cp.BRONZE.get(w, w)
    elif k == 'chuanchao': d = f"{p[2]}, {DYN.get(p[1], p[1])}"
    else: d = w + (', ' + cp.SLIP[w] if w in cp.SLIP else '')
    other = f', forma de {ch}' if ch != c else ''
    fn = f'{q}-{i}-wbg.png'
    p_ = os.path.join(HIST, fn)
    if not os.path.exists(p_):
        subprocess.run([sys.executable, os.path.join(T, 'zt.py'), '--save', q, i, p_], capture_output=True, timeout=200)
    return f'    * {HEAD[k]} ({d}{other}): ![{cp.KIND.get(k, ("forma transmitida",))[0]}](/chinese/pict/hist/{fn}) — [[Zi Tools]] {i}.'

XHEAD = {'jiaguwen': ('ossos oraculares', 'Ossos oraculares'), 'jinwen': ('bronze', 'Bronze'),
         'chuwenzi': ('escrita de Chu', 'Escrita de Chu'), 'qinwenzi': ('escrita de Qin', 'Escrita de Qin')}
DB = {'jg': 'jiaguwen', 'jw': 'jinwen', 'ch': 'chuwenzi', 'qi': 'qinwenzi'}
def xxt_line(c, db, k):
    import xxt
    fs = xxt.forms(c, db); code, font, l = fs[k]
    rub = xxt.rubbing(code, font)
    fn = f'{c}-xxt-{cp.CODE[db]}{k}' + ('' if rub else '-wbg') + '.png'
    p = os.path.join(HIST, fn)
    if not os.path.exists(p):
        subprocess.run([sys.executable, os.path.join(T, 'xxt.py'), '--save', c, db, str(k), p], capture_output=True, timeout=300)
    alt, head = XHEAD[db]
    if db == 'jiaguwen':
        g = [x for x in l.split() if x.endswith('組')]
        d = 'Shang, ' + cp.OBI[g[0]] if g and g[0] in cp.OBI else 'Shang'
    elif db == 'jinwen':
        m = re.search(r'(商|西周|春秋|戰國)\S*', l)
        s = m.group(0) if m else ''
        d = cp.BRONZE['商'] if re.fullmatch(r'商(代)?(晚期)?', s) else cp.BRONZE.get(s, s)
        d = d or 'Shang ou Zhou'
    else:
        tab = cp.CHU if db == 'chuwenzi' else cp.QIN
        d = next((v for k2, v in tab if l.startswith(k2)), 'séc. IV-III AEC' if db == 'chuwenzi' else 'séc. III AEC')
    return f'    * {head} ({d}): ![{alt}](/chinese/pict/hist/{fn}) — [[Xiaoxuetang]], {l}.'

def xxt_default(c):
    import xxt
    sel = []
    jg = xxt.forms(c, 'jiaguwen')
    if jg: sel.append(('jiaguwen', next((k for k, f in enumerate(jg) if '賓組' in f[2]), 0)))
    jw = xxt.forms(c, 'jinwen')
    if jw:
        ok = [k for k, f in enumerate(jw) if not xxt.rubbing(f[0], f[1])]
        order = ['商', '西周早期', '西周中期', '西周', '西周晚期', '春秋早期', '春秋', '春秋中期', '春秋晚期', '戰國早期', '戰國', '戰國中期', '戰國晚期']
        def rk(k):
            m = re.search(r'(商|西周|春秋|戰國)\S*', jw[k][2]); s = m.group(0) if m else ''
            s = '商' if s.startswith('商') else s
            return order.index(s) if s in order else 99
        if ok: sel.append(('jinwen', sorted(ok, key=rk)[0]))
    for db in ('chuwenzi', 'qinwenzi'):
        if xxt.forms(c, db): sel.append((db, 0))
    return sel

RANK = [('Ossos oraculares', 0), ('Bronze', 1), ('Selo', 2), ('Pactos', 2), ('Escrita de Chu', 3), ('Tiras de Chu', 3), ('Tiras de bambu de Chu', 3),
        ('Seda de Chu', 3), ('Escrita de Qin', 4), ('Tiras de Qin', 4), ('Tiras de bambu de Qin', 4), ('Tiras de Han', 5), ('Tiras Han', 5),
        ('Tiras de bambu de Han', 5), ('Estela', 6), ('Forma transmitida', 8), ('《說文》', 9)]
BRANK = ['Shang', 'dinastia Shang', 'Zhou do Oeste, período inicial', 'Zhou do Oeste inicial', 'Zhou do Oeste, período médio', 'Zhou do Oeste',
         'dinastia Zhou', 'Zhou do Oeste, período final', 'Primaveras e Outonos', 'Primavera e Outono', 'Reinos Combatentes']
def rank(line):
    s = line.strip()[2:]
    r = next((v for k, v in RANK if s.startswith(k)), 9)
    sub = 0
    if r == 1:
        m = re.match(r'Bronze \(([^)]*)\)', s)
        if m: sub = next((i for i, k in enumerate(BRANK) if m.group(1).startswith(k)), 50)
    return (r, sub)

def merge(page, c, src, new):
    t = open(page, encoding='utf-8').read()
    a = t.index('### Formas antigas'); b = t.find('\n#', a + 5); b = len(t) if b < 0 else b
    sec = t[a:b].split('\n')
    i = next(k for k, l in enumerate(sec) if re.match(r'\* ' + re.escape(c) + r'(:| \()', l))
    j = i + 1
    while j < len(sec) and sec[j].startswith('    '): j += 1
    head = sec[i]
    if not head.rstrip().endswith(':'):   # "* C: none found" -> becomes a header
        head = '* ' + c + ':'
        sub = ['    * ' + sec[i][2 + len(c) + 1:].strip()] if src == 'Zi Tools' and 'Xiaoxuetang' in sec[i] else []
        sub = [re.sub(r'^    \* o (\[\[Xiaoxuetang\]\]) não dá formas antigas com este caractere.*', r'    * O \1 não tem formas antigas deste caractere.', s) for s in sub]
    else:
        sub = sec[i + 1:j]
    forms = [l for l in sub if '![' in l]; rest = [l for l in sub if '![' not in l]
    forms = sorted(forms + new, key=rank)
    sec[i:j] = [head] + forms + rest
    for k in range(1, 3):
        if k < len(sec) and sec[k].startswith('Imagens do') and f'[[{src}]]' not in sec[k]:
            sec[k] = re.sub(r'^Imagens do (\[\[[^]]+\]\])', rf'Imagens do \1 e do [[{src}]]', sec[k])
            sec[k] = sec[k].replace(' (a primeira forma de cada tipo de escrita que ele lista; não é uma seleção de todas as variantes)', '')
    t = t[:a] + '\n'.join(sec) + t[b:]
    open(page, 'w', encoding='utf-8').write(t)

ZKIND = {0: ['jiaguwen'], 1: ['jinwen'], 3: ['chujian'], 4: ['qinjian', 'hanjian'], 5: ['qinjian', 'hanjian']}
ALT = {'恆': ['亙', '恒'], '繫': ['毄'], '繁': ['緐']}
def fill(page):
    """zi.tools forms for every "* C:" bullet of a 小學堂-only Formas antigas: the scripts not yet shown."""
    t = open(page, encoding='utf-8').read()
    a = t.index('### Formas antigas'); b = t.find('\n#', a + 5); b = len(t) if b < 0 else b
    sec = t[a:b].split('\n')
    chars = [m.group(1) for l in sec for m in [re.match(r'\* (\S)(?::| \()', l)] if m]
    report = []
    for c in chars:
        i = next(k for k, l in enumerate(sec) if re.match(r'\* ' + re.escape(c) + r'(:| \()', l))
        j = i + 1
        while j < len(sec) and sec[j].startswith('    '): j += 1
        have = {rank(l)[0] for l in sec[i + 1:j] if '![' in l}
        fs = [(f, q) for q in [c] + ALT.get(c, []) for f in zt_list(q)]
        new = []
        for r in (0, 1, 3, 4):
            if r in have or (r == 4 and 5 in have): continue
            cand = [(f, q) for f, q in fs if f[0] in ZKIND[r]]
            if not cand: continue
            if r == 0: f = next((x for x in cand if x[0][3][-1] == '賓組'), cand[0])
            elif r == 1:
                order = list(cp.BRONZE); f = sorted(cand, key=lambda x: order.index(x[0][3][-1]) if x[0][3][-1] in order else 99)[0]
            elif r == 3: f = next((x for x in cand if x[0][3][-1] in ('郭店', '上博', '清華')), cand[0])
            else: f = next((x for x in cand if x[0][3][-1] in ('睡虎地', '馬王堆')), cand[0])
            new.append(zt_line(f[0], c, f[1]))
        if not new:
            cand = [(f, q) for f, q in fs if f[0] in ('jiaguwen', 'jinwen', 'chujian', 'qinjian', 'hanjian')]
            if cand:   # every script already shown: one more form, the oldest zi.tools has
                f = sorted(cand, key=lambda x: ['jiaguwen', 'jinwen', 'chujian', 'qinjian', 'hanjian'].index(x[0][0]))[0]
                new.append(zt_line(f[0], c, f[1]))
            else:
                cc = [(f, q) for f, q in fs if f[0] == 'chuanchao']
                f = next((x for x in cc if '說文' in x[0][3][-1]), cc[0] if cc else None)
                if f: new.append(zt_line(f[0], c, f[1]))
        report.append((c, len(new)))
        if new: merge(page, c, 'Zi Tools', new)
        t = open(page, encoding='utf-8').read()
        a = t.index('### Formas antigas'); b = t.find('\n#', a + 5); b = len(t) if b < 0 else b
        sec = t[a:b].split('\n')
    return report

CHEAD = [('jiaguwen', 'Ossos oraculares', 'Shang, c. 1250-1046 AEC'), ('jinwen', 'Bronzes', 'Shang e Zhou, c. 1200-221 AEC'),
         ('chujian', 'Tiras de bambu e seda de Chu', 'séc. V-III AEC'), ('qinjian', 'Tiras de bambu de Qin', 'séc. III AEC'),
         ('hanjian', 'Tiras de bambu de Han', 'séc. II AEC'), ('chuanchao', 'Formas transmitidas', 'dicionários e inscrições posteriores')]
def char_lab(f, c):
    k, i, ch, p = f; w = p[-1]
    if k == 'jiaguwen': d = cp.OBI.get(w, w)
    elif k == 'jinwen': d = ', '.join(cp.SHORT.get(w, (w,)))
    elif k == 'chuanchao': d = f"{p[2]}, {DYN.get(p[1], p[1])}"
    else: d = w + (', ' + cp.SLIP[w] if w in cp.SLIP else '')
    return d + (f', forma de {ch}' if ch != c else '')
def charfill(page, c):
    """character pages (charpage.py format): one zi.tools form per script, appended to the script's bullet."""
    fs = zt_list(c)
    sel = {}
    for k, _, _ in CHEAD:
        cand = [f for f in fs if f[0] == k]
        if not cand: continue
        if k == 'jiaguwen': f = next((x for x in cand if x[3][-1] == '賓組'), cand[0])
        elif k == 'jinwen':
            order = list(cp.BRONZE); f = sorted(cand, key=lambda x: order.index(x[3][-1]) if x[3][-1] in order else 99)[0]
        elif k == 'chujian': f = next((x for x in cand if x[3][-1] in ('郭店', '上博', '清華')), cand[0])
        elif k == 'qinjian': f = next((x for x in cand if x[3][-1] == '睡虎地'), cand[0])
        elif k == 'chuanchao': f = next((x for x in cand if '說文' in x[3][-1]), cand[0])
        else: f = cand[0]
        sel[k] = f
    if any(k in sel for k in ('jiaguwen', 'jinwen', 'chujian', 'qinjian', 'hanjian')): sel.pop('chuanchao', None)
    if 'qinjian' in sel: sel.pop('hanjian', None)
    t = open(page, encoding='utf-8').read()
    a = t.index('### Formas antigas'); b = t.find('\n#', a + 5); b = len(t) if b < 0 else b
    sec = t[a:b].rstrip('\n').split('\n')
    if not sel:
        sec.append(f'* O [[Zi Tools]] não tem formas antigas de {c}.')
    for n, (k, head, per) in enumerate(CHEAD):
        if k not in sel: continue
        f = sel[k]
        fn = f'{c}-{f[1]}-wbg.png'; pth = os.path.join(HIST, fn)
        if not os.path.exists(pth):
            subprocess.run([sys.executable, os.path.join(T, 'zt.py'), '--save', c, f[1], pth], capture_output=True, timeout=200)
        alt = cp.KIND.get(k, ('forma transmitida',))[0]
        item = f'![{alt}](/chinese/pict/hist/{fn}) {char_lab(f, c)} ([[Zi Tools]] {f[1]})'
        end = next((j for j, l in enumerate(sec) if j > 0 and l.startswith('* ') and ('(forma de' in l or not l.startswith('* **'))), len(sec))
        while end > 1 and not sec[end - 1].strip(): end -= 1
        i = next((j for j, l in enumerate(sec[:end]) if l.startswith(f'* **{head}** (') and '(forma de' not in l), None)
        if i is not None and i + 1 < len(sec) and sec[i + 1].startswith('    * '):
            sec[i] = re.sub(r'do \[\[Xiaoxuetang\]\]\):$', 'do [[Xiaoxuetang]]; 1 do [[Zi Tools]]):', sec[i])
            sec[i + 1] += ' · ' + item
        else:   # a new bullet, before the first bullet of a later script (or before the CUHK / other lines)
            later = [h for _, h, _ in CHEAD[n + 1:]]
            j = next((j for j, l in enumerate(sec[:end]) if any(l.startswith(f'* **{h}**') for h in later)), None)
            if j is None:
                j = end
                while j > 1 and not sec[j - 1].startswith(('* **', '    * ')): j -= 1
                if end < len(sec) and sec[end].startswith('* ') and j <= 1: j = end if any(l.startswith('* **') and '(forma de' not in l for l in sec[1:end]) else 1
            sec[j:j] = [f'* **{head}** ({per}; 1 forma do [[Zi Tools]]):', '    * ' + item]
    t = t[:a] + '\n'.join(sec) + '\n' + t[b:]
    open(page, 'w', encoding='utf-8').write(t)
    return sorted(sel)

def compfill(page, x):
    """the same for the bullets "* **Script** (forma de X) (...)" of a component X."""
    fs = zt_list(x); sel = {}
    for k in ('jiaguwen', 'jinwen', 'chujian', 'qinjian', 'hanjian'):
        cand = [f for f in fs if f[0] == k]
        if cand: sel[k] = next((f for f in cand if f[3][-1] in ('賓組', '郭店', '上博', '睡虎地')), cand[0])
    if 'qinjian' in sel: sel.pop('hanjian', None)
    t = open(page, encoding='utf-8').read()
    a = t.index('### Formas antigas'); b = t.find('\n#', a + 5); b = len(t) if b < 0 else b
    sec = t[a:b].rstrip('\n').split('\n')
    tag = f'(forma de {x})'
    for n, (k, head, per) in enumerate(CHEAD):
        if k not in sel: continue
        f = sel[k]; fn = f'{x}-{f[1]}-wbg.png'; pth = os.path.join(HIST, fn)
        if not os.path.exists(pth):
            subprocess.run([sys.executable, os.path.join(T, 'zt.py'), '--save', x, f[1], pth], capture_output=True, timeout=200)
        item = f'![{cp.KIND[k][0]}](/chinese/pict/hist/{fn}) {char_lab(f, x)} ([[Zi Tools]] {f[1]})'
        rows = [j for j, l in enumerate(sec) if l.startswith('* **') and tag in l]
        i = next((j for j in rows if sec[j].startswith(f'* **{head}** ')), None)
        if i is not None:
            sec[i] = re.sub(r'do \[\[Xiaoxuetang\]\]\):$', 'do [[Xiaoxuetang]]; 1 do [[Zi Tools]]):', sec[i])
            sec[i + 1] += ' · ' + item
        else:
            later = [h for _, h, _ in CHEAD[n + 1:]]
            j = next((j for j in rows if any(sec[j].startswith(f'* **{h}** ') for h in later)), None)
            if j is None:
                j = rows[-1] + 1
                while j < len(sec) and sec[j].startswith('    '): j += 1
            sec[j:j] = [f'* **{head}** {tag} ({per}; 1 forma do [[Zi Tools]]):', '    * ' + item]
    t = t[:a] + '\n'.join(sec) + '\n' + t[b:]
    open(page, 'w', encoding='utf-8').write(t)
    return sorted(sel)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'zt':
        args = sys.argv[2:]; show = None
        if '--as' in args: k = args.index('--as'); show = args[k + 1]; del args[k:k + 2]
        c, ids = args[0], args[1:]
        fs = zt_list(c)
        sel = [f for i in ids for f in fs if f[1] == i] if ids else cp.pick(c, fs)
        for f in sel: print(zt_line(f, show or c, c))
    elif cmd == 'xxt':
        c = sys.argv[2]
        sel = [(DB[x.split(':')[0]], int(x.split(':')[1])) for x in sys.argv[3:]] or xxt_default(c)
        for db, k in sel: print(xxt_line(c, db, k))
    elif cmd == 'sheet':
        from PIL import Image, ImageDraw, ImageFont
        fnt = ImageFont.truetype(subprocess.run(['fc-match', '-f', '%{file}', ':lang=zh-tw'], capture_output=True, text=True).stdout, 11)
        ims = [(os.path.basename(f), Image.open(f).convert('L')) for f in sys.argv[3:]]
        W = 8; cw, ch = 130, 100
        s = Image.new('L', (W * cw, ((len(ims) + W - 1) // W) * ch), 255); d = ImageDraw.Draw(s)
        for k, (n, a) in enumerate(ims):
            a.thumbnail((110, 72)); x, y = (k % W) * cw, (k // W) * ch
            s.paste(a, (x + 5, y + 2)); d.text((x + 2, y + 80), n[:20], font=fnt, fill=0)
        s.save(sys.argv[2])
    elif cmd == 'charfill':
        for c in sys.argv[2:]: print(c, charfill(os.path.join(R, 'content/chinese', c + '.pt-br.md'), c))
    elif cmd == 'compfill':
        c = sys.argv[2]
        for x in sys.argv[3:]: print(c, x, compfill(os.path.join(R, 'content/chinese', c + '.pt-br.md'), x))
    elif cmd == 'fill':
        for pg in sys.argv[2:]: print(pg, fill(pg))
    elif cmd == 'merge':
        merge(sys.argv[2], sys.argv[3], sys.argv[4], [l.rstrip('\n') for l in sys.stdin if l.strip()])

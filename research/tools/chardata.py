#!/usr/bin/env python3
"""chardata.py: the data of the "Formas antigas" blocks of the character pages, for the generator.

usage: chardata.py [--no-save] [C...]   (re)write the entries of C... (default: every page with a marker) in
                                        research/chardata/forms.json, saving the images not yet in
                                        content/chinese/pict/hist (--no-save: do not fetch them)
       chardata.py --check              list the pages with a @FORMS@ marker that have no entry, the entries
                                        whose page has no marker, and the images an entry names that are missing

The character pages (content/chinese/C.pt-br.md / C.en.md) have marker lines that the generator fills at build
time (generator/src/view/charblocks.rs): @FORMS@ (the old forms of C), @FORMS:X@ (those of the component X),
@ZHOUYI@ (C in the received Zhouyi and in the variants of the hexagram files) and @TEXTS@ (how many times C is in
research/texts, per period). @ZHOUYI@ and @TEXTS@ come from files in git; the forms come from sites, cached on
our machine only (srcmat/web/xxt for 小學堂, srcmat/.tmp/chars/C.cuhk for the CUHK Lexis, zi.tools through zt.py),
so this script (run only when fetching) writes what the pages show into research/chardata/forms.json:
references, labels and image names, never the sites' prose.

forms.json: one line per character, {"C": {"f": BULLETS, "cuhk": {...}, "comp": {"X": BULLETS}}}:
  BULLETS  [{"k": KIND, "of": "X" (the forms are of another character), "x": [shown, total] (小學堂 bullet),
             "i": ITEMS}], KIND a zi.tools script (jiaguwen jinwen chujian qinjian hanjian chuanchao)
  ITEMS    ["jg", file, reference, group]        小學堂 oracle bone (group: 賓組… or "")
           ["jw", file, name, reference, period] 小學堂 bronze (period: 西周早期…); ["jw", file, label] unparsed
           ["ch" | "qi", file, label, site]      小學堂 Chu / Qin slip (site: the label's prefix in CHU / QIN, or "")
           ["zt", file, zi.tools id, label pt-br, label en]
  cuhk     {"jg": reference, "jw": [name, period, CHANT number], "ch": reference} (each optional)
The labels in Portuguese and English and the fixed phrases are the generator's (charblocks.rs); the zi.tools labels
are free text (forms.yaml), kept here in both languages (to_en() below makes the English one).

What each page shows is chosen in research/chardata/forms.yaml (the 小學堂 forms by number, and the zi.tools
forms, see addforms.py); a page not listed there gets the default selection (default_sel).
"""
import sys, os, re, glob, json, subprocess, yaml
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(R, 'srcmat/.tmp/chars')
HIST = os.path.join(R, 'content/chinese/pict/hist')
OUT = os.path.join(R, 'research/chardata/forms.json')
SEL = os.path.join(R, 'research/chardata/forms.yaml')
if not os.path.exists(SEL): SEL = os.path.join(R, 'research/charmanual/forms.yaml')   # before the templates moved
PAGES = [os.path.join(R, 'content/chinese'), os.path.join(R, 'research/charmanual')]

# --- tables (also used by addforms.py to write the zi.tools labels of forms.yaml) ---
OBI = {'𠂤組': 'grupo 𠂤, reinado de 武丁, c. 1250-1190 AEC', '𠂤賓間': 'entre os grupos 𠂤 e 賓, reinado de 武丁, c. 1250-1190 AEC',
       '賓組': 'grupo 賓, reinado de 武丁, c. 1250-1190 AEC', '花東子卜辭': 'inscrições de 花園莊東地, reinado de 武丁, c. 1250-1190 AEC',
       '子組': 'grupo 子, reinado de 武丁, c. 1250-1190 AEC', '午組': 'grupo 午, reinado de 武丁, c. 1250-1190 AEC',
       '圓體類子卜辭': 'grupo 子, reinado de 武丁, c. 1250-1190 AEC',
       '歷組': 'grupo 歷, c. 1200-1150 AEC', '出組': 'grupo 出, reinados de 祖庚 e 祖甲, c. 1190-1150 AEC',
       '何組': 'grupo 何, c. 1150-1100 AEC', '無名組': 'grupo 無名, c. 1150-1100 AEC', '無名黃組': 'entre os grupos 無名 e 黃, c. 1100 AEC',
       '黃組': 'grupo 黃, reinados de 帝乙 e 帝辛, c. 1100-1046 AEC', '西周': 'Zhou do Oeste, c. 1046-771 AEC'}
BRONZE = {'商': 'Shang, antes de 1046 AEC', '西周早期': 'Zhou do Oeste, período inicial, c. 1046-950 AEC',
          '西周中期': 'Zhou do Oeste, período médio, c. 950-850 AEC', '西周晚期': 'Zhou do Oeste, período final, c. 850-771 AEC',
          '西周': 'Zhou do Oeste, c. 1046-771 AEC', '春秋早期': 'Primaveras e Outonos, período inicial, c. 770-670 AEC',
          '春秋中期': 'Primaveras e Outonos, período médio, c. 670-570 AEC', '春秋晚期': 'Primaveras e Outonos, período final, c. 570-476 AEC',
          '春秋': 'Primaveras e Outonos, 770-476 AEC', '戰國早期': 'Reinos Combatentes, período inicial, c. 475-400 AEC',
          '戰國中期': 'Reinos Combatentes, período médio, c. 400-300 AEC', '戰國晚期': 'Reinos Combatentes, período final, c. 300-221 AEC',
          '戰國': 'Reinos Combatentes, 475-221 AEC'}
SLIP = {'郭店': 'túmulo de c. 300 AEC', '包山': 'túmulo de c. 316 AEC', '上博': 'c. 300 AEC', '清華': 'c. 305 AEC',
        '曾侯乙墓': 'túmulo de c. 433 AEC', '九店': 'túmulo do séc. IV AEC', '望山': 'túmulo do séc. IV AEC',
        '新蔡葛陵': 'túmulo de c. 340 AEC', '信陽': 'túmulo do séc. IV AEC', '天星觀': 'túmulo do séc. IV AEC',
        '仰天湖': 'túmulo do séc. IV AEC', '楚': 'séc. IV-III AEC', '睡虎地': 'túmulo de c. 217 AEC', '里耶': 'c. 222-208 AEC',
        '嶽麓書院': 'c. 220 AEC', '龍崗': 'c. 210 AEC', '關沮': 'c. 209 AEC', '放馬灘': 'c. 230 AEC', '張家山': 'túmulo de c. 186 AEC',
        '馬王堆': 'túmulo de c. 168 AEC', '銀雀山': 'c. 140 AEC', '北大': 'c. 100 AEC'}
KIND = {'jiaguwen': ('ossos oraculares', 'ossos oraculares'), 'jinwen': ('bronze', 'bronze'), 'chujian': ('tiras de Chu', 'tiras de bambu de Chu'),
        'qinjian': ('tiras de Qin', 'tiras de bambu de Qin'), 'hanjian': ('tiras de Han', 'tiras de bambu de Han')}
SHORT = {'西周早期': ('Zhou do Oeste inicial', 'c. 1046-950 AEC'), '西周中期': ('Zhou do Oeste médio', 'c. 950-850 AEC'),
         '西周晚期': ('Zhou do Oeste final', 'c. 850-771 AEC'), '西周': ('Zhou do Oeste', 'c. 1046-771 AEC'),
         '春秋早期': ('Primaveras e Outonos inicial', 'c. 770-670 AEC'), '春秋中期': ('Primaveras e Outonos médio', 'c. 670-570 AEC'),
         '春秋晚期': ('Primaveras e Outonos final', 'c. 570-476 AEC'), '春秋': ('Primaveras e Outonos', '770-476 AEC'),
         '戰國早期': ('Reinos Combatentes inicial', 'c. 475-400 AEC'), '戰國中期': ('Reinos Combatentes médio', 'c. 400-300 AEC'),
         '戰國晚期': ('Reinos Combatentes final', 'c. 300-221 AEC'), '戰國': ('Reinos Combatentes', '475-221 AEC')}
# the 小學堂 Chu and Qin labels start with the site (the generator has the same keys, with their dates)
CHU = ['信', '天', '郭', '包', '曾', '望', '九', '上', '新', '仰', '帛', '五', '楊']
QIN = ['睡', '龍', '放', '里', '青', '關', '周', '岳', '嶽']
CODE = {'jiaguwen': 'jg', 'jinwen': 'jw', 'chuwenzi': 'ch', 'qinwenzi': 'qi'}
ZTHEAD = [('jiaguwen', 'Ossos oraculares', 'Shang, c. 1250-1046 AEC'), ('jinwen', 'Bronzes', 'Shang e Zhou, c. 1200-221 AEC'),
          ('chujian', 'Tiras de bambu e seda de Chu', 'séc. V-III AEC'), ('qinjian', 'Tiras de bambu de Qin', 'séc. III AEC'),
          ('hanjian', 'Tiras de bambu de Han', 'séc. II AEC'), ('chuanchao', 'Formas transmitidas', 'dicionários e inscrições posteriores')]
XXT2ZT = {'jiaguwen': 'jiaguwen', 'jinwen': 'jinwen', 'chuwenzi': 'chujian', 'qinwenzi': 'qinjian'}

def pick(c, forms):
    """the default zi.tools forms of C (addforms.py): one oracle bone (賓組 first), the oldest bronze, a Chu and a Qin/Han slip"""
    sel = []
    ob = [f for f in forms if f[0] == 'jiaguwen']
    if ob: sel.append(next((f for f in ob if f[3][-1] == '賓組'), ob[0]))
    bz = [f for f in forms if f[0] == 'jinwen']
    order = list(BRONZE)
    if bz: sel.append(sorted(bz, key=lambda f: order.index(f[3][-1]) if f[3][-1] in order else 99)[0])
    cj = [f for f in forms if f[0] == 'chujian']
    if cj: sel.append(next((f for f in cj if f[3][-1] in ('郭店', '上博', '清華')), next((f for f in cj if f[3][-1] == '包山'), cj[0])))
    qh = [f for f in forms if f[0] in ('qinjian', 'hanjian')]
    if qh: sel.append(next((f for f in qh if f[3][-1] in ('睡虎地', '馬王堆')), qh[0]))
    return sel

# --- forms.yaml ---
_sel = (None, None)
def load_sel():
    global _sel
    if not os.path.exists(SEL): return {}
    st = os.stat(SEL); k = (st.st_mtime_ns, st.st_size)
    if _sel[0] != k: _sel = (k, yaml.load(open(SEL), Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)) or {})
    return _sel[1]

def set_sel(key, entry):
    """write the entry of KEY in forms.yaml (one flow-style line; the other lines are kept as they are)"""
    line = f'{key}: ' + yaml.safe_dump(entry, default_flow_style=True, allow_unicode=True, sort_keys=False, width=10 ** 6).strip()
    ls = open(SEL).read().split('\n') if os.path.exists(SEL) else []
    at = [k for k, l in enumerate(ls) if l.startswith(f'{key}: ')]
    if not at:
        while ls and not ls[-1]: ls.pop()
        ls += [line, '']
    else:   # YAML takes the last of duplicate keys: replace it, drop the dead earlier ones
        ls[at[-1]] = line
        for k in reversed(at[:-1]): del ls[k]
    open(SEL, 'w').write('\n'.join(ls))
    global _sel; _sel = (None, None)
    assert load_sel()[key] == entry, key

# --- 小學堂 ---
def xxt_forms(c, db):
    import xxt
    return xxt.forms(c, db)

def default_sel(c):
    import xxt
    jw = xxt_forms(c, 'jinwen')
    early = [k for k, f in enumerate(jw) if re.search(r'商|西周', f[2]) and not xxt.rubbing(f[0], f[1])]
    return {'jiaguwen': 'all', 'jinwen': early[:12] if early else list(range(min(3, len(jw)))), 'chuwenzi': [0, 1], 'qinwenzi': [0]}

def item_jg(fn, l):
    p = l.split()
    hj = [x for x in p if re.match(r'合\d', x)]
    g = [x for x in p if x.endswith('組') or x == '花東']
    s = ('合集 ' + hj[0][1:]) if hj else ' '.join(x for x in p if not x.endswith('組'))
    return ['jg', fn, s, g[0] if g else '']

def item_jw(fn, l):
    m = re.match(r'(.*?)\s+(\S*(?:商|西周|春秋|戰國)\S*)\s+(.*)', l)
    if not m: return ['jw', fn, l]
    nm, per, ref = m.groups()
    if re.search('[-]', nm): nm = 'bronze'
    nm = nm.lstrip('＿_')
    ref = re.sub(r'集成(\d+)', r'集成 \1', ref); ref = re.sub(r'\s*\(新收.*?\)', '', ref)
    return ['jw', fn, nm, ref, per]

def item_slip(code, fn, l, table):
    return [code, fn, l, next((k for k in table if l.startswith(k)), '')]

def save_img(cmd, path):
    if not os.path.exists(path):
        subprocess.run([sys.executable, os.path.join(R, 'research/tools', cmd[0]), '--save', *cmd[1:], path], capture_output=True, timeout=200)

def bullets(c, comp=None, save=True):
    """the bullets of @FORMS@ (comp None) or @FORMS:comp@ on C's page"""
    import xxt
    key = comp or c
    allsel = load_sel()
    own = allsel.get(c) or {}
    csel = ((own.get('comp') or {}).get(comp) or {}) if comp else own
    sel = csel if any(db in csel for db in XXT2ZT) else (allsel.get(key) or {})
    if not any(db in sel for db in XXT2ZT): sel = {**default_sel(key), **sel}
    zt = csel.get('zt') or {}
    out = []
    src = sel.get('char', key)
    for db in XXT2ZT:
        fs = xxt_forms(src, db); s = sel.get(db, [])
        if s == 'all': s = list(range(len(fs)))
        s = [k for k in s if k < len(fs)]
        if not s: continue
        items = []
        for k in s:
            code, font, l = fs[k]
            fn = f'{src}-xxt-{CODE[db]}{k}' + ('' if xxt.rubbing(code, font) else '-wbg') + '.png'
            if save: save_img(['xxt.py', src, db, str(k)], os.path.join(HIST, fn))
            items.append(item_jg(fn, l) if db == 'jiaguwen' else item_jw(fn, l) if db == 'jinwen'
                         else item_slip('ch', fn, l, CHU) if db == 'chuwenzi' else item_slip('qi', fn, l, QIN))
        b = {'k': XXT2ZT[db]}
        if src != c: b['of'] = src
        b['x'] = [len(s), len(fs)]; b['i'] = items
        out.append(b)
    order = [k for k, _, _ in ZTHEAD]
    for kind, _, _ in ZTHEAD:
        new = []
        for i, lab in zt.get(kind) or []:
            fn = f'{key}-{i}-wbg.png'
            if save: save_img(['zt.py', key, str(i)], os.path.join(HIST, fn))
            new.append(['zt', fn, str(i), lab, to_en(lab)])
        if not new: continue
        b = next((b for b in out if b['k'] == kind), None)
        if b: b['i'] += new
        else:
            b = {'k': kind}
            if comp: b['of'] = comp
            b['i'] = new
            j = next((j for j, x in enumerate(out) if order.index(x['k']) > order.index(kind)), len(out))
            out.insert(j, b)
    return out

# --- CUHK ---
def cuhk(c):
    f = os.path.join(CH, c + '.cuhk')
    if not os.path.exists(f): return None
    refs = re.findall(r'^\s+\d+\s+(甲骨|金文|簡帛文字|其他|\?)\s+(.*)$', open(f).read(), re.M)
    out = {}
    ob = [r for k, r in refs if k == '甲骨']
    if ob: out['jg'] = re.sub(r'甲骨文合集 \(CHANT:(\w+)\)', r'合集 \1', ob[0]).replace('合集．', '合集 ')
    bz = [r for k, r in refs if k == '金文']
    if bz:
        m = re.match(r'(.*?)\s*\[(.*?)\]\s*\(CHANT:(\w+)\)', bz[0])
        if m:
            nm = m.group(1).strip()
            out['jw'] = ['' if '?' in nm else nm, re.sub(r'（.*?）', '', m.group(2)), m.group(3)]
    sl = [r for k, r in refs if k == '簡帛文字' and r.startswith(('上博', '郭店', '清華', '包山'))]
    if sl: out['ch'] = sl[0].replace('．', ' ', 1)
    return out or None

# --- English of the zi.tools labels (free text in forms.yaml) ---
ORD = {'I': '1st', 'II': '2nd', 'III': '3rd', 'IV': '4th', 'V': '5th', 'VI': '6th', 'VII': '7th', 'VIII': '8th',
       'IX': '9th', 'X': '10th', 'XI': '11th', 'XII': '12th'}
def _cent(m):
    a, b, era = m.group(1), m.group(2), m.group(3)
    return (f'{ORD[a]}-{ORD[b]}' if b else ORD[a]) + ' c.' + (f' {era}' if era else '')
_lvl = {'inicial': 'early', 'médio': 'middle', 'final': 'late'}
RULES = [(re.compile(p), r) for p, r in [
    (r'\(forma de ', '(form of '), (r'\bforma de ', 'form of '),
    (r'\bdinastia (Song|Tang|Han|Ming|Qing|Yuan|Jin|Sui|Zhou|Shang)\b', r'\1 dynasty'),
    (r'\bHan do Leste\b', 'Eastern Han'), (r'\bHan do Oeste\b', 'Western Han'),
    (r'Zhou do Oeste, período (inicial|médio|final)', lambda m: _lvl[m.group(1)] + ' Western Zhou'),
    (r'Primaveras e Outonos, período (inicial|médio|final)', lambda m: _lvl[m.group(1)] + ' Spring and Autumn'),
    (r'Reinos Combatentes, período (inicial|médio|final)', lambda m: _lvl[m.group(1)] + ' Warring States'),
    (r'(Zhou do Oeste|Primaveras e Outonos|Reinos Combatentes) (inicial|médio|final) ou (inicial|médio|final)',
     lambda m: _lvl[m.group(2)] + ' or ' + _lvl[m.group(3)] + ' ' + m.group(1)),
    (r'(Zhou do Oeste|Primaveras e Outonos|Reinos Combatentes) (inicial|médio|final)', lambda m: _lvl[m.group(2)] + ' ' + m.group(1)),
    (r'Zhou do Oeste', 'Western Zhou'), (r'Zhou do Leste', 'Eastern Zhou'), (r'Primaveras e Outonos', 'Spring and Autumn'),
    (r'Reinos Combatentes', 'Warring States'), (r'depois dos Han', 'after the Han'), (r'Shang e Zhou', 'Shang and Zhou'),
    (r'reinados de (\S+) e (\S+)', r'reigns of \1 and \2'), (r'reinado de ', 'reign of '),
    (r'entre os grupos (\S+) e (\S+)', r'between the \1 and \2 groups'), (r'inscrições de ', 'inscriptions of '),
    (r'grupo (\S+?)([,)]|$)', r'\1 group\2'),
    (r'túmulo do séc\.', 'tomb of the séc.'), (r'túmulo de ', 'tomb of '),
    (r'séc\. ([IVX]+)(?:-([IVX]+))?(?: (AEC|EC))?', _cent),
    (r'antes de (\d)', r'before \1'), (r'em diante', 'onwards'), (r'\bou\b', 'or'),
    (r'as pedras clássicas de ', 'the stone classics of '),
    (r'\bAEC\b', 'BCE'), (r'(?<![A-Z])EC\b', 'CE')]]
def to_en(s):
    for p, r in RULES: s = p.sub(r, s)
    return s

# --- the pages ---
MARK = re.compile(r'^@FORMS(?::(.))?@$', re.M)
def markers():
    """{C: set of components X (None for @FORMS@)} of every page (content/chinese/C.{pt-br,en}.md, and the old templates)"""
    out = {}
    for d in PAGES:
        for p in glob.glob(os.path.join(d, '*.md')):
            c = os.path.basename(p).split('.')[0]
            if len(c) != 1: continue
            for m in MARK.finditer(open(p, encoding='utf-8').read()): out.setdefault(c, set()).add(m.group(1))
    return out

def entry(c, comps, save=True):
    e = {}
    if None in comps:
        e['f'] = bullets(c, save=save)
        k = cuhk(c)
        if k: e['cuhk'] = k
    cs = sorted(x for x in comps if x)
    if cs: e['comp'] = {x: bullets(c, comp=x, save=save) for x in cs}
    return e

def load():
    if not os.path.exists(OUT): return {}
    return json.load(open(OUT, encoding='utf-8'))

def write(data):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    lines = [json.dumps(c, ensure_ascii=False) + ': ' + json.dumps(data[c], ensure_ascii=False, separators=(',', ':')) for c in sorted(data)]
    open(OUT, 'w', encoding='utf-8').write('{\n' + ',\n'.join(lines) + '\n}\n')

def check():
    data, mk, bad = load(), markers(), 0
    for c in sorted(mk):
        if c not in data: print(c, ': a page has a @FORMS@ marker and forms.json has no entry'); bad += 1
    for c in sorted(data):
        if c not in mk: print(c, ': in forms.json, but no page has a marker')
        for bs in [data[c].get('f') or []] + list((data[c].get('comp') or {}).values()):
            for b in bs:
                for it in b['i']:
                    if not os.path.exists(os.path.join(HIST, it[1])): print(c, ': missing image', it[1]); bad += 1
    print('problems:', bad)
    return bad

if __name__ == '__main__':
    a = sys.argv[1:]
    if '--check' in a: sys.exit(1 if check() else 0)
    save = '--no-save' not in a; a = [x for x in a if not x.startswith('--')]
    mk = markers(); data = load()
    for c in (list(''.join(a)) if a else sorted(mk)):
        if c not in mk: data.pop(c, None); print(c, ': no marker on its page, entry removed'); continue
        data[c] = entry(c, mk[c], save)
    write(data)
    print(len(data), 'entries in', os.path.relpath(OUT, R))

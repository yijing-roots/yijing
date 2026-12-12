#!/usr/bin/env python3
"""Build a character page (content/chinese/C.pt-br.md) from a hand-written template.

usage: charpage.py C [C...]          (templates in research/charmanual/C.md; when C.en.md is there too, it also
                                     writes the English page content/chinese/C.en.md, its blocks put into English
                                     by charpage_en.py)
       charpage.py --data C          print the raw data for C (forms, CUHK refs, Zhouyi, classics)

The template is the page with these markers, filled in automatically:
  @FORMS@    images of old forms (zi.tools, saved to content/chinese/pict/hist) + CUHK refs
  @ZHOUYI@   count and lines of the received Zhouyi where C appears
  @TEXTS@    counts in the classics downloaded to research/texts (wsget.py)
Data comes from srcmat/.tmp/chars/C.zt and C.cuhk (zt.py / cuhk.py output).
"""
import sys, os, re, glob, subprocess, collections, yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import srcnames  # a source named only in Chinese (說文, 彖傳…) becomes its [[Latin-name]] link
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CH = os.path.join(R, 'srcmat/.tmp/chars'); MAN = os.path.join(R, 'research/charmanual')
HIST = os.path.join(R, 'content/chinese/pict/hist')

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
BOOKS = [('詩經', 'Shijing (c. 1000-600 AEC)'), ('尚書', 'Shujing, capítulos 今文'), ('春秋左氏傳', 'Zuo zhuan (fatos de 722-468 AEC, texto do séc. IV AEC)'),
         ('國語', 'Guoyu (séc. IV AEC)'), ('論語', 'Lunyu (séc. V-IV AEC)'), ('道德經', 'Laozi'), ('孟子', 'Mengzi (séc. IV AEC)')]
JINWEN = ['堯典', '皐陶謨', '益稷', '禹貢', '甘誓', '湯誓', '盤庚', '高宗肜日', '西伯戡黎', '微子', '牧誓', '洪範', '金縢', '大誥', '康誥', '酒誥',
          '梓材', '召誥', '洛誥', '多士', '無逸', '君奭', '多方', '立政', '顧命', '康王之誥', '費誓', '呂刑', '文侯之命', '秦誓']

def zt(c):
    f = os.path.join(CH, c + '.zt')
    out = []
    for l in open(f) if os.path.exists(f) else []:
        m = re.match(r'\s+(jiaguwen|jinwen|chujian|qinjian|hanjian)\s+(\S+)\s+(\S+)\s+(.*)', l)
        if m: out.append((m.group(1), m.group(2), m.group(3), [x.strip() for x in m.group(4).split('/')]))
    return out

def pick(c, forms):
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

def label(f, c):
    k, i, ch, p = f
    short, long_ = KIND[k]
    w = p[-1]
    if k == 'jiaguwen': d = 'Shang, ' + OBI.get(w, w) if w != '西周' else OBI[w]
    elif k == 'jinwen': d = BRONZE.get(w, w)
    else: d = w + (', ' + SLIP[w] if w in SLIP else '')
    other = f' (forma de {ch})' if ch != c else ''
    return short, f'{long_}{other}, {d}'

def cuhk_refs(c):
    f = os.path.join(CH, c + '.cuhk')
    if not os.path.exists(f): return [], ''
    t = open(f).read()
    refs = re.findall(r'^\s+\d+\s+(甲骨|金文|簡帛文字|其他|\?)\s+(.*)$', t, re.M)
    expl = ''
    m = re.search(r'形義通解\s*(.*)', t)
    if m: expl = m.group(1)
    return refs, expl

def cuhk_line(c):
    refs, _ = cuhk_refs(c)
    if not refs: return ''
    parts = []
    ob = [r for k, r in refs if k == '甲骨']
    if ob: parts.append('ossos oraculares ' + re.sub(r'甲骨文合集 \(CHANT:(\w+)\)', r'合集 \1', ob[0]).replace('合集．', '合集 '))
    bz = [r for k, r in refs if k == '金文']
    if bz:
        m = re.match(r'(.*?)\s*\[(.*?)\]\s*\(CHANT:(\w+)\)', bz[0])
        if m:
            nm = m.group(1).strip()
            nm = '' if '?' in nm else nm + ', '
            per = re.sub(r'（.*?）', '', m.group(2))
            parts.append(f'bronze {nm}{BRONZE.get(per, per)} (CHANT {m.group(3)})')
    sl = [r for k, r in refs if k == '簡帛文字' and r.startswith(('上博', '郭店', '清華', '包山'))]
    if sl: parts.append('tiras de Chu ' + sl[0].replace('．', ' ', 1))
    return '* Formas com referência no [[CUHK Lexis]]: ' + '; '.join(parts) + '.' if parts else ''

# --- 小學堂 (xxt.py) forms ---
CHU = [('信', '信陽, túmulo do séc. IV AEC'), ('天', '天星觀, túmulo do séc. IV AEC'), ('郭', '郭店, túmulo de c. 300 AEC'),
       ('包', '包山, túmulo de c. 316 AEC'), ('曾', '曾侯乙, túmulo de c. 433 AEC'), ('望', '望山, túmulo do séc. IV AEC'),
       ('九', '九店, túmulo do séc. IV AEC'), ('上', '上博, c. 300 AEC'), ('新', '新蔡葛陵, túmulo de c. 340 AEC'),
       ('仰', '仰天湖, túmulo do séc. IV AEC'), ('帛', '楚帛書, c. 300 AEC'), ('五', '五里牌, séc. IV AEC'), ('楊', '楊家灣, séc. IV-III AEC')]
QIN = [('睡', '睡虎地, túmulo de c. 217 AEC'), ('龍', '龍崗, c. 210 AEC'), ('放', '放馬灘, c. 230 AEC'), ('里', '里耶, c. 222-208 AEC'),
       ('青', '青川, 309 AEC'), ('關', '關沮, c. 209 AEC'), ('周', '關沮周家臺, c. 209 AEC'), ('岳', '嶽麓書院, c. 220 AEC'), ('嶽', '嶽麓書院, c. 220 AEC')]
PER = {'商': 'Shang', '商代': 'Shang', **{k: v for k, v in BRONZE.items()}}
SEL = os.path.join(MAN, 'forms.yaml')
CODE = {'jiaguwen': 'jg', 'jinwen': 'jw', 'chuwenzi': 'ch', 'qinwenzi': 'qi'}
SHORT = {'西周早期': ('Zhou do Oeste inicial', 'c. 1046-950 AEC'), '西周中期': ('Zhou do Oeste médio', 'c. 950-850 AEC'),
         '西周晚期': ('Zhou do Oeste final', 'c. 850-771 AEC'), '西周': ('Zhou do Oeste', 'c. 1046-771 AEC'),
         '春秋早期': ('Primaveras e Outonos inicial', 'c. 770-670 AEC'), '春秋中期': ('Primaveras e Outonos médio', 'c. 670-570 AEC'),
         '春秋晚期': ('Primaveras e Outonos final', 'c. 570-476 AEC'), '春秋': ('Primaveras e Outonos', '770-476 AEC'),
         '戰國早期': ('Reinos Combatentes inicial', 'c. 475-400 AEC'), '戰國中期': ('Reinos Combatentes médio', 'c. 400-300 AEC'),
         '戰國晚期': ('Reinos Combatentes final', 'c. 300-221 AEC'), '戰國': ('Reinos Combatentes', '475-221 AEC')}
GROUP = {'賓組': 'grupo 賓', '歷組': 'grupo 歷', '出組': 'grupo 出', '何組': 'grupo 何', '黃組': 'grupo 黃', '無名組': 'grupo 無名',
         '𠂤組': 'grupo 𠂤', '子組': 'grupo 子', '午組': 'grupo 午', '花東': '花園莊東地'}

def xxt_forms(c, db):
    sys.path.insert(0, os.path.dirname(__file__)); import xxt
    return xxt.forms(c, db)

def lab_jg(l):
    p = l.split()
    hj = [x for x in p if re.match(r'合\d', x)]
    g = [GROUP.get(x, x) for x in p if x.endswith('組') or x == '花東']
    s = ('合集 ' + hj[0][1:]) if hj else ' '.join(x for x in p if not x.endswith('組'))
    return s + (f' ({g[0]})' if g else '')

def lab_jw(l):
    m = re.match(r'(.*?)\s+(\S*(?:商|西周|春秋|戰國)\S*)\s+(.*)', l)
    if not m: return l
    nm, per, ref = m.groups()
    if re.search('[\ue000-\uf8ff]', nm): nm = 'bronze'
    nm = nm.lstrip('＿_')
    ref = re.sub(r'集成(\d+)', r'集成 \1', ref); ref = re.sub(r'\s*\(新收.*?\)', '', ref)
    sh, dt = SHORT.get(per, ('Shang', 'antes de 1046 AEC') if per.startswith('商') else (per, ''))
    return f'{nm} ({ref}; {sh}' + (f', {dt}' if dt else '') + ')'

def lab_slip(l, table, default):
    for k, v in table:
        if l.startswith(k): return f'{l} ({v})'
    return f'{l} ({default})'

def default_sel(c):
    jw = xxt_forms(c, 'jinwen')
    import xxt
    early = [k for k, f in enumerate(jw) if re.search(r'商|西周', f[2]) and not xxt.rubbing(f[0], f[1])]
    return {'jiaguwen': 'all', 'jinwen': early[:12] if early else list(range(min(3, len(jw)))), 'chuwenzi': [0, 1], 'qinwenzi': [0]}

# forms.yaml entry of a page C, besides the 小學堂 selection (jiaguwen, jinwen, chuwenzi, qinwenzi: index lists or all):
#   zt: {KIND: [[ID, LABEL], ...]}   zi.tools forms added by `addforms.py charfill`, kept here so that a rebuild keeps them;
#                                    KIND is a zi.tools script (ZTHEAD), the image content/chinese/pict/hist/C-ID-wbg.png.
#                                    A form goes at the end of the 小學堂 bullet of its script, or in a bullet of its own.
#   comp: {X: {...}}                 for @FORMS:X@ on C's page: the 小學堂 selection of the component X for this page (else
#                                    the entry X, shared with X's own page) and its zt forms (`addforms.py compfill`).
ZTHEAD = [('jiaguwen', 'Ossos oraculares', 'Shang, c. 1250-1046 AEC'), ('jinwen', 'Bronzes', 'Shang e Zhou, c. 1200-221 AEC'),
          ('chujian', 'Tiras de bambu e seda de Chu', 'séc. V-III AEC'), ('qinjian', 'Tiras de bambu de Qin', 'séc. III AEC'),
          ('hanjian', 'Tiras de bambu de Han', 'séc. II AEC'), ('chuanchao', 'Formas transmitidas', 'dicionários e inscrições posteriores')]
XXT2ZT = {'jiaguwen': 'jiaguwen', 'jinwen': 'jinwen', 'chuwenzi': 'chujian', 'qinwenzi': 'qinjian'}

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

def zt_item(q, kind, i, lab, save=True):
    fn = f'{q}-{i}-wbg.png'
    if save and not os.path.exists(os.path.join(HIST, fn)):
        subprocess.run([sys.executable, os.path.join(R, 'research/tools/zt.py'), '--save', q, str(i), os.path.join(HIST, fn)], capture_output=True, timeout=200)
    return f'![{KIND.get(kind, ("forma transmitida",))[0]}](/chinese/pict/hist/{fn}) {lab} ([[Zi Tools]] {i})'

def forms_block(c, save=True, comp=None):
    key = comp or c
    allsel = load_sel()
    own = allsel.get(c) or {}
    csel = ((own.get('comp') or {}).get(comp) or {}) if comp else own
    sel = csel if any(db in csel for db in XXT2ZT) else (allsel.get(key) or {})
    heads = {'jiaguwen': ('ossos oraculares', 'Ossos oraculares', 'Shang, c. 1250-1046 AEC'),
             'jinwen': ('bronze', 'Bronzes', 'Shang e Zhou, c. 1200-221 AEC'),
             'chuwenzi': ('tiras de Chu', 'Tiras de bambu e seda de Chu', 'séc. V-III AEC'),
             'qinwenzi': ('tiras de Qin', 'Tiras de bambu de Qin', 'séc. III AEC')}
    if not any(db in sel for db in heads): sel = {**default_sel(key), **sel}
    zt = csel.get('zt') or {}
    bullets = []   # [zi.tools kind, header, items]
    src = sel.get('char', key)
    for db, (alt, head, per) in heads.items():
        fs = xxt_forms(src, db); s = sel.get(db, [])
        if s == 'all': s = list(range(len(fs)))
        s = [k for k in s if k < len(fs)]
        if not s: continue
        items = []
        for k in s:
            code, font, l = fs[k]
            import xxt
            fn = f'{src}-xxt-{CODE[db]}{k}' + ('' if xxt.rubbing(code, font) else '-wbg') + '.png'
            p = os.path.join(HIST, fn)
            if save and not os.path.exists(p):
                subprocess.run([sys.executable, os.path.join(R, 'research/tools/xxt.py'), '--save', src, db, str(k), p], capture_output=True)
            lab = lab_jg(l) if db == 'jiaguwen' else lab_jw(l) if db == 'jinwen' else lab_slip(l, CHU, 'Chu, séc. IV-III AEC') if db == 'chuwenzi' else lab_slip(l, QIN, 'Qin, séc. III AEC')
            items.append(f'![{alt}](/chinese/pict/hist/{fn}) {lab}')
        tot = f'{len(s)} de {len(fs)} formas' if len(s) < len(fs) else (f'todas as {len(fs)} formas' if len(fs) > 1 else '1 forma')
        o = f' (forma de {src})' if src != c else ''
        bullets.append([XXT2ZT[db], f'* **{head}**{o} ({per}; {tot} do [[Xiaoxuetang]]', items])
    order = [k for k, _, _ in ZTHEAD]
    for kind, head, per in ZTHEAD:
        new = [zt_item(key, kind, i, lab, save) for i, lab in zt.get(kind) or []]
        if not new: continue
        b = next((b for b in bullets if b[0] == kind), None)
        if b:
            b[1] += f'; {len(new)} do [[Zi Tools]]'; b[2] += new
        else:
            o = f' (forma de {comp})' if comp else ''
            j = next((j for j, b in enumerate(bullets) if order.index(b[0]) > order.index(kind)), len(bullets))
            bullets.insert(j, [kind, f'* **{head}**{o} ({per}; {len(new)} forma{"s" if len(new) > 1 else ""} do [[Zi Tools]]', new])
    out = []
    for kind, head, items in bullets: out += [head + '):', '    * ' + ' · '.join(items)]
    l = '' if comp else cuhk_line(c)
    if l: out.append(l)
    return '\n'.join(out)

_zrows = None
def zhouyi_rows():
    global _zrows
    if _zrows is not None: return _zrows
    rows = _zrows = []
    for f in sorted(glob.glob(os.path.join(R, 'content/yijing/hex/Hex*.md'))):
        y = yaml.safe_load(open(f).read().split('---')[1])
        s = (y.get('zhouyi') or {}).get('sources') or {}
        rows.append((os.path.basename(f)[:-3], re.sub(r'\s+', '', str(s.get('re') or ''))))
    return rows

def zhouyi_block(c, maxlist=20):
    rows = zhouyi_rows()
    hits = [(n, r) for n, r in rows if c in r]
    tot = sum(r.count(c) for n, r in hits)
    if not hits:   # a character of the manuscripts or of the variants only: still list the variants
        vb = variants_block(c)
        return '* Não aparece no texto recebido.' + ('\n' + vb if vb else '')
    out = [f'* {tot} vez{"es" if tot > 1 else ""} no texto recebido, em {len(hits)} trecho{"s" if len(hits) > 1 else ""}.']
    if len(hits) <= maxlist:
        for n, r in hits: out.append(f'    * [[{n}]]: ' + r.replace(c, f'**{c}**').replace('****', ''))
    else:
        cnt = collections.Counter()
        for n, r in hits:
            for seg in re.split('[，。：；、！？]', r):
                for m in re.finditer(re.escape(c), seg):
                    for a, b in ((m.start() - 1, m.end()), (m.start(), m.end() + 1), (m.start() - 1, m.end() + 1)):
                        if a >= 0 and b <= len(seg): cnt[seg[a:b]] += 1
        common = [(w, k) for w, k in cnt.most_common(40) if k >= 3][:8]
        if common: out.append('    * Expressões mais frequentes: ' + ', '.join(f'{w} ({k})' for w, k in common) + '.')
    vb = variants_block(c)
    if vb: out.append(vb)
    return '\n'.join(out)

VPAGE = {'tsi-sf': 'Tsinghua Shifa', 'sw': 'Shuowen Jiezi', 'jd': 'Jingdian Shiwen', 'jj': 'Zhouyi Jijie',
         'ts': 'Tang Stone Classics', 'sn': 'Nan Song Chukeben', 'jk': 'Ruan Yuan Jiaokanji'}
VMW = {'mw-ezw': 'Ersanzi wen', 'mw-xc': 'Mawangdui Xici', 'mw-zh': 'Yi zhi yi', 'mw-yao': 'Yao', 'mw-mh': 'Miao He', 'mw-zl': 'Zhao Li'}  # the Mawangdui commentaries
MAIN = {'re', 'si', 'sg', 'mw', 'sh', 'tsi', 'wj', 'fu', 'xp', 'dh', 'ma'}
def vsrc(s, e):
    if s in VMW: n = f'[[{VMW[s]}]]'
    elif s == 'yin': return e or 'citação'
    else: n = f'[[{VPAGE.get(s, s)}]]'
    return n + (f' ({e})' if e else '')

_vrows = None
def variant_rows():
    """(line, r, v, source label, ref) for every variant in the hexagram files, name variants included."""
    global _vrows
    if _vrows is not None: return _vrows
    _vrows = []
    for f in sorted(glob.glob(os.path.join(R, 'content/yijing/hex/Hex*.md'))):
        n = os.path.basename(f)[:-3]
        y = yaml.safe_load(open(f).read().split('---')[1])
        ns = (y.get('name') or {}).get('sources') or {}
        if isinstance(ns, dict) and ns.get('re'):
            for k, val in ns.items():
                if k in MAIN: continue
                for part in str(val).split('; '):
                    m = re.match(r'(.*?)（(.*)）$', part.strip())
                    v, e = (m.group(1), m.group(2)) if m else (part.strip(), None)
                    _vrows.append((n, str(ns['re']).strip(), v, vsrc(k, e), ''))
        for v in y.get('variants') or []:
            ref = re.sub(r'\[\[Wang Huaping 2020\]\] ', '', str(v.get('p') or ''))
            # a quotation whose reference already links the book: the reference alone (not "韓詩外傳 卷3, [[Hanshi Waizhuan]] 卷3")
            lab = '' if v['s'] == 'yin' and ref.startswith('[[') else vsrc(v['s'], v.get('e'))
            _vrows.append((n, str(v['r']), str(v['v']), lab, ref))
    return _vrows

def _vgroup(rows):
    by = collections.OrderedDict()
    for n, r, v, s, p in rows: by.setdefault((n, r, v), []).append((s, p))
    return [f'    * [[{n}]]: {r} → {v} — ' + '; '.join(s + (f', {p}' if p and s else p) for s, p in ss) for (n, r, v), ss in by.items()]

def variants_block(c):
    vr = variant_rows()
    out = []
    rows = [x for x in vr if c in x[1]]
    if rows:
        out.append('* Variantes registradas pelo [[Wang Huaping 2020]] em textos que não transcrevemos por inteiro (edições antigas, comentários e citações; veja a seção "Variantes" de cada linha):')
        out += _vgroup(rows)
    rows = [x for x in vr if c in x[2] and c not in x[1]]
    if rows:
        out.append(f'* {c} aparece como variante (em vez do texto recebido), segundo o [[Wang Huaping 2020]]:')
        out += _vgroup(rows)
    return '\n'.join(out)

def book_files(b):
    fs = sorted(glob.glob(os.path.join(R, 'research/texts', b, '*.txt')))
    if b == '尚書': fs = [f for f in fs if os.path.basename(f)[:-4] in JINWEN or os.path.basename(f).startswith('盤庚')]
    fs = [f for f in fs if '序' not in os.path.basename(f) and '全覽' not in os.path.basename(f)]
    return fs

_cache = {}
def book_text(f, b):
    if f in _cache: return _cache[f]
    t = open(f).read().split('註解')[0]
    t = re.sub(r'-\{(.*?)\}-', r'\1', t)
    t = re.sub(r'（[^（）]*）', '', t)
    lines = t.split('\n')
    if b == '詩經':
        if any(l.startswith(':') for l in lines): lines = [l[1:] for l in lines if l.startswith(':') and '《' not in l]
        else: lines = [l.strip() for l in lines if re.search('[，。？！]', l) and '《' not in l and '‧' not in l and not l.startswith('毛詩序')]   # 柏舟 (邶風)
    else:
        lines = [l.lstrip(':') for l in lines if not re.match(r'\s*(毛詩序|缩略图|分類|Category|\||\{|__|案)', l) and not re.search('的|原作|整理|版本', l)]
    _cache[f] = '\n'.join(lines)
    return _cache[f]

def texts_counts(c):
    res = []
    for b, name in BOOKS:
        n = sum(book_text(f, b).count(c) for f in book_files(b))
        res.append((name, n))
    return res

def texts_block(c):
    # per period of research/texts/periods.yaml (the text examples themselves come from
    # research/uses/curated.md, written into the templates by research/uses/apply.py)
    sys.path.insert(0, os.path.dirname(__file__)); import ancientuses
    return ancientuses.counts_line(c)

def examples(c, per=4, books=('詩經', '尚書', '春秋左氏傳', '國語', '論語', '道德經', '孟子')):
    out = []
    for b in books:
        k = 0
        for f in book_files(b):
            t = book_text(f, b)
            for m in re.finditer(re.escape(c), t):
                a = max(t.rfind(x, 0, m.start()) for x in '。；！？\n') + 1
                e = min([t.find(x, m.end()) for x in '。；！？\n' if t.find(x, m.end()) >= 0] or [len(t)])
                s = t[a:e + 1].strip()
                if 4 <= len(s) <= 60:
                    out.append(f'{b}/{os.path.basename(f)[:-4]}: {s}'); k += 1
                    break
            if k >= per: break
    return out

MARK = re.compile(r'@(FORMS|FORMS:.|ZHOUYI|TEXTS)@')

def template(c, lang='pt-br'):
    """the template of C's page in LANG: research/charmanual/C.md (Portuguese) or C.en.md (English)"""
    return os.path.join(MAN, c + ('.md' if lang == 'pt-br' else f'.{lang}.md'))

def render_lines(c, save=True, lang='pt-br'):
    """the page for C as (line, n): n = the template line it comes from, None for the lines of a filled-in block"""
    out = []
    import charpage_en
    for n, l in enumerate(open(template(c, lang)).read().split('\n')):
        m = MARK.fullmatch(l)
        if not m: out.append((l, n)); continue
        k = m.group(1)
        b = forms_block(c, save=save, comp=k[-1]) if k.startswith('FORMS:') else forms_block(c, save=save) if k == 'FORMS' else zhouyi_block(c) if k == 'ZHOUYI' else texts_block(c)
        if b and lang == 'en':
            b = charpage_en.to_en(b)
            for x in b.split('\n'):
                if charpage_en.leftover(x): print(f'charpage {c}.en: Portuguese left in a block line ({", ".join(charpage_en.leftover(x))}): {x}', file=sys.stderr)
        out += [(x, None) for x in b.split('\n')] if b else []   # an empty block takes its line with it
    fm = [i for i, (l, n) in enumerate(out) if l == '---'][:2]
    body = fm[1] + 1 if len(fm) == 2 and fm[0] == 0 else 0
    return [(l if i < body else srcnames.convert_line(l), n) for i, (l, n) in enumerate(out)]

def render(c, save=True, lang='pt-br'):
    """the page text for C, from its template (research/tools/pagesync.py compares it with the page)"""
    return '\n'.join(l for l, n in render_lines(c, save, lang))

def langs(c):
    """the languages C has a template in"""
    return [l for l in ('pt-br', 'en') if os.path.exists(template(c, l))]

def build(c):
    for lang in langs(c):
        text = render(c, lang=lang)  # render first: opening the file for writing before render() fails would empty the page
        open(os.path.join(R, 'content/chinese', f'{c}.{lang}.md'), 'w').write(text)
        print('wrote', c, lang)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--data':
        for c in a[1:]:
            print('=====', c)
            print(forms_block(c, save=False))
            refs, expl = cuhk_refs(c)
            print('CUHK:', re.sub(r'略說.*?詳解:', '', expl)[:2500])
            print(zhouyi_block(c))
            print(texts_block(c))
            for e in examples(c): print('  ex', e)
    else:
        for c in a: build(c)

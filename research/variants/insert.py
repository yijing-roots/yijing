#!/usr/bin/env python3
"""Write the variants from variants.tsv into the hexagram pages (replaces what an earlier run wrote).
A hexagram-level row whose received text is the hexagram name goes to name.sources (key = the source alias,
value = the variant, with the edition in parentheses); every other row goes to the page's `variants:` list,
with `e` as written in the 校釋 and its gloss (glossary.tsv) as `et`, shown when the mouse is over it.
The optional 7th column of variants.tsv is the page note in English (`p_en`, shown on the English pages; 2026-12-12)."""
import os, re, yaml, collections
R = os.path.dirname(os.path.abspath(__file__)); HEX = os.path.join(R, '../../content/yijing/hex')
NAMEKEYS = ['tsi-sf', 'mw-ezw', 'mw-xc', 'mw-zh', 'mw-yao', 'mw-mh', 'mw-zl', 'sw', 'jd', 'jj', 'ts', 'sn', 'jk', 'yin']
G = {}
for l in open(os.path.join(R, 'glossary.tsv')):
    if l.startswith('#') or not l.strip(): continue
    s, e, d = l.rstrip('\n').split('\t'); G[(s, e)] = d
DT = {}   # dates of the `yin` sources (dates.tsv), written as `d`
for l in open(os.path.join(R, 'dates.tsv')):
    if l.startswith('#') or not l.strip(): continue
    a, b = l.rstrip('\n').split('\t'); DT[a] = b
PG = {}
for l in open(os.path.join(R, 'pages.tsv')):
    if l.startswith('#') or not l.strip(): continue
    a, b = l.rstrip('\n').split('\t'); PG[a] = b
V = collections.OrderedDict(); N = collections.OrderedDict()
q = lambda x: '"' + x.replace('\\', '\\\\').replace('"', '\\"') + '"'
def name_of(f):
    t = open(os.path.join(HEX, f + '.md')).read()
    return yaml.safe_load(t.split('---')[1]).get('name', {}).get('sources', {}).get('re')
for l in open(os.path.join(R, 'variants.tsv')):
    if l.startswith('#') or not l.strip(): continue
    f, s, e, r, v, p, pen = (l.rstrip('\n').split('\t') + [''] * 7)[:7]
    if 'L' not in f and r == name_of(f):
        d = N.setdefault(f, collections.OrderedDict()).setdefault(s, [])
        x = v + (f'（{e}）' if e else '')
        if x not in d: d.append(x)
        continue
    et = G.get((s, e)) or (('seção ' + e) if s == 'sw' and e else '')
    if e and not et: print('no gloss:', s, e)
    V.setdefault(f, []).append((s, e, et, r, v, p, pen))
files = set(V) | set(N) | {fn[:-3] for fn in os.listdir(HEX) if re.match(r'Hex\d\d(L\d)?\.md$', fn)}
for f in sorted(files):
    fn = os.path.join(HEX, f + '.md'); t0 = t = open(fn).read()
    t = re.sub(r'\nvariants:\n(?:  .*\n)*', '\n', t)
    t = re.sub(r'(?m)^    (' + '|'.join(map(re.escape, NAMEKEYS)) + r'): .*\n', '', t) if 'L' not in f else t
    if f in N:
        i = t.index('\nname:\n  sources:\n') + len('\nname:\n  sources:\n')
        m = re.compile(r'(?:    .*\n|      .*\n)*').match(t, i); j = m.end()
        t = t[:j] + ''.join(f'    {s}: {q("; ".join(xs))}\n' for s, xs in N[f].items()) + t[j:]
    if f in V:
        block = 'variants:\n' + ''.join(f'  - s: {s}\n' + (f'    e: {q(e)}\n' if e else '') + (f'    et: {q(et)}\n' if et else '') + (f'    d: {q(DT[e])}\n' if s == 'yin' and e in DT else '') + f'    r: {q(r)}\n    v: {q(v)}\n' + (f'    p: "' + ' · '.join(([p if not p.isdigit() else f'[[Wang Huaping 2020]] p.{p}'] if p else []) + ([f'[[{PG[f]}]]'] if f in PG else [])) + '"\n' if p or f in PG else '') + (f'    p_en: "' + ' · '.join([pen] + ([f'[[{PG[f]}]]'] if f in PG else [])) + '"\n' if pen else '') for s, e, et, r, v, p, pen in V[f])
        i = t.index('\ntuanzhuan:') + 1 if '\ntuanzhuan:' in t else t.rindex('---')
        t = t[:i] + block + t[i:]
    if t != t0:
        yaml.safe_load(t.split('---')[1]); open(fn, 'w').write(t)
print(len(V), 'variant lists,', len(N), 'names')

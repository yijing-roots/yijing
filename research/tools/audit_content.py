#!/usr/bin/env python3
"""Audit of the content for gaps and small errors (lists only; changes nothing).

  python3 -I research/tools/audit_content.py [--only 1,2,...] [--hex HexNN ...]

Categories:
 1 NEEDPAGE / LINKPAGE: IDS sequences (⿰⿱…), private-use (U+E000-F8FF) and rare
   characters (no glyph in the site fonts of content/assets nor in the common OS CJK
   fonts) in a `sources:` value of content/yijing/hex/*.md, not inside a [[link]],
   that have no page of their own. LINKPAGE: a usage page X-<src> exists, link it.
   VARIANT: the same in the `v:` of the variants lists (readings quoted from books; no photo).
   An IDS that is the decomposition of an encoded character (research/ids/ids.txt) shows "= U+XXXX c".
 2 BROKENLINK: a [[link]] in a hexagram file to a page that does not exist.
   ORPHAN: a usage page (X-sh, X-mw, X-tsi, X-tsi-sf, X-fu…) that no hexagram file links
   (a bare X with an X-<src> page whose inline_img draws it counts as a use: see USEDBARE).
 3 Usage pages: NOFATOS (pt-br without "## Fatos"), NOCOMP (compound character without a
   **Composição:** bullet; compound = an IDS name, or a decomposition in the CJKVI ids.txt),
   NOINLINE (stub of a rare character without inline_img / inline_text), NOPTBR,
   FIGINLIST (a `::: figcaption` inside a list).
 4 Placeholders in source values: GAP1 (… where the received text has exactly one
   character between the same neighbours: a candidate for □, check the photo),
   PUNCT (editorial punctuation in mw/sh), BRACKET ([ ] outside links), QMARK (ASCII ?).
 5 NOTITLE (content/chinese pt-br page without a front-matter title), NOSTUB (X.pt-br.md
   without X.md), NOIMG (image path, in markdown or front matter, that does not exist),
   ALTCJK (image alt text with Chinese characters).

Fonts are read with fontTools when FT_PATH points to an unzipped fonttools wheel (or it is
installed), otherwise with pymupdf. The IDS data is research/ids/ids.txt (CJKVI, GPL: see its README).
"""
import os, re, sys, glob
import yaml

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
C = os.path.join(ROOT, 'content')
HEX = os.path.join(C, 'yijing', 'hex')

FONT_FILES = [os.path.join(C, 'assets', f) for f in ('LXGWWenKaiMonoTC-Regular.ttf', 'LXGWWenKaiMonoTC-Medium.ttf')] + [
    '/usr/share/fonts/google-noto-sans-cjk-vf-fonts/NotoSansCJK-VF.ttc',
    '/usr/share/fonts/google-noto-serif-cjk-vf-fonts/NotoSerifCJK-VF.ttc',
    '/usr/share/fonts/google-droid-sans-fonts/DroidSansFallbackFull.ttf']


def load_cmaps():
    """Set of code points that some font has."""
    cps = set()
    if os.environ.get('FT_PATH'):
        sys.path.insert(0, os.environ['FT_PATH'])
    try:
        from fontTools.ttLib import TTFont, TTCollection
        for f in FONT_FILES:
            if not os.path.exists(f):
                continue
            fonts = TTCollection(f).fonts if f.endswith('.ttc') else [TTFont(f, lazy=True)]
            for ft in fonts:
                cps |= set(ft.getBestCmap() or {})
        return cps, 'fontTools'
    except ImportError:
        import pymupdf
        fonts = [pymupdf.Font(fontfile=f) for f in FONT_FILES if os.path.exists(f)]
        cps = None
        return fonts, 'pymupdf'


CMAP, FONTLIB = load_cmaps()


def has_glyph(ch):
    o = ord(ch)
    if FONTLIB == 'fontTools':
        return o in CMAP
    return any(f.has_glyph(o) for f in CMAP)


def is_han(ch):
    o = ord(ch)
    return (0x3400 <= o <= 0x9fff or 0xf900 <= o <= 0xfaff or 0x20000 <= o <= 0x3ffff)


def is_pua(ch):
    return 0xe000 <= ord(ch) <= 0xf8ff


def is_idc(ch):
    return 0x2ff0 <= ord(ch) <= 0x2fff or ord(ch) == 0x31ef


ARITY = {'⿲': 3, '⿳': 3}


def parse_ids(s, i):
    """End index of the IDS starting at s[i] (an IDC), or None if incomplete."""
    if i >= len(s):
        return None
    if not is_idc(s[i]):
        return i + 1
    j = i + 1
    for _ in range(ARITY.get(s[i], 2)):
        j = parse_ids(s, j)
        if j is None:
            return None
    return j


def is_rare(ch):
    return is_pua(ch) or (is_han(ch) and not has_glyph(ch))


def stem(path):
    return re.sub(r'(\.[a-z]{2}(-[a-z]{2})?)?\.md$', '', os.path.basename(path))


def front(path):
    s = open(path, encoding='utf-8').read()
    m = re.match(r'---\n(.*?)\n---[^\n]*\n?(.*)', s, re.S)
    if not m:
        return None, s, s
    try:
        return yaml.safe_load(m.group(1)) or {}, m.group(2), s
    except yaml.YAMLError:
        return 'ERROR', m.group(2), s


# ---------- indexes
ALL = glob.glob(os.path.join(C, '**', '*.md'), recursive=True)
PAGES = {}
for f in ALL:
    PAGES.setdefault(stem(f), []).append(f)
CHINESE = os.path.join(C, 'chinese')
SUFFIX = re.compile(r'^(.*?)-(sh|mw|tsi-sf|tsi|fu|wj|ma|xp|dh|jd)$')
USAGE = sorted({stem(f) for f in ALL if f.startswith(CHINESE) and SUFFIX.match(stem(f))})
by_base = {}
for u in USAGE:
    by_base.setdefault(SUFFIX.match(u).group(1), []).append(u)

IDS = {}
idsf = os.path.join(ROOT, 'research', 'ids', 'ids.txt')
if os.path.exists(idsf):
    for line in open(idsf, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) >= 3 and not line.startswith('#'):
            IDS[p[1]] = [re.sub(r'\[.*?\]', '', x) for x in p[2:]]

NORM = str.maketrans({'𧾷': '足', '⻊': '足', '⺼': '月', '⺾': '艹', '⺿': '艹', '艸': '艹', '⻌': '辶', '⻍': '辶'})
REV = {}
for ch, seqs in IDS.items():
    for q in seqs:
        if any(is_idc(c) for c in q[:1]):
            REV.setdefault(q.translate(NORM), ch)


def unicode_of(item):
    """' = U+XXXX c' when the IDS is the decomposition of an encoded character (CJKVI ids.txt)."""
    ch = REV.get(item.translate(NORM))
    if not ch:
        return ''
    return f' = U+{ord(ch):X} {ch} ({"a font has it" if has_glyph(ch) else "no font has it"})'


LINK = re.compile(r'\[\[([^\]|]+)(?:\|[^\]]*)?\]\]')


def walk_sources(fm):
    """(section, key, value) for every sources: value."""
    out = []
    def rec(d, path):
        if isinstance(d, dict):
            for k, v in d.items():
                if k == 'sources' and isinstance(v, dict):
                    for sk, sv in v.items():
                        if isinstance(sv, (str, int)):
                            out.append(('.'.join(path), str(sk), str(sv)))
                else:
                    rec(v, path + [str(k)])
    rec(fm, [])
    return out


def walk_variants(fm):
    """(source, value) for every variants: v value."""
    out = []
    def rec(d):
        if isinstance(d, dict):
            for k, v in d.items():
                if k == 'variants' and isinstance(v, list):
                    out.extend((str(x.get('s')), str(x['v'])) for x in v if isinstance(x, dict) and x.get('v'))
                else:
                    rec(v)
    rec(fm)
    return out


def main():
    args = sys.argv[1:]
    only = None
    pats = ['Hex']
    if '--only' in args:
        only = set(args[args.index('--only') + 1].split(','))
    if '--hex' in args:
        pats = args[args.index('--hex') + 1:]
    show = lambda n: only is None or n in only
    rep = []
    def out(cat, code, msg):
        rep.append((cat, code, msg))

    hexfiles = [f for f in sorted(glob.glob(os.path.join(HEX, '*.md')))
                if any(os.path.basename(f).startswith(p) for p in pats)]
    linked = {}   # target -> files
    used_bare = {}
    for f in hexfiles:
        name = os.path.basename(f)[:-3]
        fm, body, raw = front(f)
        if not isinstance(fm, dict):
            out('1', 'YAMLERR', name); continue
        for m in LINK.finditer(raw.split('\n---', 2)[0] if raw.startswith('---') else raw):
            linked.setdefault(m.group(1).strip(), set()).add(name)
        for src, val in walk_variants(fm):
            bare = LINK.sub(' ', val)
            i = 0
            while i < len(bare):
                if is_idc(bare[i]):
                    j = parse_ids(bare, i) or i + 1
                elif is_rare(bare[i]):
                    j = i + 1
                else:
                    i += 1; continue
                item = bare[i:j]; i = j
                if item not in PAGES and item not in by_base:
                    out('1', 'VARIANT', f'{name} variant {src}: {item}{unicode_of(item)} (no page; a variant quoted from a book)')
        for sec, key, val in walk_sources(fm):
            where = f'{name} {sec}.{key}'
            bare = LINK.sub(' ', val)
            # 1: IDS and rare characters
            i = 0
            while i < len(bare):
                ch = bare[i]
                if is_idc(ch):
                    j = parse_ids(bare, i)
                    if j is None:
                        out('1', 'BADIDS', f'{where}: incomplete IDS {bare[i:i+6]!r}'); i += 1; continue
                    item = bare[i:j]; i = j
                elif is_rare(ch):
                    item = ch; i += 1
                else:
                    if key != 're' and is_han(ch):
                        for u in by_base.get(ch, []):
                            used_bare.setdefault(u, set()).add(name)
                    i += 1; continue
                if key == 're':
                    continue
                if item in PAGES:
                    continue
                cands = by_base.get(item, [])
                for u in cands:
                    used_bare.setdefault(u, set()).add(name)
                tag = 'U+%X ' % ord(item) if len(item) == 1 else ''
                if cands:
                    out('1', 'LINKPAGE', f'{where}: {tag}{item} -> [[{"]] / [[".join(cands)}]]')
                else:
                    out('1', 'NEEDPAGE', f'{where}: {tag}{item}{unicode_of(item)}')
            # 4: placeholders
            if key == 're':
                continue
            if '?' in bare:
                out('4', 'QMARK', f'{where}: {val.strip()[:60]}')
            if '[' in bare or ']' in bare:
                out('4', 'BRACKET', f'{where}: {val.strip()[:60]}')
            if key in ('mw', 'sh'):
                p = re.findall(r'[，。：；、！？「」『』《》（）【】,.;:!()]', bare)
                if p:
                    out('4', 'PUNCT', f'{where}: {"".join(p)} in {val.strip()[:60]}')
            re_txt = (fm.get(sec.split('.')[0]) or {}) if sec else fm
            re_txt = (re_txt.get('sources') or {}).get('re') if isinstance(re_txt, dict) else None
            if re_txt and '…' in val:
                rt = ''.join(c for c in str(re_txt) if is_han(c))
                v2 = LINK.sub(lambda m: (m.group(1).split('-')[0] if len(m.group(1).split('-')[0]) == 1 else '\x00'), val)
                for m in re.finditer('…', v2):
                    a = ''.join(c for c in v2[:m.start()] if is_han(c) or c == '\x00' or c in '…□')[-2:]
                    b = ''.join(c for c in v2[m.end():] if is_han(c) or c == '\x00' or c in '…□')[:2]
                    if len(a) < 2 or len(b) < 2 or not all(is_han(c) for c in a + b):
                        continue
                    hits = [x.start() for x in re.finditer(re.escape(a) + '(.)' + re.escape(b), rt)]
                    if len(hits) == 1 and rt.count(a) == 1:
                        mid = rt[hits[0] + 2]
                        out('4', 'GAP1', f'{where}: {a}…{b}  (received: {a}{mid}{b})')

    # 2: broken links and orphans
    for t, fs in sorted(linked.items()):
        if t not in PAGES:
            out('2', 'BROKENLINK', f'[[{t}]]: {" ".join(sorted(fs))}')
    other_links = {}
    for f in ALL:
        if f.startswith(HEX):
            continue
        for m in LINK.finditer(open(f, encoding='utf-8').read()):
            other_links.setdefault(m.group(1).strip(), set()).add(stem(f))
    for u in USAGE:
        if u in linked:
            continue
        if u in used_bare:
            out('2', 'USEDBARE', f'{u}: not linked, its character is bare in {" ".join(sorted(used_bare[u])[:6])}')
            continue
        o = sorted(other_links.get(u, set()) - {u})
        out('2', 'ORPHAN', f'{u}' + (f'  (linked from {", ".join(o[:4])})' if o else '  (linked from nowhere)'))

    # 3: usage pages
    for u in USAGE:
        base = SUFFIX.match(u).group(1)
        files = PAGES[u]
        md = [f for f in files if f.endswith(u + '.md')]
        pt = [f for f in files if f.endswith('.pt-br.md')]
        rare = base.startswith('unk-') or any(is_idc(c) or is_rare(c) for c in base)
        if md:
            fm, _, _ = front(md[0])
            if rare and isinstance(fm, dict) and not (fm.get('inline_img') or fm.get('inline_text')):
                out('3', 'NOINLINE', u)
        if not pt:
            out('3', 'NOPTBR', u); continue
        txt = open(pt[0], encoding='utf-8').read()
        if '## Fatos' not in txt:
            out('3', 'NOFATOS', u)
        compound = not base.startswith('unk-') and (any(is_idc(c) for c in base) or
                   (len(base) == 1 and any(is_idc(x[:1]) for x in IDS.get(base, []))))
        if compound and 'Composição' not in txt:
            out('3', 'NOCOMP', u)
    for f in ALL:
        if not f.startswith(CHINESE):
            continue
        lines = open(f, encoding='utf-8').read().split('\n')
        for n, l in enumerate(lines):
            if not l.strip().startswith('::: figcaption'):
                continue
            prev = lines[n - 1] if n else ''
            # indented, or glued (no blank line) to a list item or its indented continuation
            if l.startswith((' ', '\t')) or (prev.strip() and (re.match(r'\s*([*+-]|\d+\.)\s', prev) or prev.startswith((' ', '\t')))):
                out('3', 'FIGINLIST', f'{os.path.relpath(f, C)}:{n + 1}')

    # 5: pages, images
    for f in ALL:
        rel = os.path.relpath(f, C)
        fm, body, raw = front(f)
        if f.endswith('.pt-br.md'):
            if f.startswith(CHINESE) and not (isinstance(fm, dict) and fm.get('title')):
                out('5', 'NOTITLE', rel)
            if not os.path.exists(f[:-len('.pt-br.md')] + '.md'):
                out('5', 'NOSTUB', rel)
        paths = [(m.group(1), m.group(2)) for m in re.finditer(r'!\[([^\]]*)\]\(([^)\s]+)', raw)]
        paths += [(None, m.group(1)) for m in re.finditer(r'src="([^"]+)"', raw)]
        if isinstance(fm, dict) and isinstance(fm.get('inline_img'), str):
            paths.append((None, fm['inline_img']))
        for alt, p in paths:
            if p.startswith('http'):
                continue
            full = os.path.join(C, p.lstrip('/')) if p.startswith('/') else os.path.join(os.path.dirname(f), p)
            if not os.path.exists(full):
                out('5', 'NOIMG', f'{rel}: {p}')
            if alt and any(is_han(c) or is_idc(c) or is_pua(c) for c in alt):
                out('5', 'ALTCJK', f'{rel}: ![{alt}]')

    counts = {}
    for cat, code, msg in rep:
        if show(cat):
            print(f'{cat} {code:10} {msg}')
            counts[(cat, code)] = counts.get((cat, code), 0) + 1
    print(f'==== fonts via {FONTLIB}; ' + ', '.join(f'{c}:{k} {n}' for (c, k), n in sorted(counts.items())))


if __name__ == '__main__':
    main()

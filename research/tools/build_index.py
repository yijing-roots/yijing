#!/usr/bin/env python3
"""Builds research/index.yaml: a per-hexagram map into every source PDF.

Run from anywhere:  python3 -I research/tools/build_index.py
Needs: pdftotext (poppler), PyYAML. Facts that came from visual inspection
(scanned PDFs, no text layer) are hardcoded below and documented.
"""
import os, re, subprocess, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), '..', 'srcmat')
HEX = os.path.join(SRC, '..', 'content', 'yijing', 'hex')


def pages_of(pdf):
    out = subprocess.run(['pdftotext', '-layout', os.path.join(SRC, pdf), '-'],
                         capture_output=True, text=True).stdout
    return out.split('\f')


# --- biroco (mw-sh-re-unicode.pdf): received number + mw seq number per hexagram
biroco = {}
kw = None
for pi, p in enumerate(pages_of('mw-sh-re-unicode.pdf'), 1):
    for line in p.splitlines():
        m = re.match(r'\s*(\d+)\.\s*（今）', line)
        if m:
            kw = int(m.group(1)); biroco[kw] = {'page': pi}
        if kw and '（竹）' in line and 'sh' not in biroco[kw]:
            biroco[kw]['sh_first_line'] = line.strip()

# --- Unearthing the Changes (edward-manuscripts.pdf): Shanghai strips
NAMES_RE = re.compile(r'\((Strips?) ([0-9a–\-]+)\)')
unearthing = {}
SH_ORDER = [4, 5, 6, 7, 8, 14, 15, 16, 17, 18, 24, 25, 26, 27, 31, 32, 33, 38, 39,
            40, 43, 44, 45, 47, 48, 49, 52, 53, 55, 56, 59, 62, 63, 64]
heads = []
for pi, p in enumerate(pages_of('edward-manuscripts.pdf'), 1):
    for line in p.splitlines():
        m = NAMES_RE.search(line)
        if m and 90 <= pi <= 170:
            heads.append((pi, m.group(2)))
assert len(heads) == len(SH_ORDER), (len(heads), heads)
for kwn, (pi, strips) in zip(SH_ORDER, heads):
    unearthing[kwn] = {'sh_page': pi, 'received_page': pi + 1, 'strips': strips}

# --- Jicheng: hexagram glyph positions found by research/tools/hexdet.py
# (pdf page -> number of hexagrams starting on it, in mw order; right-to-left)
# p19: detector missed 大畜 (mw 10); inferred from the trigram-group order
JC_COUNTS = [(15, 1), (16, 2), (17, 2), (18, 3), (19, 2), (20, 3), (21, 2), (22, 2),
             (23, 3), (24, 4), (25, 2), (26, 3), (27, 3), (28, 3), (29, 2), (30, 3),
             (31, 2), (32, 2), (33, 2), (34, 3), (35, 2), (36, 2), (37, 2), (38, 2),
             (39, 3), (40, 2), (41, 2)]
jc_page = {}
seq = 1
for page, n in JC_COUNTS:
    for i in range(n):
        jc_page[seq] = page; seq += 1
assert seq == 65

hexes = []
for k in range(1, 65):
    d = yaml.safe_load(open(os.path.join(HEX, f'Hex{k:02d}.md')).read().split('---')[1])
    s = d.get('seq', {}); names = (d.get('name') or {}).get('sources') or {}
    mw = s.get('mw')
    if k == 28:  # Hex28.md wrongly said 62 (that is Hex59); biroco + Jicheng order say 48
        mw = 48
    e = {
        'kingwen': k,
        'mw_seq': mw,
        'name_re': names.get('re'),
        'name_mw': names.get('mw'),
        'biroco_page': biroco.get(k, {}).get('page'),
        'jicheng_page': jc_page[mw],
        'jicheng_page_next_hex': jc_page.get(mw + 1),
        'shaughnessy_mw_pages': [52 + 2 * mw, 53 + 2 * mw],
    }
    if k in unearthing:
        u = unearthing[k]
        e['unearthing_sh_page'] = u['sh_page']
        e['sh_strips'] = u['strips']
        nums = [int(x) for x in re.findall(r'\d+', u['strips'])]
        e['bambu_photo_pages'] = sorted({16 + n for n in nums})
    hexes.append(e)

index = {
    'about': 'Navigation index for srcmat. All page numbers are PDF page numbers '
             '(1-based, as given to pdftoppm -f), NOT printed page numbers.',
    'pdfs': {
        'mw-sh-re-unicode.pdf': {
            'what': 'biroco: received (simplified+traditional), Mawangdui (帛), Shanghai (竹)',
            'text_layer': True,
            'notes': [
                'Hexagrams in King Wen order, see biroco_page per hexagram.',
                'Non-Unicode chars are inline images: pdftotext silently drops them '
                '(look for doubled spaces). Use pdfimages -list to see which pages have them.',
                '[...] = lacuna filled with received text: never copy it, check the manuscript.',
                'Punctuation is editorial (the manuscripts have none).',
            ],
        },
        'mawangdui-hi.pdf': {
            'what': 'Mawangdui silk photographs, 300dpi grayscale scans',
            'text_layer': False,
            'printed_page': 'pdf - 11',
            'zhouyi_pages': [14, 25],
            'layout': 'Silk split into upper (上) and lower (下) halves on facing pages. '
                      'Columns read right-to-left, labeled at the bottom (e.g. 一上 = column 1 upper half). '
                      'Each hexagram starts a new column; hexagram figure at top of column.',
            'columns_by_page': {14: '1上-16上', 15: '1下-16下', 16: '17上-32上', 17: '17下-31下',
                                18: '32上-46上', 19: '32下-46下', 20: '47上-64上', 21: '47下-64下',
                                22: '65上-80上', 23: '65下-80下', 24: '81上-96上 (二三子問 starts col 16)',
                                25: '81下-96下'},
            'commentaries_pages': [24, 48],
        },
        'mawangdui-tudo.pdf': {'what': 'low-res (128dpi color) copy of mawangdui-hi.pdf; ignore'},
        'mawangdui-jicheng.pdf': {
            'what': '長沙馬王堆漢墓簡帛集成（參）: Mawangdui transcription + notes',
            'text_layer': False,
            'zhouyi_pages': [15, 41],
            'layout': 'Hexagrams in MW order. Main text in large font with inline column '
                      'markers (e.g. "2上" = end of column 2 upper half): use them to find a char on '
                      'the silk. Numbered notes 〔一〕… follow each hexagram in smaller font.',
            'plates': 42,
        },
        'mawangdui-edward.pdf': {
            'what': 'Shaughnessy, I Ching: The Classic of Changes (1996): MW transcription+translation',
            'text_layer': 'English only (Chinese OCR is garbage)',
            'printed_page': 'pdf - 16',
            'layout': 'MW order, 2 pages per hexagram: Chinese on 52+2n, English on 53+2n (n = mw_seq)',
        },
        'edward-manuscripts.pdf': {
            'what': 'Shaughnessy, Unearthing the Changes (2014): sh, tsi, fu, wj, ma',
            'text_layer': True,
            'notes': ['Shanghai section pp.96-163: page with "(Strip N)" header is the manuscript; '
                      'the NEXT page "(Hexagram N)" is the RECEIVED text (do not copy as sh).'],
        },
        'bambu-shanghai.pdf': {
            'what': '上海博物館藏戰國楚竹書（三）',
            'text_layer': False,
            'printed_page': 'pdf - 4',
            'sections': {
                'overview_photos': [7, 14],
                'zhouyi_strip_closeups': [17, 74],
                'zhouyi_discussion_釋文考釋': [135, 218],
                'comparison_table_附錄一': [220, 254],
                'symbols_附錄二': [255, 263],
            },
            'layout': 'Close-ups: one strip per page (strip N ~ page 16+N, number at top), '
                      'cut into ~5 segments read right-to-left = top-to-bottom; editors\' '
                      'transcription printed beside it. Discussion: each strip starts with '
                      '【第N簡】 + two strip photos; strip 1 on p140, strip 58 on p218.',
        },
        'The Origin and Early Development of the Zhou Changes - Edward.pdf': {
            'what': 'Shaughnessy dissertation; text layer', 'text_layer': True},
        'mawangdui apenas caracteres.pdf': {'what': 'scanned, no text layer; not yet inspected'},
    },
    'hexagrams': hexes,
}

with open(os.path.join(HERE, '..', 'index.yaml'), 'w') as f:
    yaml.safe_dump(index, f, allow_unicode=True, sort_keys=False, width=110)
print('wrote', os.path.join(HERE, '..', 'index.yaml'))

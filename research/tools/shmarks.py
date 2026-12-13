"""shmarks.py [--write PAGE]   (PAGE: the pt-br page, or the English one, X.en.md: the table in that language)

The coloured marks of the Shanghai manuscript, read from the `sh` values of the hexagram files:
the mark after the name (in the judgement) and the mark after the last line (L6).
Prints a markdown table (received order) and the runs of equal marks; with --write, replaces
the table and the runs list in PAGE (the blocks that start with '| Nº' and '* Sequência').
A cell is the mark ([[sh-...]]), 'sem marca' (the text is there, no mark) or '—' (lost).
"""
import sys, os, re, yaml

HEX = 'content/yijing/hex'
MARK = re.compile(r'\[\[(sh-[a-z-]+)\]\]')


def sh(path, line=False):
    if not os.path.exists(path):
        return None
    fm = yaml.safe_load(open(path, encoding='utf-8').read().split('---')[1])
    v = ((fm.get('zhouyi') or {}).get('sources') or {}).get('sh')
    return v.strip() if isinstance(v, str) else None


def head(v):
    if not v or v.startswith('…'):
        return None, False
    m = MARK.search(v)
    return (m.group(1) if m else 'sem marca'), True


def tail(v):
    if not v or v.endswith('…'):
        return None, False
    m = MARK.search(v)
    return (m.group(1) if m else 'sem marca'), True


rows = []
for n in range(1, 65):
    j = sh(f'{HEX}/Hex{n:02d}.md')
    lines = [sh(f'{HEX}/Hex{n:02d}L{k}.md') for k in range(1, 7)]
    if not any(x and x != '…' for x in [j] + lines):
        continue
    fm = yaml.safe_load(open(f'{HEX}/Hex{n:02d}.md', encoding='utf-8').read().split('---')[1])
    rows.append((n, fm['name']['sources']['re'], head(j)[0], tail(lines[5])[0]))


def cell(m):
    if m is None:
        return '—'
    return m if m == 'sem marca' else f'[[{m}]]'


EN = len(sys.argv) > 2 and sys.argv[2].endswith('.en.md')
WORDS = {'sem marca': 'no mark'} if EN else {}
table = ['| Nº | Hexagram | After the name | After the last line |' if EN else '| Nº | Hexagrama | Depois do nome | Depois da última linha |', '|---|---|---|---|']
for n, name, h, t in rows:
    table.append(f'| [[Hex{n:02d}]] | {name} | {WORDS.get(cell(h), cell(h))} | {WORDS.get(cell(t), cell(t))} |')

# runs: the visible marks in received order (head, then tail), equal neighbours grouped
seq = []
for n, name, h, t in rows:
    for m in (h, t):
        if m and m != 'sem marca':
            if seq and seq[-1][0] == m:
                if seq[-1][1][-1] != n:
                    seq[-1][1].append(n)
            else:
                seq.append((m, [n]))
RUNS = '* Sequence of the visible marks, in the received order (each hexagram counts by the marks it has):' if EN else \
    '* Sequência das marcas visíveis, na ordem recebida (cada hexagrama conta pelas marcas que tem):'
runs = [RUNS]
for m, ns in seq:
    runs.append(f'    * [[{m}]]: ' + ', '.join(f'{x}' for x in ns))

out = '\n'.join(table) + '\n\n' + '\n'.join(runs) + '\n'
if len(sys.argv) > 2 and sys.argv[1] == '--write':
    page = sys.argv[2]
    text = open(page, encoding='utf-8').read()
    text = re.sub(r'\| Nº \|.*?\n(?=\n)', '\n'.join(table) + '\n', text, count=1, flags=re.S)
    text = re.sub(r'\* (Sequência das marcas|Sequence of the visible marks).*?\n(?=\n|$)', '\n'.join(runs) + '\n', text, count=1, flags=re.S)
    open(page, 'w', encoding='utf-8').write(text)
else:
    print(out)

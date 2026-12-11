#!/usr/bin/env python3
"""Correct the typing and conversion slips of our Wikisource texts (research/texts).

The rules are in research/tools/textfix_rules.tsv (one per line, tab-separated):
    BOOK  KIND  OLD  NEW  REASON
BOOK is a folder (or BOOK.txt) of research/texts, or BOOK/FILE.txt for one file.
KIND is `lit` (replace the literal OLD by NEW) or `re` (OLD is a Python regex, NEW its replacement;
use look-arounds so that only the slip itself is replaced). Lines starting with # are comments.

Every change is appended to research/texts/CORRECTIONS.tsv (file, line, was, now, reason).
The rules only match the slip, so a second run changes nothing; after a new download (wsget.py),
run this again. `--dry` prints the changes without writing.
"""
import sys, os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEXTS = os.path.join(ROOT, 'research', 'texts')
RULES = os.path.join(ROOT, 'research', 'tools', 'textfix_rules.tsv')
LOG = os.path.join(TEXTS, 'CORRECTIONS.tsv')


def files_of(book):
    p = os.path.join(TEXTS, book)
    if book.endswith('.txt'):
        return [p] if os.path.isfile(p) else []
    if os.path.isdir(p):
        return sorted(glob.glob(p + '/**/*.txt', recursive=True))
    return [p + '.txt'] if os.path.isfile(p + '.txt') else []


def main():
    dry = '--dry' in sys.argv
    rows = []
    unused = []
    for n, line in enumerate(open(RULES, encoding='utf-8'), 1):
        if not line.strip() or line.startswith('#'):
            continue
        parts = line.rstrip('\n').split('\t')
        if len(parts) < 5:
            sys.exit(f'{RULES}:{n}: expected 5 columns: {line!r}')
        book, kind, old, new, reason = parts[:5]
        fs = files_of(book)
        if not fs:
            sys.exit(f'{RULES}:{n}: no such book {book}')
        rx = re.compile(re.escape(old) if kind == 'lit' else old)
        used = 0
        for f in fs:
            t = open(f, encoding='utf-8').read()
            out, pos, changed = [], 0, False
            for m in rx.finditer(t):
                rep = new if kind == 'lit' else m.expand(new)
                if rep == m.group(0):
                    continue
                a, b = max(0, m.start() - 6), min(len(t), m.end() + 6)
                was = t[a:b].replace('\n', '⏎')
                now = (t[a:m.start()] + rep + t[m.end():b]).replace('\n', '⏎')
                rows.append((os.path.relpath(f, TEXTS), str(t.count('\n', 0, m.start()) + 1), was, now, reason))
                out.append(t[pos:m.start()]); out.append(rep); pos = m.end(); changed = True
                used += 1
            if changed and not dry:
                out.append(t[pos:])
                open(f, 'w', encoding='utf-8').write(''.join(out))
        if not used:
            unused.append(f'{n}: {book} {old}')
    for r in rows:
        print('\t'.join(r))
    print(f'{len(rows)} changes', file=sys.stderr)
    if unused:
        print('rules that changed nothing (already applied, or wrong):', *unused, sep='\n  ', file=sys.stderr)
    if rows and not dry:
        new = not os.path.exists(LOG)
        with open(LOG, 'a', encoding='utf-8') as o:
            if new:
                o.write('file\tline\twas\tnow\treason\n')
            for r in rows:
                o.write('\t'.join(r) + '\n')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Set (or insert) a source text in a hexagram file.

  python3 -I setsrc.py FILE KEY VALUE [--section zhouyi|name]

Replaces `KEY:` inside `<section>: ... sources:` (single-line or `|` block form)
with a single-line `KEY: VALUE`; inserts it after the last existing source key if
absent.  VALUE '-' deletes the key.  Prints the old value.
"""
import re, sys, argparse

ap = argparse.ArgumentParser()
ap.add_argument('file'); ap.add_argument('key'); ap.add_argument('value')
ap.add_argument('--section', default='zhouyi')
a = ap.parse_args()
s = open(a.file, encoding='utf-8').read()

# locate section block: from "<section>:" (col 0) to next col-0 key or end of front matter
m = re.search(rf'^{a.section}:.*\n', s, re.M)
if not m: sys.exit(f'{a.file}: no section {a.section}')
start = m.end()
m2 = re.search(r'^(?:[A-Za-z_]+:|---)', s[start:], re.M)
end = start + (m2.start() if m2 else len(s) - start)
block = s[start:end]
sm = re.search(r'^  sources:\n', block, re.M)
if not sm: sys.exit(f'{a.file}: no sources in {a.section}')
src_start = sm.end()
# sources entries: lines indented 4 (key) or 6+ (continuation)
lines = block[src_start:].split('\n')
n = 0
while n < len(lines) and (lines[n].startswith('    ') or lines[n] == ''):
    if lines[n] == '' and (n + 1 >= len(lines) or not lines[n + 1].startswith('    ')): break
    n += 1
entries = lines[:n]; rest = lines[n:]
# group entries
groups = []
for l in entries:
    if re.match(r'^    \S', l): groups.append([l])
    elif groups: groups[-1].append(l)
old = None
# values YAML would misread (leading [[wikilink]], '-', ': ' ...) go into a | block
plain_ok = not re.match(r'^[\[\]{}&*!|>%@`#,?:\-\'"]', a.value) and ': ' not in a.value and ' #' not in a.value
newline = f'    {a.key}: {a.value}' if plain_ok else f'    {a.key}: |\n      {a.value}'
for i, g in enumerate(groups):
    if re.match(rf'^    {re.escape(a.key)}:', g[0]):
        old = '\n'.join(g)
        if a.value == '-': groups.pop(i)
        else: groups[i] = [newline]
        break
else:
    if a.value != '-': groups.append([newline])
newblock = block[:src_start] + '\n'.join('\n'.join(g) for g in groups) + ('\n' if rest else '') + '\n'.join(rest)
s = s[:start] + newblock + s[end:]
import yaml
try:
    yaml.safe_load(s.split('---')[1])
except yaml.YAMLError as e:
    sys.exit(f'{a.file}: refusing to write, front matter would not parse: {e}')
open(a.file, 'w', encoding='utf-8').write(s)
print(f'{a.file} {a.section}.{a.key}: {old!r} -> {a.value!r}')

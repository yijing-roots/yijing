#!/usr/bin/env python3
"""The senses in pencil: which character page has a decided sense as its title, and where it comes from.

  senses.py where C [C...]          every place that already translates C (names, lines), the readings and the drafts that write it
  senses.py set C PT EN --from "Hex55L2; Hex44"   the sense becomes the title, the old title goes to drawing_title
  senses.py unset C [C...]          back to the drawing, "(a interpretar)"
  senses.py check                   each sense of research/senses.yaml against the titles and the translations it comes from
  senses.py list

The register is research/senses.yaml (written by set / unset). Run from anywhere in the repository."""
import argparse, glob, os, re, sys
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
REG = os.path.join(ROOT, 'research', 'senses.yaml')
OPEN = {'pt-br': '(a interpretar)', 'en': '(to be interpreted)'}
HEAD = ('# The senses given to character pages, in pencil (written by research/tools/senses.py).\n'
        '# from: where the sense comes from (a page with our translation, or a talk).\n')


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def write(p, s):
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)


def page(c, ext):
    return os.path.join(ROOT, 'content', 'chinese', f'{c}.{ext}')


def register():
    return (yaml.safe_load(read(REG)) or {}) if os.path.exists(REG) else {}


def save(reg):
    write(REG, HEAD + yaml.safe_dump(reg, allow_unicode=True, sort_keys=False, width=1000))


def front(p):
    m = re.match(r'---\n(.*?)\n---', read(p), re.S)
    return yaml.safe_load(m[1]) if m else {}


def title(c, lang):
    return front(page(c, lang + '.md')).get('title')


def phrases(node):
    """every {o, t} pair inside a translations block, with its language"""
    for lang, items in (node or {}).items():
        stack = [items]
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack += reversed(x)
            elif isinstance(x, dict):
                if 'o' in x and 't' in x:
                    yield lang, str(x['o']), str(x['t'])
                else:
                    stack += reversed(list(x.values()))


def translations():
    for p in sorted(glob.glob(os.path.join(ROOT, 'content/yijing/hex/*.md'))):
        try:
            d = front(p)
        except yaml.YAMLError:
            print('unreadable front matter:', p, file=sys.stderr)
            continue
        for part, v in (d or {}).items():
            if isinstance(v, dict) and v.get('translations'):
                for lang, o, t in phrases(v['translations']):
                    yield os.path.basename(p)[:-3], part, lang, o, t


def where(chars):
    tr = list(translations())
    for c in chars:
        print(f'== {c}  {title(c, "pt-br") if os.path.exists(page(c, "pt-br.md")) else "(no page)"}')
        r = register().get(c)
        if r:
            print('   in pencil:', r)
        for name, part, lang, o, t in tr:
            if c in o:
                print(f'   {name} {part} [{lang}] {o} = {t}')
        for pat in ('content/yijing/interpretation/*.md', 'drafts/*.md'):
            for p in sorted(glob.glob(os.path.join(ROOT, pat))):
                for n, line in enumerate(read(p).splitlines(), 1):
                    if c in line:
                        print(f'   {os.path.relpath(p, ROOT)}:{n}: {line.strip()[:160]}')


def put_title(p, new):
    s, n = re.subn(r'^title: .*$', lambda m: f'title: "{new}"', read(p), count=1, flags=re.M)
    assert n == 1, p
    write(p, s)


def put_stub(c, en, drawing):
    p = page(c, 'md')
    s, n = re.subn(r'^  en: .*$', lambda m: f'  en: "{en}"', read(p), count=1, flags=re.M)
    assert n == 1, p
    s = re.sub(r'^drawing_title:\n(?:  .*\n)+', '', s, flags=re.M)
    if drawing:
        end = s.index('\n---', 4) + 1
        s = s[:end] + f'drawing_title:\n  pt-br: "{drawing["pt-br"]}"\n  en: "{drawing["en"]}"\n' + s[end:]
    write(p, s)


def set_sense(c, pt, en, source):
    old = {l: title(c, l) for l in OPEN}
    for l, t in old.items():
        if OPEN[l] not in (t or ''):
            sys.exit(f'{c}: the {l} title is already decided: {t} (unset it first)')
    drawing = {l: re.sub(r'\s+', ' ', t.replace(OPEN[l], '')) for l, t in old.items()}
    new = {}
    for l, sense in (('pt-br', pt), ('en', en)):
        d = re.sub(rf'\s*\({c}\)$', '', drawing[l])
        d = re.sub(r'\s*\([^)]*\)', '', d).strip()  # no brackets inside the brackets
        new[l] = f'{sense} ({d}) ({c})'
        put_title(page(c, l + '.md'), new[l])
    put_stub(c, new['en'], drawing)
    reg = register()
    reg[c] = {'pt-br': pt, 'en': en, 'from': source}
    save(reg)
    print(f'{c}: {new["pt-br"]} | {new["en"]}')


def unset(c):
    d = front(page(c, 'md')).get('drawing_title') or sys.exit(f'{c}: no drawing_title, nothing to go back to')
    old = {l: re.sub(rf'\s*\({c}\)$', '', d[l]) + f' {OPEN[l]} ({c})' for l in OPEN}
    for l in OPEN:
        put_title(page(c, l + '.md'), old[l])
    put_stub(c, old['en'], None)
    reg = register()
    reg.pop(c, None)
    save(reg)
    print(f'{c}: {old["pt-br"]} | {old["en"]}')


def check():
    bad, tr = 0, list(translations())
    for c, r in register().items():
        for l in OPEN:
            if not (title(c, l) or '').startswith(r[l]):
                bad += 1
                print(f'{c}: the {l} title is "{title(c, l)}", the register says "{r[l]}"')
        for src in re.findall(r'Hex\d\d(?:L\d|_ALL)?(?![\w+~])', r['from']):
            if not any(n == src and c in o for n, _, _, o, _ in tr):
                bad += 1
                print(f'{c}: no translation on {src} has it any more')
    print(f'{len(register())} senses, {bad} to look at')
    return bad


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest='cmd', required=True)
    for n in ('where', 'unset'):
        s.add_parser(n).add_argument('chars', nargs='+')
    p = s.add_parser('set')
    for n in ('char', 'pt', 'en'):
        p.add_argument(n)
    p.add_argument('--from', dest='source', required=True)
    s.add_parser('check')
    s.add_parser('list')
    o = a.parse_args()
    if o.cmd == 'where':
        where(o.chars)
    elif o.cmd == 'set':
        set_sense(o.char, o.pt, o.en, o.source)
    elif o.cmd == 'unset':
        for c in o.chars:
            unset(c)
    elif o.cmd == 'check':
        sys.exit(1 if check() else 0)
    else:
        for c, r in register().items():
            print(c, '|', r['pt-br'], '|', r['en'], '|', r['from'])


if __name__ == '__main__':
    main()

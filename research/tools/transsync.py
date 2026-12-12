#!/usr/bin/env python3
"""transsync.py: what to translate, pt-br -> en or en -> pt-br, since the last translation pass.

usage: transsync.py en|pt-br [--diff] [--all] [FOLDER...]   the pages to translate into that language
       transsync.py en|pt-br --mark                         the marker of that language := HEAD (after a pass)
       transsync.py --person                                recompute person_pages (git blame) in the yaml

Where the text of a page X lives (see CLAUDE.md, "Translation"): `X.md` is the stub (front matter: the
title in every language, pinyin, inline_img…; a body there only when it is language-neutral, e.g. a
bibliographic reference, and it is then shown in every language without a file of its own), `X.pt-br.md`
the Portuguese text, `X.en.md` the English text. The character pages are their own source (their marker
lines, @FORMS@ @ZHOUYI@ @TEXTS@, are filled by the generator; until 2026-12-12 they were written from
templates in research/charmanual, and a marker older than that is compared with the template it had);
the symbol pages are written by research/symbols/pages.py (edit the data there, not the pages).

notes/translation.yaml keeps, per target language, the commit up to which the source language is
reflected in it (`en: <commit>`: the pt-br text up to that commit is in English). The listing has:
  * changed: source text changed since the marker, and the page already has text in the target
    language (--diff prints `git diff <marker> -- <source file>`);
  * new: source text, no text in the target language (never translated);
grouped by folder. Pages of `person_pages` (with lines written by the person: their own words, which go
through a PR and their review) and of `hold` (pages of an open PR) are left out and counted apart;
--all lists them too. Exit code 0.
"""
import sys, os, re, subprocess, collections, concurrent.futures as cf

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
YAML = os.path.join(R, 'notes/translation.yaml')
LANGS = ('pt-br', 'en')
OTHER = {'en': 'pt-br', 'pt-br': 'en'}
PERSON = ('Caue Joffe', 'Cauê Waneck')   # the person's git names (Claude commits as "Claude")


def git(*a):
    return subprocess.run(['git', *a], cwd=R, capture_output=True, text=True).stdout


def body(path):
    """the text of a markdown file after its front matter ('' when missing)"""
    if not os.path.exists(path): return ''
    raw = open(path).read()
    m = re.match(r'---\n.*?\n---\n?(.*)$', raw, re.S)
    return (m.group(1) if m else raw).strip()


# --- notes/translation.yaml (written by hand-free code, so the format stays simple) ---
def load():
    import yaml
    return yaml.safe_load(open(YAML)) if os.path.exists(YAML) else {}


HEADER = """# Translation markers (research/tools/transsync.py; CLAUDE.md "Translation").
# en: the pt-br text up to this commit is reflected in English; pt-br: the English text up to this
# commit is reflected in Portuguese. `transsync.py LANG --mark` sets it to HEAD after a pass.
# person_pages: pages whose text has lines written by the person (git blame; `transsync.py --person`):
# they are translated only through a PR the person reviews. hold: pages of an open PR (not touched).
"""


def save(d):
    out = [HEADER]
    for k in LANGS: out.append(f'{k}: {d.get(k) or ""}')
    for k in ('hold', 'person_pages'):
        out.append(f'{k}:')
        for p in d.get(k) or []: out.append(f'  - "{p}"')
    open(YAML, 'w').write('\n'.join(out) + '\n')


# --- the pages ---
def pages():
    """{page key: (folder, source file per language)}: content pages by stub (X.md)"""
    out = {}
    for root, ds, fs in os.walk(os.path.join(R, 'content')):
        rel = os.path.relpath(root, R)
        if rel.startswith(('content/assets', 'content/yijing/hex')): continue   # terms; hexagram pages are front matter
        for f in fs:
            if not f.endswith('.md') or re.search(r'\.(pt-br|en)\.md$', f): continue
            stem = os.path.join(rel, f[:-3])
            out[stem] = (rel, {'base': stem + '.md', 'pt-br': stem + '.pt-br.md', 'en': stem + '.en.md'})
    return out


def template_at(mark, f):
    """the old template of a character page at commit MARK, as the page it became (research/charmanual/C.md for
    content/chinese/C.pt-br.md, C.en.md for C.en.md; its prose with the sources named as srcnames.py does, as the
    move of 2026-12-12 wrote it), or None when MARK has no such template"""
    m = re.fullmatch(r'content/chinese/([^/.]+)\.(pt-br|en)\.md', f)
    if not m or not mark: return None
    old = 'research/charmanual/%s%s.md' % (m.group(1), '' if m.group(2) == 'pt-br' else '.en')
    r = subprocess.run(['git', 'show', f'{mark}:{old}'], cwd=R, capture_output=True, text=True)
    if r.returncode: return None
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import srcnames
    mk = re.compile(r'@(FORMS|FORMS:.|ZHOUYI|TEXTS)@')
    ls = r.stdout.split('\n')
    fm = [i for i, l in enumerate(ls) if l == '---'][:2]
    body = fm[1] + 1 if len(fm) == 2 and fm[0] == 0 else 0
    return '\n'.join(l if i < body or mk.fullmatch(l) else srcnames.convert_line(l) for i, l in enumerate(ls))


def changed(mark, f, changed_files, cache={}):
    """whether the source file F changed since MARK (a character page: against its old template when MARK had one)"""
    if f not in changed_files: return False
    if f not in cache:
        old = template_at(mark, f)
        cache[f] = True if old is None else old != open(os.path.join(R, f)).read()
    return cache[f]


def listing(tgt, args):
    d = load()
    src = OTHER[tgt]
    mark = d.get(tgt)
    show_diff = '--diff' in args; every = '--all' in args
    folders = [a.rstrip('/') for a in args if not a.startswith('--')]
    skip = set(d.get('person_pages') or []) | set(d.get('hold') or [])
    changed_files = set(git('diff', '--name-only', mark, '--', 'content').split('\n')) if mark else set()
    groups = collections.defaultdict(lambda: {'changed': [], 'new': []})
    held = []
    for stem, (folder, files) in sorted(pages().items()):
        if folders and not any(folder == f or folder.startswith(f + '/') or folder == 'content/' + f or folder.startswith('content/' + f + '/') for f in folders): continue
        s = files[src] if body(os.path.join(R, files[src])) else None
        if not s: continue   # nothing to translate from
        t = files[tgt] if body(os.path.join(R, files[tgt])) else None   # its own file only: the stub's body is not a translation
        names = {f for f in files.values() if f}
        if names & skip and not every: held.append(stem); continue
        if not t: groups[folder]['new'].append(s)
        elif changed(mark, s, changed_files): groups[folder]['changed'].append(s)
    n = 0
    for folder in sorted(groups):
        g = groups[folder]
        if not g['changed'] and not g['new']: continue
        print(f'== {folder}: {len(g["changed"])} changed, {len(g["new"])} new'
              + ('  (written by research/symbols/pages.py)' if folder == 'content/symbols' else ''))
        for f in g['changed']:
            print('  changed', f); n += 1
            if show_diff:
                old = template_at(mark, f)
                if old is None: print(git('diff', mark, '--', f))
                else:
                    import difflib
                    print('\n'.join(difflib.unified_diff(old.split('\n'), open(os.path.join(R, f)).read().split('\n'), f'{mark[:8]}:template', f, lineterm='')))
        for f in g['new']: print('  new    ', f); n += 1
    print(f'{n} page(s) to translate into {tgt} (marker {mark or "none"}); {len(held)} left out (person_pages / hold'
          + ('' if every else ', --all lists them') + ')')


# --- the person's pages ---
def person_lines(f):
    """the lines of a file that the person wrote and that are text (not a front matter, a blank or an image line)"""
    out = git('blame', '-w', '-M', '-C', '--line-porcelain', 'HEAD', '--', f)
    lines, author = [], None
    for l in out.split('\n'):
        if l.startswith('author '): author = l[7:]
        elif l.startswith('\t'): lines.append((author, l[1:]))
    n, fm, hexf = 0, 0, '/yijing/hex/' in f
    for i, (a, l) in enumerate(lines):
        if l == '---' and fm < 2 and (i == 0 or fm == 1): fm += 1; continue
        if a not in PERSON: continue
        if hexf:   # the hexagram pages: only the translations are the person's text (the sources are transcriptions)
            if re.match(r'\s*(-\s*)?(t|note|alt):\s*\S', l): n += 1
        elif fm != 1:
            s = l.strip()
            if s and not re.fullmatch(r'[*\s-]*!\[[^\]]*\]\([^)]*\)\s*(\[\[[^\]]*\]\])?', s): n += 1
    return n


def person():
    files = [f for f in git('ls-files', 'content').split('\n')
             if f.endswith('.md') and not f.startswith('content/assets/translate')]
    touched = set(git('log', '--format=', '--name-only', *[f'--author={p}' for p in PERSON]).split('\n'))
    with cf.ThreadPoolExecutor(16) as ex:
        counts = dict(zip(files, ex.map(person_lines, files)))
    found = sorted(f for f, k in counts.items() if k)
    d = load(); d['person_pages'] = found; save(d)
    for f in found: print(counts[f], f)
    print(f'{len(found)} file(s) with lines by the person ({len(touched)} files ever touched by them) -> {YAML}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--person']: person()
    elif a and a[0] in LANGS and '--mark' in a:
        d = load(); d[a[0]] = git('rev-parse', 'HEAD').strip(); save(d); print(a[0], '->', d[a[0]])
    elif a and a[0] in LANGS: listing(a[0], a[1:])
    else: print(__doc__); sys.exit(2)

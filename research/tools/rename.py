#!/usr/bin/env python3
"""Rename a page of the site, leaving a redirect at the old name (so old links and bookmarks keep working).

usage: rename.py OLD NEW [--no-redirect] [-n|--dry-run]

OLD  the page: its name as in [[OLD]], or its path in content (`sources/集韻`, `content/sources/集韻.md`)
     when the name is in several folders
NEW  the new name (same folder), or a path `folder/Name` to move it to another folder of content

What it does (run from the repository root):
* `git mv` the page's own files: OLD.md, OLD.pt-br.md, OLD.en.md (not the companions OLD+ / OLD~: it says
  when they exist; rename them with their own call);
* writes the redirect stub OLD.md: the titles of the old files and `redirect: NEW` (the generator writes it as
  a small page that sends the reader to NEW in the same language); with --no-redirect, nothing is left;
* rewrites the links [[OLD]], [[OLD|text]] and [[folder/OLD…]] to NEW in content/ and in research/ (the
  templates and data: charmanual, oldcomm, uses/curated.md, the scripts…; not research/texts and images),
  and lists the files changed;
* lists the lines of research/ and notes/ that name the old files (`OLD.md`, `OLD.pt-br.md`…), and the lines of
  the scripts that have 'OLD' as a string (e.g. the srcnames.py table), to check by hand.
Then build with `cargo run -- --check --no-fonts`: an [[OLD]] left somewhere is a warning that names the new one.
"""
import os, re, subprocess, sys
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CONTENT = os.path.join(ROOT, 'content')
LANGS = ['pt-br', 'en']
TEXT_EXT = ('.md', '.py', '.yaml', '.yml', '.txt', '.tsv', '.json', '.csv')
SKIP = ('research/texts', 'research/images')


def page_files(folder, name):
    """the page's own files that exist: (suffix, path)"""
    out = []
    for suf in ['.md'] + ['.%s.md' % l for l in LANGS]:
        p = os.path.join(folder, name + suf)
        if os.path.exists(p): out.append((suf, p))
    return out


def find_page(old):
    """(folder, name) of the page OLD (a name or a path in content)"""
    o = old[len('content/'):] if old.startswith('content/') else old
    for suf in ['.%s.md' % l for l in LANGS] + ['.md']:
        if o.endswith(suf): o = o[:-len(suf)]; break
    if '/' in o:
        folder, name = os.path.join(CONTENT, os.path.dirname(o)), os.path.basename(o)
        return (folder, name) if page_files(folder, name) else None
    hits = sorted({d for d, _, fs in os.walk(CONTENT) for f in fs
                   if f in (o + '.md',) + tuple('%s.%s.md' % (o, l) for l in LANGS)})
    if len(hits) > 1:
        sys.exit('%s is in several folders: %s; give its path' % (o, ', '.join(os.path.relpath(h, CONTENT) for h in hits)))
    return (hits[0], o) if hits else None


def front(path):
    """the front matter of a file, as a dict ({} when there is none)"""
    t = open(path, encoding='utf-8').read()
    m = re.match(r'---\n(.*?)\n---', t, re.S)
    return (yaml.safe_load(m.group(1)) or {}) if m else {}


def titles(files):
    """the titles of the old files, by language (a plain title in OLD.md is English, in OLD.<lang>.md that language)"""
    out = {}
    for suf, p in files:
        t = front(p).get('title')
        lang = 'en' if suf == '.md' else suf[1:-3]
        if isinstance(t, dict): out.update({k: v for k, v in t.items() if k not in out or suf != '.md'})
        elif t: out[lang] = t
    return out


def stub(ts, new_name):
    q = lambda s: '"%s"' % str(s).replace('\\', '\\\\').replace('"', '\\"')
    lines = ['---', 'title:'] + ['  %s: %s' % (l, q(ts[l])) for l in ['en'] + [x for x in ts if x != 'en'] if l in ts]
    return '\n'.join(lines + ['redirect: %s' % q(new_name), '---', ''])


def link_re(old_name, old_rel):
    """[[OLD]], [[OLD|…]], [[OLD#…]], and the same with a path ending in the old folder"""
    parts = old_rel.split('/')[:-1]
    paths = ['/'.join(parts[i:]) + '/' for i in range(len(parts))]
    pre = '(?:%s)?' % '|'.join(re.escape(p) for p in paths) if paths else ''
    return re.compile(r'\[\[%s%s(?=[\]|#])' % (pre, re.escape(old_name)))


def text_files():
    for base in ('content', 'research'):
        for d, dirs, fs in os.walk(os.path.join(ROOT, base)):
            rel = os.path.relpath(d, ROOT)
            if any(rel == s or rel.startswith(s + '/') for s in SKIP): dirs[:] = []; continue
            for f in fs:
                if f.endswith(TEXT_EXT): yield os.path.join(d, f)


def main(argv):
    flags = {a for a in argv if a.startswith('-')}
    args = [a for a in argv if not a.startswith('-')]
    if len(args) != 2 or flags - {'--no-redirect', '-n', '--dry-run'}: sys.exit(__doc__)
    dry, redirect = bool(flags & {'-n', '--dry-run'}), '--no-redirect' not in flags
    found = find_page(args[0])
    if not found: sys.exit('no page %s in content/' % args[0])
    folder, old_name = found
    new = args[1][:-3] if args[1].endswith('.md') else args[1]
    new_folder = os.path.join(CONTENT, os.path.dirname(new)) if '/' in new else folder
    new_name = os.path.basename(new)
    if '[' in new_name or ']' in new_name or '|' in new_name: sys.exit('a page name cannot have [ ] |')
    if (new_folder, new_name) == (folder, old_name): sys.exit('same name')
    taken = find_page(new_name) if '/' not in new_name else None
    if taken or page_files(new_folder, new_name):
        sys.exit('a page %s already exists (%s): links would be ambiguous' % (new_name, os.path.relpath((taken or (new_folder,))[0], ROOT)))
    files = page_files(folder, old_name)
    old_rel = os.path.relpath(os.path.join(folder, old_name), CONTENT)
    print('%s%s → %s' % ('(dry run) ' if dry else '', old_rel, os.path.relpath(os.path.join(new_folder, new_name), CONTENT)))

    ts = titles(files)
    for suf, p in files:
        dest = os.path.join(new_folder, new_name + suf)
        print('  git mv %s %s' % (os.path.relpath(p, ROOT), os.path.relpath(dest, ROOT)))
        if not dry:
            os.makedirs(new_folder, exist_ok=True)
            subprocess.run(['git', 'mv', p, dest], cwd=ROOT, check=True)
    if redirect:
        p = os.path.join(folder, old_name + '.md')
        print('  redirect stub %s (redirect: %s)' % (os.path.relpath(p, ROOT), new_name))
        if not dry:
            open(p, 'w', encoding='utf-8').write(stub(ts, new_name))
            subprocess.run(['git', 'add', p], cwd=ROOT, check=True)

    rx = link_re(old_name, old_rel)
    changed = []
    for f in text_files():
        try: t = open(f, encoding='utf-8').read()
        except (UnicodeDecodeError, OSError): continue
        n = len(rx.findall(t))
        if not n: continue
        changed.append((os.path.relpath(f, ROOT), n))
        if not dry: open(f, 'w', encoding='utf-8').write(rx.sub('[[' + new_name, t))
    print('links rewritten [[%s]] → [[%s]]:%s' % (old_name, new_name, '' if changed else ' none'))
    for f, n in sorted(changed): print('  %s (%d)' % (f, n))

    names = [old_name + s for s in ['.md'] + ['.%s.md' % l for l in LANGS]]
    hand = []
    for base in ('research', 'notes'):
        for d, dirs, fs in os.walk(os.path.join(ROOT, base)):
            rel = os.path.relpath(d, ROOT)
            if any(rel == s or rel.startswith(s + '/') for s in SKIP): dirs[:] = []; continue
            for f in fs:
                if not f.endswith(TEXT_EXT) or os.path.join(d, f) == os.path.abspath(__file__): continue
                try: lines = open(os.path.join(d, f), encoding='utf-8').read().split('\n')
                except (UnicodeDecodeError, OSError): continue
                # in the scripts, also the name as a string (e.g. the srcnames.py table: '集韻': 'Jiyun')
                look = names + (["'%s'" % old_name, '"%s"' % old_name] if f.endswith('.py') else [])
                hand += ['  %s:%d: %s' % (os.path.join(rel, f), i + 1, l.strip()[:120]) for i, l in enumerate(lines) if any(n in l for n in look)]
    if hand: print('lines naming the old files (check by hand):'); print('\n'.join(hand))
    for c in '+~':
        if page_files(folder, old_name + c):
            print('note: the companion %s%s exists: rename it too: rename.py "%s%s" "%s%s"' % (old_name, c, old_name, c, new_name, c))


if __name__ == '__main__':
    main(sys.argv[1:])

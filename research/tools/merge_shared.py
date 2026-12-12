#!/usr/bin/env python3
"""merge_shared.py: a section-aware three-way merge for the shared files that every agent appends to.

  notes/review.md (and any markdown)          sections by heading ("## X"); lines merged (diff3) within their section
  research/chardata/forms.yaml                one entry per key ("C: {...}"); entries changed on both sides are
                                              merged field by field (zt, comp, the index lists)
  titles.tsv (any)                            one line per character (first column; the old research/charmanual/titles.tsv)

Each section or entry is merged with its base (the common ancestor): what one side added is kept, what one
side changed or removed (and the other left as it was) is changed or removed, and new lines go under their own
heading, after the line that comes before them on their side. When both sides changed the same thing, ours is
kept, theirs is added after it (markdown) or reported (forms.yaml, titles.tsv): check the lines printed as
"CONFLICT". Then run the build (and research/uses/check.py when Usos antigos changed).

usage:
  merge_shared.py BASE OURS THEIRS [PATH]   as a git merge driver: writes the result into OURS; exit code 1 when
                                            there was a conflict (git then leaves the file marked as conflicted)
  merge_shared.py --file PATH...            during a conflicted `git merge`: takes the three versions from the git
                                            index (stages 1, 2, 3), writes the merged PATH; `git add PATH` after a look

To make git use it on every merge (once per clone; .gitattributes, in git, names the files):
  git config merge.sections.name "section-aware merge (research/tools/merge_shared.py)"
  git config merge.sections.driver "python3 research/tools/merge_shared.py %O %A %B %P"
"""
import sys, os, re, subprocess, difflib
import yaml

conflicts = []

def _hunks(b, x):
    """the changes base -> x as (i1, i2, lines): b[i1:i2] becomes lines"""
    sm = difflib.SequenceMatcher(None, b, x, autojunk=False)
    return [(i1, i2, x[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']

def _apply(b, lo, hi, hs):
    out, i = [], lo
    for i1, i2, ls in hs: out += b[i:i1] + ls; i = i2
    return out + b[i:hi]

def merge_lines(b, o, t, where):
    """three-way merge of one section (diff3): changes of one side are applied; where both sides changed
    the same place, ours comes first, then the lines of theirs that ours does not have"""
    if o == t: return o
    if b == o: return t
    if b == t: return o
    hs = sorted([(i1, i2, ls, 'o') for i1, i2, ls in _hunks(b, o)] + [(i1, i2, ls, 't') for i1, i2, ls in _hunks(b, t)],
                key=lambda h: (h[0], h[1]))
    groups = []
    for h in hs:   # overlapping hunks (or two insertions at the same place) form one group
        g = groups[-1] if groups else None
        if g and (h[0] < g[1] or h[0] == g[0] == h[1] or (h[0] == g[1] and h[0] == h[1] and g[0] == g[1])):
            g[1] = max(g[1], h[1]); g[2].append(h)
        else: groups.append([h[0], h[1], [h]])
    out, i = [], 0
    for lo, hi, g in groups:
        out += b[i:lo]; i = hi
        ho = [h[:3] for h in g if h[3] == 'o']; ht = [h[:3] for h in g if h[3] == 't']
        if not ho: out += _apply(b, lo, hi, ht); continue
        if not ht: out += _apply(b, lo, hi, ho); continue
        vo, vt = _apply(b, lo, hi, ho), _apply(b, lo, hi, ht)
        if vo == vt: out += vo; continue
        if lo < hi: conflicts.append(f'{where}: both sides changed the same lines; kept ours, then theirs: check them')
        out += vo + [l for l in vt if l not in vo or not l.strip()]
    return out + b[i:]

# --- markdown: sections by heading ---
def md_sections(text):
    secs, cur, key = [], [], None
    for l in text.split('\n'):
        if l.startswith('## '):
            secs.append((key, cur)); key, cur = l, [l]
        else: cur.append(l)
    secs.append((key, cur))
    return secs

def merge_keyed(bs, os_, ts, merge_one):
    """sections [(key, value)]: ours' order; theirs' new keys after the key before them on their side"""
    bd, od, td = dict(bs), dict(os_), dict(ts)
    out = []
    for k, v in os_:
        if k in bd and k not in td and bd[k] == v and not isinstance(k, tuple): continue   # removed by theirs, untouched by us
        if k not in td: out.append((k, v)); continue
        out.append((k, merge_one(k, bd.get(k), v, td[k])))
    keys = [k for k, _ in out]
    for n, (k, v) in enumerate(ts):
        if k in od or (k in bd and bd[k] == v): continue             # ours has it, or we removed it
        if k in bd and k not in od: conflicts.append(f'{k}: removed by ours, changed by theirs: kept theirs')
        prev = next((ts[j][0] for j in range(n - 1, -1, -1) if ts[j][0] in keys), None)
        i = keys.index(prev) + 1 if prev in keys else len(out)
        out.insert(i, (k, v)); keys.insert(i, k)
    return out

def merge_md(b, o, t):
    def one(k, bv, ov, tv):
        # the blank lines at the end of a section stay as ours has them
        def split(v):
            v = list(v or []); tail = []
            while v and not v[-1].strip(): tail.insert(0, v.pop())
            return v, tail
        (bb, _), (oo, otail), (tt, _) = split(bv), split(ov), split(tv)
        return merge_lines(bb, oo, tt, k or '(top)') + otail
    os_ = md_sections(o); ok = {k for k, v in os_}
    out = merge_keyed(md_sections(b), os_, md_sections(t), one)
    lines, prev = [], None
    for k, v in out:
        if lines and lines[-1].strip() and (k not in ok or prev not in ok): lines.append('')   # around a section of theirs
        lines += v; prev = k
    return '\n'.join(lines)

# --- forms.yaml: one entry per key ---
def yaml_entries(text):
    out, seen = [], {}
    for l in text.split('\n'):
        m = re.match(r'([^\s#:][^:]*): ', l)
        k = m.group(1) if m else None
        if k is None: out.append((('#', len(out), l), l)); continue
        if k in seen:                                         # duplicate key: YAML takes the last one
            out[seen[k]] = None; print(f'note: duplicate key {k}: the earlier line dropped (YAML reads the last)', file=sys.stderr)
        seen[k] = len(out); out.append((k, l))
    return [x for x in out if x is not None]

def dmerge(b, o, t, where):
    if o == t: return o
    if b == o: return t
    if b == t: return o
    if isinstance(o, dict) and isinstance(t, dict):
        b = b if isinstance(b, dict) else {}
        r = {}
        for k in list(o) + [k for k in t if k not in o]:
            if k not in t:
                if k in b and b[k] == o[k]: continue
                r[k] = o[k]
            elif k not in o:
                if k in b and b[k] == t[k]: continue
                r[k] = t[k]
            else: r[k] = dmerge(b.get(k), o[k], t[k], f'{where}.{k}')
        return r
    conflicts.append(f'{where}: ours {o!r}, theirs {t!r}: kept ours')
    return o

def merge_yaml(b, o, t):
    def one(k, bv, ov, tv):
        if isinstance(k, tuple): return ov                    # comments and blank lines: ours
        if ov == tv: return ov
        if bv == ov: return tv
        if bv == tv: return ov
        val = lambda l: (yaml.safe_load(l) or {}).get(k) if l else None
        m = dmerge(val(bv), val(ov), val(tv), k)
        return f'{k}: ' + yaml.safe_dump(m, default_flow_style=True, allow_unicode=True, sort_keys=False, width=10 ** 6).strip()
    # comment lines are keyed by position: keep ours', add none of theirs
    ts = [(k, v) for k, v in yaml_entries(t) if not isinstance(k, tuple)]
    out = merge_keyed(yaml_entries(b), yaml_entries(o), ts, one)
    lines = [v for k, v in out]
    # entries added at the end go before the trailing blank line
    while len(lines) > 1 and not lines[-2].strip() and lines[-1].strip(): lines[-2], lines[-1] = lines[-1], lines[-2]
    return '\n'.join(lines)

# --- titles.tsv: one line per first column ---
def tsv_entries(text):
    out = {}
    for n, l in enumerate(text.split('\n')):
        k = l.split('\t')[0] if l.strip() else ('', n)
        if k in out: print(f'note: duplicate line for {k}: the earlier one dropped', file=sys.stderr)
        out[k] = l
    return list(out.items())

def merge_tsv(b, o, t):
    def one(k, bv, ov, tv):
        if ov != tv and bv not in (ov, tv): conflicts.append(f'{k}: ours {ov!r}, theirs {tv!r}: kept ours')
        return tv if bv == ov else ov
    out = merge_keyed(tsv_entries(b), tsv_entries(o), [(k, v) for k, v in tsv_entries(t) if v.strip()], one)
    lines = [v for k, v in out]
    while len(lines) > 1 and not lines[-2].strip() and lines[-1].strip(): lines[-2], lines[-1] = lines[-1], lines[-2]
    return '\n'.join(lines)

def merge(path, b, o, t):
    name = os.path.basename(path)
    if name.endswith('.yaml'): return merge_yaml(b, o, t)
    if name.endswith('.tsv'): return merge_tsv(b, o, t)
    return merge_md(b, o, t)

def git_stage(n, path):
    r = subprocess.run(['git', 'show', f':{n}:{path}'], capture_output=True)
    return r.stdout.decode() if r.returncode == 0 else ''

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--file':
        for p in a[1:]:
            o, t = git_stage(2, p), git_stage(3, p)
            if not o and not t: print(p, ': not in conflict (no index stages 2 and 3)'); continue
            res = merge(p, git_stage(1, p), o, t)
            open(p, 'w').write(res); print(p, 'merged')
    elif len(a) >= 3:
        base, ours, theirs = a[:3]; path = a[3] if len(a) > 3 else ours
        rd = lambda f: open(f, encoding='utf-8').read() if os.path.exists(f) else ''
        res = merge(path, rd(base), rd(ours), rd(theirs))
        open(ours, 'w', encoding='utf-8').write(res)
    else: print(__doc__); sys.exit(2)
    for c in conflicts: print('CONFLICT', c, file=sys.stderr)
    sys.exit(1 if conflicts else 0)

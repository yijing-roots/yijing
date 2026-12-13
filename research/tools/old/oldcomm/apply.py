#!/usr/bin/env python3
"""Write the "## Comentários antigos" sections of the context pages from our drafts.
usage: apply.py research/oldcomm/HexNN.md [research/oldcomm/HexNN.en.md] ...
A draft has blocks headed "@HexNN", "@HexNNLk" or "@HexNN_ALL", each followed by the bullets
of the section. The section goes after "Nos comentários de Mawangdui" and before "Leituras"
(or "História e costumes"); an existing section is replaced. A missing page is created
(the .md stub with the titles and the .pt-br.md with only the link and this section).
An English draft, HexNN.en.md (same blocks, English summaries, the Chinese passages identical), writes
"## Old commentaries" in the X+.en.md pages, before "Readings" (or "History and customs"); a missing
English page is created with only its title and this section."""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import srcnames  # a source named only in Chinese (說文, 爾雅…) becomes its [[Latin-name]] link
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content', 'yijing', 'context')
LANG = {'pt-br': ('## Comentários antigos', 'contexto', 'Leituras|História e costumes'),
        'en': ('## Old commentaries', 'context', 'Readings|History and customs')}
def put(page, body, lang='pt-br'):
    H, word, nxt = LANG[lang]
    stub = os.path.join(C, page + '+.md')
    pt = os.path.join(C, page + '+.%s.md' % lang)
    sec = H + '\n' + srcnames.convert(body.strip()) + '\n'
    if lang == 'en' and not os.path.exists(pt):
        open(pt, 'w').write('---\ntitle: %s - %s\n---\n%s' % (page, word, sec))
        return 'new'
    if not os.path.exists(pt):
        if not os.path.exists(stub):
            open(stub, 'w').write('---\ntitle:\n  en: %s - context\n  pt-br: %s - contexto\n---\n' % (page, page))
        open(pt, 'w').write('---\ntitle: %s - contexto\n---\n%s' % (page, sec))  # the generator links back to the line
        return 'new'
    t = open(pt).read()
    if H in t:
        t = re.sub(re.escape(H) + r'\n.*?(?=\n## |\Z)', sec.rstrip('\n') + '\n', t, flags=re.S)
    else:
        m = re.search(r'^## (%s)' % nxt, t, re.M)
        if m: t = t[:m.start()] + sec + '\n' + t[m.start():]
        else: t = t.rstrip('\n') + '\n\n' + sec
    open(pt, 'w').write(t)
    return 'ok'
for f in sys.argv[1:]:
    lang = 'en' if f.endswith('.en.md') else 'pt-br'
    for blk in re.split(r'^@', open(f).read(), flags=re.M)[1:]:
        head, _, body = blk.partition('\n')
        if body.strip(): print(head.strip(), put(head.strip(), body, lang))

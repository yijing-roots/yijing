#!/usr/bin/env python3
"""Write the "## Comentários antigos" sections of the context pages from our drafts.
usage: apply.py research/oldcomm/HexNN.md ...
A draft has blocks headed "@HexNN", "@HexNNLk" or "@HexNN_ALL", each followed by the bullets
of the section. The section goes after "Nos comentários de Mawangdui" and before "Leituras"
(or "História e costumes"); an existing section is replaced. A missing page is created
(the .md stub with the titles and the .pt-br.md with only the link and this section)."""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import srcnames  # a source named only in Chinese (說文, 爾雅…) becomes its [[Latin-name]] link
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content', 'yijing', 'context')
H = '## Comentários antigos'
def put(page, body):
    stub = os.path.join(C, page + '+.md')
    pt = os.path.join(C, page + '+.pt-br.md')
    sec = H + '\n' + srcnames.convert(body.strip()) + '\n'
    if not os.path.exists(pt):
        if not os.path.exists(stub):
            open(stub, 'w').write('---\ntitle:\n  en: %s - context\n  pt-br: %s - contexto\n---\n' % (page, page))
        open(pt, 'w').write('---\ntitle: %s - contexto\n---\n%s' % (page, sec))  # the generator links back to the line
        return 'new'
    t = open(pt).read()
    if H in t:
        t = re.sub(re.escape(H) + r'\n.*?(?=\n## |\Z)', sec.rstrip('\n') + '\n', t, flags=re.S)
    else:
        m = re.search(r'^## (Leituras|História e costumes)', t, re.M)
        if m: t = t[:m.start()] + sec + '\n' + t[m.start():]
        else: t = t.rstrip('\n') + '\n\n' + sec
    open(pt, 'w').write(t)
    return 'ok'
for f in sys.argv[1:]:
    for blk in re.split(r'^@', open(f).read(), flags=re.M)[1:]:
        head, _, body = blk.partition('\n')
        if body.strip(): print(head.strip(), put(head.strip(), body))

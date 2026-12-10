import yaml,sys,glob,os
for h in sys.argv[1:]:
    for p in sorted(glob.glob('content/yijing/hex/%s*.md'%h)):
        d=yaml.safe_load(open(p).read().split('---')[1])
        s=(d.get('zhouyi') or {}).get('sources') or {}
        n=((d.get('name') or {}).get('sources') or {})
        f=lambda v: ''.join(c if not 0xE000<=ord(c)<=0xF8FF else '<%04X>'%ord(c) for c in str(v or '').strip())
        print(os.path.basename(p)[:-3], '| sh:', f(s.get('sh')), '| sh2:', f(s.get('sh2')), ('| name sh/sh2: %s / %s'%(f(n.get('sh')),f(n.get('sh2'))) if 'L' not in os.path.basename(p) else ''))

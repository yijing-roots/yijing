import sys, os, json
sys.path.insert(0,'/src/compartilhado/iching/research/tools')
import xxt
from PIL import Image
OUT='/src/compartilhado/iching/content/chinese/pict/hist'
res=json.load(open('/home/machina/.claude/jobs/093c431c/tmp/hist.json')) if os.path.exists('/home/machina/.claude/jobs/093c431c/tmp/hist.json') else {}
for c in sys.argv[1:]:
    if c in res: continue
    r={}
    try:
        for db,tag in (('jiaguwen','jg'),('jinwen','jw'),('chuwenzi','ch')):
            fs=xxt.forms(c,db)
            if not fs: continue
            if db=='jinwen' and 'jg' in r: continue
            f=fs[0]
            rub=xxt.rubbing(f[0],f[1])
            name=f'{c}-xxt-{tag}0' + ('' if rub else '-wbg') + '.png'
            p=os.path.join(OUT,name)
            if not os.path.exists(p):
                a=xxt.img(f[0],f[1],128); h=64
                a=a.resize((max(1,int(a.width*h/a.height)),h),Image.LANCZOS)
                pad=Image.new('L',(a.width+8,h+8),255); pad.paste(a,(4,4)); pad.save(p)
            r[tag]=[name,f[2],len(fs)]
        r['sw']=xxt.info(c)[0]
    except Exception as e:
        r['err']=str(e)
    res[c]=r
    json.dump(res,open('/home/machina/.claude/jobs/093c431c/tmp/hist.json','w'),ensure_ascii=False,indent=1)
    print(c,r,flush=True)

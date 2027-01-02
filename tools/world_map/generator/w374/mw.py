import json,glob,os,subprocess,sys
S='/mnt/project-files/story/窗户重做/'
import re
os.makedirs('/tmp/nw',exist_ok=True);subprocess.run(['cp','-r',S+'新窗',S+'程序',S+'图',S+'说明.md','/tmp/nw/'])
for f in sorted(glob.glob('/tmp/nw/新窗/*.json')):
    p=os.path.basename(f)[:-5]
    if p=='南角':a=['城外/房子/南角/房子']
    elif os.path.isdir(p+'/房子设计/房子'):a=[p+'/房子设计/房子']
    else:a=[p+'/房子',p+'/里面']
    form={g:', ' in open(g).read(3000) and json.dumps(json.load(open(g)),ensure_ascii=False)==open(g).read() for x in a for g in glob.glob(x+'/*.json')}
    r=subprocess.run(['python3','/tmp/nw/程序/合并.py',f]+a,capture_output=True,text=True)
    print((r.stdout+r.stderr[-400:]).strip().replace('/tmp/nw/新窗/',''))
    for g,pl in form.items():
        if not pl:
            d=json.load(open(g));open(g,'w').write(json.dumps(d,ensure_ascii=False,separators=(',',':')))

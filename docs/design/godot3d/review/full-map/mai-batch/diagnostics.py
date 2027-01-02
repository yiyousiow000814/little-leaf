"""Archive diagnostic runs separately from clean report.py checks, including all errors."""
from pathlib import Path
import argparse
import gzip
import json
import report
from PIL import Image, ImageDraw, ImageFont

def read(run):
    return (run/'trace.log').read_text(encoding='utf8').splitlines()

def save(path, text):
    path.write_bytes((text.rstrip()+'\n').encode())

def frames(folder, dest, cases):
    log=read(folder)
    results={}
    for key in cases:
        raw=(folder/(key+'.us')).read_bytes()
        result=report.metrics(raw)
        row,=[s.split() for s in log if s.startswith('PERF '+key+' ')]
        assert int(row[2])==result['frames'] and int(row[3])==round(result['seconds']*1e6)
        if folder.name=='all-open':
            assert sum(l.startswith('OPEN '+key+' 18/18 checks ') for l in log)==2
        results[key]=result
        (dest/(folder.name+'-'+key+'.us.gz')).write_bytes(gzip.compress(raw,mtime=0))
    save(dest/(folder.name+'-frames.json'),json.dumps(results,indent=2))

def events(folder,dest):
    lines=read(folder)
    errors=[s for s in lines if 'ERROR:' in s]
    save(dest/(folder.name+'.txt'),'\n'.join(s.rstrip() for s in lines if s and not s[0].isspace()))
    print(folder.name,len(errors),'errors',len(set(errors)),'unique')
    if any('SCRIPT ERROR:' in s for s in errors): print('INCOMPLETE, review script errors')

def grid(left,right,keys,target,labels=("765 / before", "aafa6898 / review only")):
    from PIL import Image,ImageDraw,ImageFont
    w,h=688,387
    f=ImageFont.truetype('arial.ttf',20)
    canvas=Image.new('RGB',(2*w,(h+35)*len(keys)),'#f8f6ef')
    draw=ImageDraw.Draw(canvas)
    for row,key in enumerate(keys):
        for i,folder in enumerate((left,right)):
            x,y=i*w,row*(h+35)
            im=Image.open(folder/(key+'.jpg'))
            assert im.size==(1920,1080)
            canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y+35))
            draw.text((x+8,y+7),labels[i]+'     '+key,font=f,fill='#294743')
    canvas.save(target,quality=93,subsampling=0)

def gates(folder,dest):
    lines=read(folder)
    assert any(l.startswith("FINAL ") for l in lines)
    rows=[l.split() for l in lines if l.startswith('ROUTE ')]
    results={}
    for row in rows:
        _,gate,side,opened,steps,high,*why=row
        n,m=map(int,steps.split('/'))
        mode='approach' if m!=34 else ('open' if opened=='true' else 'shut')
        ok=n==m if opened=='true' else why==['body']
        results.setdefault(gate,{}).setdefault(mode,[]).append([int(side),n,m,float(high),why,ok])
    save(dest/'gate-results.json',json.dumps(results,indent=1))
    for key in ['59','63']:
        raw=(folder/(key+'.jsonl')).read_bytes()
        assert len(raw.splitlines())==264
        (dest/(key+'.jsonl.gz')).write_bytes(gzip.compress(raw,mtime=0))

def marks(src,dest):
    # Separate review overlay. The raw same-camera evidence remains unmarked.
    issues=[('11060',.282,.556,.098),('11062',.613,.707,.09),('11065',.465,.766,.15),('13607',.55,.66,.195)]
    sheet=Image.new("RGB",(1600,988),"#f6f4eb")
    draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('arial.ttf',24)
    for n,(id,x,y,r) in enumerate(issues):
        ox=n%2*800
        oy=n//2*494
        im=Image.open(src/(id+"day.jpg"))
        sheet.paste(im.resize((800,450),Image.Resampling.LANCZOS),(ox,oy+44))
        draw.text((ox+10,oy+8),f'{n+1:02}   /   {id}      aafa6898',font=font,fill='#224843')
        cx,cy=ox+800*x,oy+44+450*y
        box=(cx-800*r,cy-470*r,cx+800*r,cy+470*r)
        draw.ellipse(box,outline='#fff6e4',width=6)
        draw.ellipse(tuple(v+(1 if i<2 else -1) for i,v in enumerate(box)),outline='#b42c15',width=4)
    sheet.save(dest/'findings.jpg',quality=95,subsampling=0)

def door_summary(folder, dest):
    """Read the repeat with the camera at foot height. Never merge earlier spawn trials."""
    lines = read(folder)
    groups = {}
    for line in lines:
        if not line.startswith(('WALK ', 'SEAM ')):
            continue
        state, label, shift, side, stride, *_ = line.split()
        key = float(shift), int(side), float(stride)
        runs = groups.setdefault(label, {})
        assert key not in runs
        runs[key] = state == 'WALK'
    assert len(groups) == 17
    results = {}
    for label, runs in groups.items():
        shifts = [0] if len(runs) == 2 else [-.15, 0, .15]
        steps = [.035] if len(runs) == 2 else [.02, .035, .06]
        assert set(runs) == {(x, d, s) for x in shifts for d in (-1, 1) for s in steps}
        results[label] = dict(passed=sum(runs.values()), attempts=len(runs),
                              center=sum(ok for (x, _, _), ok in runs.items() if not x))
    assert sum(r['attempts'] for r in results.values()) == 146
    save(dest/'doors.json',json.dumps(results,ensure_ascii=False,indent=2))

def main(root,dest,ref):
    dest.mkdir(exist_ok=True,parents=True)
    for key in ['joint','approach-new','gates','detail','all-open','seams','neighbor','nborig']:
        if (root/key/'trace.log').exists():events(root/key,dest)
    src=root/'joint'
    if (src/'13607night.jpg').exists():
        frames(src,dest,report.CASES)
        report.all_views(src,dest,None)
        marks(src,dest)
        report.boards(root/'base',src,dest,ref)
        for t in ['day','night']:
            grid(root/'base',src,[i+t for i in report.ROOMS],dest/('rooms-'+t+'.jpg'))
    if (root/'all-open/11084day.us').exists():
        frames(root/'all-open',dest,report.CASES[:3])
        report.contact(root/'all-open', report.CASES[:3], dest/'open.jpg')
    keys=list(json.loads((report.HERE/'approaches.json').read_text()))
    approach=root/'approach-new'
    if (approach/(keys[-1]+'night.jpg')).exists():
        for t in ['day','night']:
            for i in range(0,len(keys),5):
                grid(root/'approach-old',approach,[k+t for k in keys[i:i+5]],dest/('gates-'+t+str(i//5)+'.jpg'))
    if (root/'gates/trace.log').exists() and any(l.startswith("FINAL ") for l in read(root/'gates')):
        gates(root/'gates',dest)
    detail=root/'detail'
    if (detail/'59-over.jpg').exists():
        report.contact(detail,['11065-front','11065-top','59-stair','59-wall','59-over','gate59'],dest/'paths.jpg',2)
    if (detail/'lighting20.jpg').exists():
        report.contact(detail,['gate1','gate43','gate56','gate63','11059-cross','11059-street'],dest/'walk.jpg',2)
        report.contact(detail,['lighting14','lighting20'],dest/'lawn.jpg',2)
    if (detail/'outer6.jpg').exists():
        report.contact(detail,['outer'+str(i) for i in range(7)]+['11051-stairs'],dest/'outer.jpg',2)
    if (detail/'lod-30.jpg').exists():
        report.contact(detail,['wet-'+k for k in report.STREETS],dest/'wet.jpg')
        report.contact(detail,['lod-25','lod-365','lod-30'],dest/'lod.jpg')
    if (root/'seams/stair2.jpg').exists():
        door_summary(root/'seams', dest)
        tiles=Image.new('RGB',(960,3*540))
        for i in range(3):
            im=Image.open(root/'seams'/('stair'+str(i)+'.jpg'))
            assert im.size==(960,540)
            tiles.paste(im,(0,540*i))
        tiles.save(dest/'basement.jpg',quality=94)
    if (root/'neighbor/11096widenight.jpg').exists():
        grid(root/'nborig',root/'neighbor',['11096frontday','11096wideday','11096frontnight','11096widenight'],dest/'11096.jpg')
    f=root/'start-new/first'
    save(dest/'boot.txt','\n'.join(l for l in (f/'run.log').read_text().splitlines() if l.startswith(('BOOT ','DEVICE ','WARNING:', 'ERROR:', 'SCRIPT ERROR:'))))
    (dest/'rss.json.gz').write_bytes(gzip.compress((f/'rss.json').read_bytes(),mtime=0))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('--ref',default='56e7b1f555e4')
    args=p.parse_args()
    main(args.root,args.dest,args.ref)

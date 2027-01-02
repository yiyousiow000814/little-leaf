"""Summarize complete, unfiltered frame intervals and generate 3-way boards.
Run from repository root with Python 3 + Pillow. Reference is Git author art.
"""
from pathlib import Path
from math import ceil
import argparse
import gzip
import json
import struct
import subprocess

HERE = Path(__file__).resolve().parent
ROOMS = ['11051','11082','11084']
STREETS = list(json.loads((HERE/'shots.json').read_text(encoding='utf8')))
CASES = [i+'day' for i in ROOMS] + ['11059day','11059night']


def metrics(b):
    times = sorted(us for us, in struct.iter_unpack('<I', b))
    n = len(times)
    duration = sum(times)/1e6
    if not 60 <= duration <= 60 + times[-1]/1e6:
        raise ValueError("incomplete or unexpected window")
    tail = ceil(n*.001)
    slow = sum(us>16670 for us in times)
    return dict(frames=n,seconds=duration,fps=round(n/duration,2),
                mean_ms=round(sum(times)/n/1000,3),
                p999_ms=times[ceil(n*.999)-1]/1000,
                tail_mean_ms=round(sum(times[-tail:])/tail/1000,3),
                max_ms=times[-1]/1000,over=slow,
                over_pct=round(100*slow/n,4),hold=slow*100>n)


def summarize(source, dest):
    log=(source/'trace.log').read_text(encoding='utf8').splitlines()
    if any('ERROR' in line for line in log):
        raise RuntimeError("review engine errors first")
    shots=[line.split()[1] for line in log if line.startswith('SHOT ')]
    assert sorted(shots)==sorted(id+t for id in ROOMS+STREETS for t in ['day','night'])
    assert all((source/(k+'.jpg')).is_file() for k in shots)
    dest.mkdir(parents=True,exist_ok=True)
    report={}
    for case in CASES:
        raw=(source/(case+'.us')).read_bytes()
        result=metrics(raw)
        entry,=[s.split() for s in log if s.startswith('PERF '+case+' ')]
        assert int(entry[2])==result['frames'] and int(entry[3])==round(result['seconds']*1e6)
        report[case]=result
        (dest/(case+'.us.gz')).write_bytes(gzip.compress(raw,mtime=0))
    keep=('DEVICE ','SHOT ','PERF ','WARNING:', 'Godot Engine ', 'OpenGL ')
    (dest/'measure.txt').write_bytes(('\n'.join(l.rstrip() for l in log if l.startswith(keep))+'\n').encode())
    (dest/'frames.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
    return report


def boards(before, after, out, design, label_after="765 / after"):
    from PIL import Image,ImageDraw,ImageFont,ImageOps
    from io import BytesIO
    out.mkdir(parents=True,exist_ok=True)
    w,h=640,400
    font=ImageFont.truetype('arial.ttf',21)
    for scene in STREETS:
        raw=subprocess.check_output(['git','show',design+':docs/design/world/codex/麦丘村/十一家/图/'+scene+'_正面_游戏画面.jpg'])
        views=[('740 / design',BytesIO(raw)),('765 / before',before/(scene+'day.jpg'))]
        if after:views.append((label_after,after/(scene+'day.jpg')))
        canvas=Image.new('RGB',(w*len(views),h+42),'#f5f3ed')
        draw=ImageDraw.Draw(canvas)
        for col,(label,path) in enumerate(views):
            with Image.open(path) as image:
                im=ImageOps.contain(image,(w,h),Image.Resampling.LANCZOS)
                canvas.paste(im,(col*w+(w-im.width)//2,42+(h-im.height)//2))
            draw.text((col*w+12,8),scene+'    '+label,font=font,fill='#224843')
        canvas.save(out/(scene+'.jpg'),quality=94,subsampling=0)


def contact(source, keys, target, columns=3):
    from PIL import Image,ImageDraw,ImageFont
    w,h=576,324
    canvas=Image.new('RGB',(w*columns,(h+35)*ceil(len(keys)/columns)),'#f8f6ef')
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('arial.ttf',19)
    for idx,key in enumerate(keys):
        x,y=idx%columns*w,idx//columns*(h+35)
        with Image.open(source/(key+'.jpg')) as im:
            assert im.size==(1920,1080)
            canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y+35))
        draw.text((x+8,y+7),key,font=font,fill='#294743')
    canvas.save(target,quality=91,subsampling=0)


def all_views(source, dest, extra):
    contact(source,[k+t for t in ('day','night') for k in ROOMS],dest/'interiors.jpg')
    for t in ('day','night'):
        contact(source,[k+t for k in STREETS],dest/(t+'.jpg'))
    if extra:
        keys=list(json.loads((HERE/'approaches.json').read_text(encoding='utf8')))
        log=(extra/'trace.log').read_text(encoding='utf8').splitlines()
        assert not any('ERROR' in line for line in log)
        assert sorted(line.split()[1] for line in log if line.startswith('SHOT '))==sorted(k+t for t in ['day','night'] for k in keys)
        for t in ('day','night'):
            contact(extra,[k+t for k in keys],dest/('approaches-'+t+'.jpg'))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('--boards',action='store_true')
    p.add_argument('--before',type=Path)
    p.add_argument('--design',default='7ad1951360d3')
    p.add_argument('--extra',type=Path)
    args=p.parse_args()
    print(json.dumps(summarize(args.source,args.dest),indent=1))
    all_views(args.source,args.dest,args.extra)
    if args.boards:
        boards(args.before or args.source,args.source if args.before else None,args.dest,args.design)

"""Summarise rail36_clip CPU intersections without dropping support or end contacts."""
from collections import Counter, defaultdict
import csv
import json
import re
import struct
import sys
from pathlib import Path
import numpy as np
from rail36_envelope import HOME, GAME
from rail36_fittings import fittings

def kind(name, band):
    if name.startswith('places/-'):
        return '远景替身'
    if name.startswith('rails/'):
        return '轨道与附属' if band else '钢轨底缘'
    if name.startswith('crossings/') and '/bufstop' in name:
        return '线路尽头车挡'
    if name.startswith('depots/'):
        return '检修库与停放物'
    if name.startswith(('outland/','outland_ground/')):
        return '城外房屋与基座'
    if not band:
        return '仅底部15厘米'
    return {'trainbridges':'铁桥','roadbridges':'公路桥','tunnels':'隧道','crossings':'道口与沿线设施',
            'places':'近景建筑和市政设施','lamps':'路灯','paving':'城外铺面','utilities':'电力设施',
            'meadows':'田间设施','terraces':'台地','tram':'路面电车','entries':'入口','cover_props':'沿线物件'}.get(name.partition('/')[0],name.partition('/')[0])

def read_meshes(folder):
    groups=Counter()
    rail=set()
    triangles=0
    with (folder/'objects.bin').open('rb') as stream:
        while tag:=stream.read(4):
            name=stream.read(struct.unpack('<I',tag)[0]).decode('utf-8')
            v,i,m=struct.unpack('<III',stream.read(12))
            stream.seek(48+v*12+i*4+m*48,1)
            groups[name.partition('/')[0]]+=1
            if name.startswith('rails/'):
                rail.add(int(name.split('/')[1]))
            triangles+=max(1,m)*((i or v)//3)
    return dict(meshes=groups,triangles=triangles,rail_pages=len(rail))


def summary(folder,dest):
    dest.mkdir(exist_ok=True,parents=True)
    meta=json.loads((folder/'route.json').read_bytes())
    obj=read_meshes(folder)
    fittings(folder,dest)
    obj['unreadable']=json.loads((folder/'unsupported.json').read_bytes())
    obj["depots"]=json.loads((folder/"depots.json").read_bytes())
    obj["width_m"]=3.6
    obj["height_m"]=4.60
    obj["length_m"]=19.6
    obj["map"]="c99e56ce"
    obj["length_scanned_m"]=round(sum(meta["lengths"].values()),3) if meta["area"]=="full" else None
    obj.update({k:meta[k] for k in ['step','area','poses']})
    obj['views']=len(meta['views'])
    q=np.fromfile(folder/'poses.bin','<f8').reshape(-1,15)
    assert len(q)==meta['poses']
    if meta['area']=='full':
        assert sum(row['open'] for row in obj['depots'].values())==7
        assert obj['rail_pages']==len(json.loads((GAME/'rails/lines.json').read_bytes()))

    grouped=defaultdict(list)
    rows=[]
    with (folder/'contacts.tsv').open(encoding='utf8') as stream:
        for item in csv.DictReader(stream,delimiter='\t'):
            route=int(item['route'])
            name=re.sub(r'@([A-Za-z0-9]+)@[0-9]+',r'@\1',item['mesh'])
            row=[route,meta['names'][str(route)],kind(name,int(item['band'])),name]
            row.extend(round(float(item[k]),4) for k in ('start','end','x','z','y','depth','high','s','shift'))
            row.extend([int(item['tri']),int(item['instance']),int(item['band'])])
            rows.append(tuple(row))
    rows=sorted(set(rows))
    for row in rows:
        grouped[(row[:4],row[-1])].append(row)
    spans=[]
    for (key,band),events in grouped.items():
        blocks=[]
        for e in events:
            if not blocks or e[4]>blocks[-1][1]+meta['step']*1.1:
                blocks.append([e[4],e[5],e,e[10]])
            b=blocks[-1]
            b[1]=max(b[1],e[5])
            b[3]=max(b[3],e[10])
            if e[9]>b[2][9]:b[2]=e
        for a,b,e,peak in blocks:
            spans.append(list(key)+[a,b]+list(e[6:])+[peak])
    short=Counter(r[2] for r in spans)
    obj['contact_spans']=short
    obj['spans_above_15cm']=Counter(r[2] for r in spans if r[-2])
    obj['triangle_spans_over_445cm_only']=Counter(r[2] for r in spans if r[-2]==2)
    print(obj['area'],len(q),obj['rail_pages'],obj['triangles'],short)
    print('unsupported',len(obj['unreadable']))
    with (dest/'contacts.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['轨道序号','线','分类','对象与表面','车中起米','车中止米','接触X','接触Z','海拔','见证点内深米','该处最高米','取样里程','内移米带方向','三角序号','实例序号','分带0底1原2新','段内最高米'])
        w.writerows(spans)
    with (dest/'routes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['轨道序号','线','归档长度米','盒子个数','最大内移米','近景与附属接触段','仅底部接触段','远景替身段'])
        for r in np.unique(q[:,0]).astype(int):
            p=q[q[:,0]==r]
            hits=[a for a in spans if a[0]==r]
            other=sum(not a[-2] and a[2]!='远景替身' for a in hits)
            far=sum(a[2]=='远景替身' for a in hits)
            w.writerow([r,meta['names'][str(r)],round(meta['lengths'][str(r)],3),len(p),
                        round(abs(p[:,2]).max(),4),len(hits)-other-far, other,far])
    (dest/'coverage.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

if __name__=='__main__':
    summary(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HOME/'rail36/envelope')

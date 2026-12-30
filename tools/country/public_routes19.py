"""Patch only surveyed nested public plans with an extant matching exterior.

Run from repository root, using a fresh work directory and compiled entry_clip:
python tools/country/public_routes19.py WORK CLIPLIB [--second|--school|--complex|--levels [--quay-trial]] [--apply]
"""
import csv
import ctypes
import json
import struct
import sys
import time
import zlib
from collections import Counter, defaultdict
from io import BytesIO
from math import floor, radians, cos, sin
from pathlib import Path

import numpy as np
import shapely as sh

import entry
import indoor_stairs as steps
import interior_bake as ib
import large_plan as lp
import through_walk as w
from facades5 import WALLS
from through_walk import header, packet

T=Path('game/town')
S=Path('docs/design/godot3d/homes/round18/baseline/unmatched.csv')
rows=[x for x in csv.DictReader(S.open(encoding="utf-8-sig")) if x['原因']=='unmapped' and x['检查']=='有大门']
school_only='--school' in sys.argv
if school_only:rows=[r for r in rows if r['地区']=='coast' and r['编号']=='2232']
complex_only='--complex' in sys.argv
if complex_only:
    assert not school_only and '--second' not in sys.argv
    import public_complex19 as multi
    rows=multi.targets(S.parents[2]/'round19',rows)
levels='--levels' in sys.argv
if levels:
    if school_only or complex_only or '--second' in sys.argv or '--apply' in sys.argv:
        raise ValueError('Use a separate work copy for the level survey')
    import public_level19 as levelwork
    rows=levelwork.targets(S.parents[2]/'round19',rows)
slugs=sorted(set(r['地区'] for r in rows))
w.REV='7b3ac4cc' if levels else '83ed17294ebd083b7db5b931461e1648e207b4a4'
s=w.Source()
data={}
try:
    for slug in slugs:
        fname=next(r['设计档'] for r in rows if r['地区']==slug)
        blob=s.read(fname)
        source=blob.values() if isinstance(blob,dict) else blob
        if school_only:wings=[v for v in source if v['编号']==2232]
        data[slug]={str(k['编号']):k for h in source for k in lp.instances(h,slug)}
finally:
    s.close()


def layers(slug,keys):
    d=T/slug
    info=json.loads((d/'houses.json').read_bytes())
    meshes=defaultdict(lambda:defaultdict(list))
    for idx,batch in enumerate(info['streams']):
        with (d/f'houses{idx:02}.bin').open('rb') as fp:
            for mat,k in batch:
                if str(k) in keys:
                    block=packet(fp)
                    meshes[str(k)][mat].append(np.frombuffer(block,'<f4').reshape(-1,3,3))
                    skip=3
                else:
                    skip=4
                for _ in range(skip):
                    _,n=struct.unpack('<II',fp.read(8))
                    fp.seek(n,1)
    return info['anchors'],{k:{m:np.concatenate(v) for m,v in parts.items()} for k,parts in meshes.items()}


work=Path(sys.argv[1])
lib=ctypes.CDLL(sys.argv[2])
entries=Path('game/terrain/places/entries')
area=Path('game/terrain/rooms/areas.bin')
evidence=S.parents[2]/'round19/public'
second='--second' in sys.argv
if second:
    import public_resume19 as follow
    rows=follow.targets(evidence.parent,rows)
    evidence=evidence.parent/'public2'
if school_only:
    import public_resume19 as follow
    if second:raise ValueError('Run --school after --second, in its own work directory')
    evidence=evidence.parent/'public2/school'
if complex_only:evidence=evidence.parent/'public3'
ledger=entries/'ledger.json'
patches={}
plans={}
outputs=[]
def read(path):
    with path.open('rb') as f:
        return header(f),bytearray(f.read())

def pack(h,b):
    blob=json.dumps(h,separators=(',',':')).encode()
    return struct.pack('<I',len(blob))+blob+b

def frame(rec):
    x,y,z,c,s=rec[1:6]
    return sh.Polygon([(x+c*u+s*v,z+s*u-c*v)
                       for u,v in [(rec[15],rec[16]),(rec[17],rec[16]),(rec[17],rec[18]),(rec[15],rec[18])]])

# A few rural buildings also appear in a local town survey. Keep the
# existing owner and check every district, not just this district's IDs.
cross_records=[(district,rec) for district,rec,_ in steps.houses()]
cross_tree=sh.STRtree([frame(rec) for _,rec in cross_records])


def inspect_site(row,anchors,meshes,existing,gates,nearby):
    slug,k=row['地区'],row['编号']
    d=data[slug][k]
    p=d['位置']
    e=anchors.get(k)
    if row['用途'] in ('农家','小屋','学徒的家','地窖','农具','库房','暖房','育苗'):
        return '非本批公共通行'
    if e is None or k not in meshes:return '没有独立外墙'
    if k in existing or k in gates:return '已有记录'
    if school_only:
        assert len(wings)==3 and all(h['地图编号']==[2232] for h in wings)
        return follow.school(wings)
    if not levels and not second and abs(p['一楼地板海拔']-e[1])>.05:return '首层高程不符'
    if not levels and not second and not complex_only and len(d['地图编号'])!=1:return '多编号组合体'
    floors=d['里面']
    if not floors or abs(floors[0]['地板高'])>.05:return '无地面层'
    if not any(q.get('大门') for q in floors[0]['门']):return '门不在一层'
    x,y=p['门面正中']
    c,s=p['往右']
    def local(v):
        dx=v[:,:,0].astype(float)-x
        dy=v[:,:,2].astype(float)-y
        return np.stack((dx*c+dy*s, dx*s-dy*c,v[:,:,1]-e[1]),axis=-1)
    if levels:
        conflict=levelwork.review(row,d,e,meshes[k],local,'--quay-trial' in sys.argv)
        if conflict:return conflict
    if second:
        conflict=follow.reconcile(row,d,e,meshes[k],local)
        if conflict:return conflict
    if complex_only:
        conflict=multi.review(row,d,anchors,meshes,existing,gates,local)
        if conflict:return conflict
    pieces=[local(m) for mat,m in meshes[k].items() if mat in ('Walls','Stone','Paint','Timber')]
    if not pieces:return '未匹配墙面'
    a=np.concatenate(pieces,axis=0)
    flat=np.ptp(a[:,:,2],axis=1)
    main=a[(flat>1.5)&(a[:,:,2].min(1)<1.7)&(a[:,:,2].max(1)>1.)]
    if not len(main):return '未匹配墙面'
    bounds=np.r_[main[:,:,:2].min((0,1)),main[:,:,:2].max((0,1))]
    base=sh.union_all([lp.footprint(vol) for vol in d['体量']])
    diff=np.max(np.abs(bounds-base.bounds))
    if complex_only:base=multi.bounds(d)
    if not (second or complex_only or levels) and diff>.22:return '外墙范围不符'
    for mat,m in meshes[k].items():
        if not levels and mat in ('Roofs','Roof') and local(m)[:,:,2].min()<floors[-1]['地板高']+2:
            return '屋顶低于顶层净高'
    for i,f in enumerate(floors):
        if any(st['式'] not in (('回转','螺旋') if second else ('回转',)) for st in f.get('楼梯',[])):return '特殊楼梯另核'
        if i+1<len(floors):
            up=[st for st in f.get('楼梯',[]) if st['往上']]
            if not up:return '未给上行楼梯'
            if not all(abs(st['升高']+f['地板高']-floors[i+1]['地板高'])<.05 for st in up):
                return '层高和楼梯不相符'
        if f['地面'] not in lp.PAVING:return '未支持的地面类型'
    h=lp.normalize(d,slug)
    h['里面的东西']=[q for q in h.get('里面的东西',[]) if q['东西']=='栏杆']
    for f in h['里面']:
        f['墙色']=WALLS.get(f['墙色'],f['墙色'])
        f.pop('护墙板',None)
        for room in f['房间']:
            room.pop('地面',None)
            room.pop('吊灯',None)
            room['天花']=None
        for col in f.get('柱',[]):
            col['料']={'wood':'v:#a97c4e','stone':'#'+WALLS['sto'],'iron':'m:#60666a'}[col['料']]
    # Keep the measured interior structure, no dressing pass.
    home=ib.Home(h,slug)
    if second:follow.bridge_spiral(home)
    payload,counts=home.export()
    # The lower stair run can begin inside the cut-out for the previous
    # flight. Bridge its measured gap to the existing landing at floor level.
    flights,n,issues=steps.inspect(payload)
    assert flights>=len(floors)-1
    if issues:
        assert set(issues)=={'foot'}
        payload=steps.extend(payload,slug,k)
        assert steps.inspect(payload)==(flights,n,[])
    level=p['一楼地板海拔']
    rec=[k,x,level,y,c,s,h['深'],h['宽'],0,0,len(payload),*counts,*base.bounds]
    footprint=frame(rec)
    if second or complex_only or levels:
        from shapely.affinity import affine_transform
        footprint=affine_transform(base,[c,s,s,-c,x,y])
    if any(footprint.intersection(q).area>.01 for q in nearby):return '与别的已接入平面相交'
    for i in cross_tree.query(footprint):
        district,other=cross_records[i]
        if district!=slug and footprint.intersection(cross_tree.geometries[i]).area>.01:
            return f'跨区重叠，保留 {district}/{other[0]}'
    gate=[]
    for u,v,a,q,style in entry.doors(h):
        b=radians(a)
        gate.append([k,x+u*c+v*s,level,y+u*s-v*c,c*cos(b)+s*sin(b),s*cos(b)-c*sin(b),
                     float(q['宽']),float(q['高']),style])
    if not gate:return '未匹配门面'
    return rec,gate,zlib.compress(payload,4)

def append_entries(path,slug,doors):
    (catalog,spans),raw=read(path)
    total=len(catalog)
    new=entry.bake_region(slug,multi.lookup(doors) if complex_only else doors,lib,work)
    if complex_only:multi.overlay(work/path.name,slug,data[slug],lib)
    if second:follow.shell_overlay(work/path.name,slug,doors,data[slug])
    (gates,updates),blob=read(work/path.name)
    if complex_only:multi.modes(gates,doors)
    assert {v[0] for v in gates}==set(doors)
    for name,blocks in updates.items():
        target=spans.setdefault(name,[])
        for offset,pos in zip(blocks[::2],blocks[1::2]):
            assert offset not in target[::2]
            target.extend([offset,len(raw)])
            size,n=struct.unpack_from('<II',blob,pos)
            body=bytearray(zlib.decompress(blob[pos+8:pos+8+n]))
            assert len(body)==size
            attrs=np.frombuffer(body,'<i4',struct.unpack_from('<I',body)[0],4)
            ids=attrs[:attrs.tolist().index(-2):2]
            ids[ids>=0]+=total
            packed=zlib.compress(body,4)
            raw.extend(struct.pack('<II',size,len(packed))+packed)
    patches[path]=pack([catalog+gates,spans],raw)
    (work/path.name).write_bytes(patches[path])
    return new[2]

def district(slug):
    path=T/'interior_data'/f'{slug}.bin'
    act=entries/path.name
    old,raw=read(path)
    (gates,_),_=read(act)
    existing={x[0] for x in old}
    occupied={v[0] for v in gates}
    active=[r for r in rows if r['地区']==slug]
    keys={r['编号'] for r in active}
    if complex_only:keys.update(str(n)for r in active for n in data[slug][r['编号']]['地图编号'])
    anchors,meshes=layers(slug,keys)
    nearby=[frame(row) for row in old]
    doors={}
    start=len(old)
    for r in active:
        k=r['编号']
        result=inspect_site(r,anchors,meshes,existing,occupied,nearby)
        if isinstance(result,str):
            outputs.append((r,result))
            continue
        rec,gate,payload=result
        rec[8:10]=len(raw),len(payload)
        raw.extend(payload)
        old.append(rec)
        if second or levels:
            from shapely.affinity import affine_transform
            x,_,z,c,s=rec[1:6]
            site=sh.union_all([lp.footprint(v) for v in data[slug][k]['体量']])
            nearby.append(affine_transform(site,[c,s,s,-c,x,z]))
        else:
            nearby.append(frame(rec))
        doors[k]=gate
        outputs.append((r,'已接入'))
    plans[slug]=start,old
    print(slug,Counter(b for r,b in outputs if r['地区']==slug),flush=True)
    if levels and not doors:
        plans.pop(slug)
        return None
    patches[path]=pack(old,raw)
    if not doors:
        raise SystemExit(f'{slug}: no new addresses. Use the pre-round19 baseline to rebuild.')
    return append_entries(act,slug,doors)

def stream():
    (step,zones),src=read(area)
    body=bytearray()
    for slug,index in zones.items():
        off,n=index[6:8]
        data=src[off:off+n]
        index[6]=len(body)
        if slug in plans:
            start,layouts=plans[slug]
            assert start==index[9]
            cells={(r[0],r[1]):r for r in json.loads(zlib.decompress(data))}
            for i in range(start,len(layouts)):
                rec=layouts[i]
                x0,z0,x1,z1=frame(rec).bounds
                lo,hi=rec[2]-3,rec[2]+5+4*rec[11]
                for u in range(floor((x0-10)/step),floor((x1+10)/step)+1):
                    for v in range(floor((z0-10)/step),floor((z1+10)/step)+1):
                        r=cells.setdefault((u,v),[u,v,lo,hi,[]])
                        r[2]=min(r[2],lo)
                        r[3]=max(r[3],hi)
                        r[4].append(i)
            ordered=sorted(cells.values())
            blob=json.dumps(ordered,separators=(',',':')).encode()
            data=zlib.compress(blob,6)
            index[:6]=[min(r[j] for r in ordered) for j in (0,2,1)]+[max(r[j] for r in ordered) for j in (0,3,1)]
            index[7:10]=len(data),len(blob),len(layouts)
        body.extend(data)
    patches[area]=pack([step,zones],body)

work.mkdir(exist_ok=True,parents=True)
deltas={slug:n for slug in slugs if (n:=district(slug)) is not None}
stream()
counts=json.loads(ledger.read_bytes())
for item in counts:
    slug=item[0]
    if slug not in deltas:continue
    path=entries/f'{slug}.bin'
    item[1:]=len(header(BytesIO(patches[path]))[0]),item[2]+deltas[slug],len(patches[path])
(work/'ledger.json').write_text(json.dumps([x for x in counts if x[0] in deltas]),encoding='utf8')
print(entry.verify(work))
patches[ledger]=(json.dumps(counts,indent=1)+'\n').encode()
if '--apply' in sys.argv:
    for path,body in patches.items():
        if body==path.read_bytes():continue
        tmp=path.with_suffix('.p19tmp')
        tmp.write_bytes(body)
        for attempt in range(120):
            try:
                tmp.replace(path)
                break
            except PermissionError:
                if attempt==119:raise
                time.sleep(.5)
    evidence.mkdir(parents=True,exist_ok=True)
else:
    evidence=work
    for path,body in patches.items():
        dest=work/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(body)
with (evidence/'sites.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f)
    cols=['地区','编号','名称','用途','门面东','门面南','设计楼层数']
    if second:cols+=['初判','图纸首层','实装首层','高差','图纸范围','结构材质','游戏范围']
    if complex_only:cols+=['建筑段','分段实装标高','设计标高']
    if levels:cols+=levelwork.HEADERS
    writer.writerow(cols+['通行层'])
    for r,state in outputs:
        writer.writerow([r.get(k,'') for k in cols]+[state])

with (evidence/'floors.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['地区','编号','设计层数','楼梯段','台阶数','实体数','阶梯问题'])
    for slug,(initial,layouts) in plans.items():
        region=BytesIO(patches[T/'interior_data'/f'{slug}.bin'])
        assert header(region)==layouts
        tail=region.read()
        for rec in layouts[initial:]:
            payload=zlib.decompress(tail[rec[8]:rec[8]+rec[9]])
            assert len(payload)==rec[10]
            solids,_,mesh,_=steps.decode(payload)
            assert np.isfinite(mesh).all()
            n,treads,issues=steps.inspect(payload)
            assert n>=rec[11]-1 and not issues
            writer.writerow([slug,rec[0],rec[11],n,treads,len(solids),','.join(issues)])

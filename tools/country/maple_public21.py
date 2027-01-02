"""Append only surveyed Maple plans excluded by earlier occupancy categories.

Run from the project root against the pre-Maple21 files. The compact door
and room catalogs are append-only. Other regions' packed cells are reused
byte for byte. Dry run unless --apply is specified.
"""
import argparse
import ctypes
import json
import math
import struct
import time
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.affinity import affine_transform

import entry
import indoor_stairs
import interior_bake
import large_plan
import through_walk as walk
from facades5 import WALLS
from flight_clearance import meshes
from public_resume19 import shell_overlay

REV = '29ae677d'
IDS = ('153','16553','16555','16556','13694','13696','13697','13700','13706','13702')
GAME = walk.GAME
ROOMS = GAME/'town/interior_data/maple.bin'
AREA = GAME/'terrain/rooms/areas.bin'
GATES = GAME/'terrain/places/entries/maple.bin'
LEDGER = GATES.with_name('ledger.json')


def read(blob):
    stop=4+struct.unpack_from('<I',blob)[0]
    return json.loads(blob[4:stop]),blob[stop:]


def pack(index,body):
    meta=json.dumps(index,separators=(',',':')).encode()
    return struct.pack('<I',len(meta))+meta+body


def frame(row):
    _,x,_,z,c,s=row[:6]
    return affine_transform(sh.box(*row[15:19]),[c,s,s,-c,x,z])


def inspect(h,facade):
    p=h['位置']
    k=str(h['编号'])
    x,z=p['门面正中']
    c,s=p['往右']
    assert np.allclose([s,-c],p['往屋里'])
    level=p['一楼地板海拔']
    floors=h['里面']
    assert len(h['地图编号'])==1 and floors[0]['地板高']==0
    assert all(f['地面'] in large_plan.PAVING for f in floors)
    base=sh.union_all([large_plan.footprint(r) for r in h['体量']])
    # Greenhouse 13696 uses glazing in place of masonry.
    wall=facade['Glass' if k=='13696' else 'Walls']
    y=wall[:,:,1]-level
    outside=wall[(y.min(1)<1.7)&(y.max(1)>1.95)&(np.ptp(y,axis=1)>1.5)]
    uv=(outside[:,:,[0,2]]-[x,z])@np.array([[c,s],[s,-c]])
    limits=np.r_[uv.min((0,1)),uv.max((0,1))]
    assert np.max(abs(limits-base.bounds))<.10,(k,limits,base.bounds)
    if 'Roofs' in facade:
        assert facade['Roofs'][:,:,1].min()-level>floors[-1]['地板高']+2.
    for floor,above in zip(floors,floors[1:]):
        up=[f for f in floor['楼梯'] if f['往上']]
        assert up and all(f['式']=='回转' and abs(floor['地板高']+f['升高']-above['地板高'])<.05 for f in up)
    h=large_plan.normalize(h,'maple')
    # This is a walking surface and doorway pass only.
    h['里面的东西']=[q for q in h.get('里面的东西',[]) if q['东西']=='栏杆']
    for floor in h['里面']:
        floor['墙色']=WALLS.get(floor['墙色'],floor['墙色'])
        floor.pop('护墙板',None)
        for room in floor['房间']:
            for field in ['地面','吊灯']:
                room.pop(field,None)
            room['天花']=None
            room['家具']=[]
        for col in floor.get('柱',[]):
            col['料']={'wood':'v:#a97c4e','stone':'#'+WALLS['sto'],'iron':'m:#60666a'}[col['料']]
    payload,counts=interior_bake.Home(h,'maple').export()
    flights,treads,issues=indoor_stairs.inspect(payload)
    assert flights>=len(floors)-1
    if issues:
        assert set(issues)=={'foot'}
        payload=indoor_stairs.extend(payload,'maple',k)
        assert indoor_stairs.inspect(payload)==(flights,treads,[])
    assert np.isfinite(indoor_stairs.decode(payload)[2]).all()
    rec=[k,x,level,z,c,s,h['深'],h['宽'],0,0,len(payload),*counts,*base.bounds]
    assert rec[11]==len(floors)
    [(u,v,angle,door,style)]=entry.doors(h)
    assert angle==0 and door.get('大门')
    gate=[k,x+u*c+v*s,level,z+u*s-v*c,c,s,door['宽'],door['高'],style]
    print(k,'outline',limits.round(2),'floors',len(floors),'treads',treads,'door',gate)
    return rec,gate,zlib.compress(payload,4)


def stream(blob,records,first,region='maple'):
    (step,zones),data=read(blob)
    index=zones[region]
    off,n=index[6:8]
    assert index[9]==first
    cells={(r[0],r[1]):r for r in json.loads(zlib.decompress(data[off:off+n]))}
    for i,rec in enumerate(records[first:],first):
        a,b,c,d=frame(rec).bounds
        low,high=rec[2]-3,rec[2]+5+4*rec[11]
        for u in range(math.floor((a-10)/step),math.floor((c+10)/step)+1):
            for v in range(math.floor((b-10)/step),math.floor((d+10)/step)+1):
                r=cells.setdefault((u,v),[u,v,low,high,[]])
                r[2]=min(r[2],low)
                r[3]=max(r[3],high)
                r[4].append(i)
    ordered=sorted(cells.values())
    raw=json.dumps(ordered,separators=(',',':')).encode()
    out=zlib.compress(raw,6)
    index[:6]=[min(r[j] for r in ordered) for j in (0,2,1)]+[max(r[j] for r in ordered) for j in (0,3,1)]
    index[7:10]=len(out),len(raw),len(records)
    updated=data[:off]+out+data[off+n:]
    for key,row in zones.items():
        if key==region:continue
        start,size=row[6:8]
        assert start+size<=off or start>=off+n
        if start>=off+n:row[6]+=len(out)-n
        assert data[start:start+size]==updated[row[6]:row[6]+size]
    return pack([step,zones],updated)


def append_doors(old,work,lib,doors,sites):
    (catalog,addresses),previous=read(old[GATES])
    base=len(catalog)
    assert set(doors).isdisjoint(r[0] for r in catalog)
    _,count,leaves,_=entry.bake_region('maple',doors,lib,work)
    path=work/GATES.name
    shell_overlay(path,'maple',doors,sites)
    (new,updates),data=read(path.read_bytes())
    assert {q[0] for q in new}==set(doors)
    extra=bytearray()
    for name,blocks in updates.items():
        target=addresses.setdefault(name,[])
        for addr,pos in zip(blocks[::2],blocks[1::2]):
            assert addr not in target[::2]
            target.extend([addr,len(previous)+len(extra)])
            size,n=struct.unpack_from('<II',data,pos)
            body=bytearray(zlib.decompress(data[pos+8:pos+8+n]))
            assert len(body)==size
            attrs=np.frombuffer(body,'<i4',struct.unpack_from('<I',body)[0],4)
            ids=attrs[:attrs.tolist().index(-2):2]
            ids[ids>=0]+=base
            compressed=zlib.compress(body,4)
            extra.extend(struct.pack('<II',size,len(compressed))+compressed)
    body=pack([catalog+new,addresses],previous+extra)
    path.write_bytes(body)
    ledger=json.loads(old[LEDGER])
    [row]=[r for r in ledger if r[0]=='maple']
    assert row[1]==base and row[3]==len(old[GATES])
    row[1:]=base+count,row[2]+leaves,len(body)
    (work/'ledger.json').write_text(json.dumps([row]),encoding='utf8')
    print(entry.verify(work))
    assert [r for r in json.loads(old[LEDGER]) if r[0]!='maple']==[r for r in ledger if r[0]!='maple']
    return body,(json.dumps(ledger,indent=1)+'\n').encode()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('work',type=Path)
    parser.add_argument('clip',type=Path)
    parser.add_argument('--apply',action='store_true')
    args=parser.parse_args()
    work=args.work.resolve()
    work.mkdir(parents=True,exist_ok=True)
    # #740 Maple FL.earth uses this color on its plain plaster base.
    large_plan.PAVING.setdefault('earth', ('a98f68',5))
    walk.REV=REV
    db=walk.Source()
    try:
        sites={str(h['编号']):h for h in db.read('枫林城/房子设计/大房子/大房子.json')}
    finally:
        db.close()
    old={f:f.read_bytes() for f in (GATES,ROOMS,LEDGER,AREA)}
    anchors=json.loads((GAME/'town/maple/houses.json').read_bytes())['anchors']
    facades=defaultdict(lambda:defaultdict(list))
    for k,m,a,t in meshes('maple',set(map(int,IDS)),{'Glass','Walls','Roofs'}):
        facades[str(k)][m].append(t)
    records,raw=read(old[ROOMS])
    assert set(IDS).isdisjoint(r[0] for r in records)
    nearby=[frame(r) for r in records]
    other=[frame(r) for slug,r,_ in indoor_stairs.houses() if slug!='maple']
    tree=sh.STRtree(other)
    first=len(records)
    doors={}
    append=bytearray()
    for k in IDS:
        assert abs(anchors[k][1]-sites[k]['位置']['一楼地板海拔'])<=.05,k
        rec,gate,blob=inspect(sites[k],{key:np.concatenate(v) for key,v in facades[k].items()})
        shape=frame(rec)
        assert all(shape.intersection(g).area<=.01 for g in nearby),k
        assert all(shape.intersection(other[j]).area<=.01 for j in tree.query(shape)),k
        nearby.append(shape)
        rec[8:10]=len(raw)+len(append),len(blob)
        records.append(rec)
        append.extend(blob)
        doors[k]=[gate]
    patches={ROOMS:pack(records,raw+append),AREA:stream(old[AREA],records,first)}
    patches[GATES],patches[LEDGER]=append_doors(old,work,ctypes.CDLL(str(args.clip.resolve())),doors,sites)
    for path,data in patches.items():
        to=work/path.relative_to(GAME)
        to.parent.mkdir(exist_ok=True,parents=True)
        to.write_bytes(data)
    if args.apply:
        assert all(p.read_bytes()==b for p,b in old.items()),'Catalog changed during build'
        for path,data in patches.items():
            tmp=path.with_suffix('.maple21tmp')
            tmp.write_bytes(data)
            for attempt in range(120):
                try:
                    tmp.replace(path)
                    break
                except PermissionError:
                    if attempt==119:raise
                    time.sleep(.5)


if __name__=='__main__':
    main()

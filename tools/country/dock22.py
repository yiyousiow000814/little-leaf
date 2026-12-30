"""Shipyard Road. Bake from #740 plans, not the obsolete warehouse threshold scan."""
import argparse
import csv
import ctypes
import json
import math
from pathlib import Path
import struct
import zlib

import numpy as np
import shapely as sh
from shapely.affinity import affine_transform

import entry
import entry_audit
import entry_finish
import indoor_stairs
import interior_bake
import large_plan as lp
import through_walk as walk
from facades5 import WALLS
from maple_public21 import read,pack,frame

REV='4e1b9fef'
GAME=walk.GAME
ROOM=Path('town/interior_data/oldcity.bin')
GATE=Path('terrain/places/entries/oldcity.bin')
SPATIAL=Path('terrain/rooms/areas.bin')
LEDGER=GATE.with_name('ledger.json')
DOC=walk.DOC/'round19/public4/sites.csv'
IDS=[r['编号'] for r in csv.DictReader(DOC.open(encoding='utf-8-sig')) if r['用途']=='仓库']
assert len(IDS)==32


def sources():
    walk.REV=REV
    db=walk.Source()
    try:
        plans={str(h['编号']):h for d in db.read('旧城区/房子设计/大房子/大房子.json')
               for h in lp.instances(d,'oldcity') if str(h['编号']) in IDS}
        neighbor=next(h for h in db.read('旧城区/房子设计/房子/铁锚巷.json') if h['编号']==9292)
    finally:
        db.close()
    assert set(plans)==set(IDS)
    return plans,neighbor


def footprint(h):
    x,z=h['位置']['门面正中']
    c,s=h['位置']['往右']
    if h['编号']==9292:
        box=sh.box(-h['宽']/2,0,h['宽']/2,h['深'])
    else:
        box=lp.footprint(h['体量'][0])
    return affine_transform(box,[c,s,s,-c,x,z])


def notch(h,neighbor):
    x,z=h['位置']['门面正中']
    c,s=h['位置']['往右']
    b=footprint(neighbor)
    a=footprint(h)
    assert abs((a&b).area-.34219)<.0001
    # Transform to local metres using the inverse of the surveyed (rounded)
    # basis. Bounding boxes would cut the stairs as well as the back wall.
    transform=np.linalg.inv([[c,s],[s,-c]])
    return affine_transform(b,[*transform.ravel(),*(-transform@[x,z])])


class Warehouse(interior_bake.Home):
    recess=None
    def slab(self,polygon,z,thick,*args,**kwargs):
        if self.recess is not None:
            polygon=polygon-self.recess
        return super().slab(polygon,z,thick,*args,**kwargs)


def interior(h,neighbor):
    k=str(h['编号'])
    p=h['位置']
    x,z=p['门面正中']
    c,s=p['往右']
    y=p['一楼地板海拔']
    assert np.allclose([s,-c],p['往屋里'])
    layout=lp.normalize(h,'oldcity')
    layout['里面的东西']=[]
    item=Warehouse(layout,'oldcity')
    block=lp.footprint(h['体量'][0])
    if k=='3487':
        item.recess=notch(h,neighbor)
        # Back the new party wall with the same thickness as the old rear.
        infill=(item.recess.buffer(.45,join_style='mitre') & block.buffer(-.016))
    for floor in layout['里面']:
        floor['墙色']=WALLS.get(floor['墙色'],floor['墙色'])
        floor.pop('护墙板',None)
        for room in floor['房间']:
            room.pop('地面',None)
            room.pop('吊灯',None)
            room['天花']=None
            room['家具']=[]
        if item.recess is not None:
            for band in floor['墙']:
                [part]=band['块']
                wall=lp.polygon(part['形'])|infill
                part['形']=[[list(p.exterior.coords),*[list(r.coords) for r in p.interiors]]
                           for p in sh.get_parts(wall) if p.area>0]
    payload,counts=item.export()
    flights,treads,issues=indoor_stairs.inspect(payload)
    if issues:
        assert set(issues)=={'foot'}
        payload=indoor_stairs.extend(payload,'oldcity',k)
    assert indoor_stairs.inspect(payload)==(1,h['里面'][0]['楼梯'][0]['级数'],[])
    rec=[k,x,y,z,c,s,layout['深'],layout['宽'],0,0,len(payload),*counts,*block.bounds]
    [(u,v,angle,door,style)]=entry.doors(layout)
    assert u==v==angle==0 and style in ('往上拉的大门','石拱门') and rec[11]==2
    return rec,[k,x,y,z,c,s,door['宽'],door['高'],style],zlib.compress(payload,4)


def cut_back(rows,neighbor,margin=0.):
    # The intersecting wedge is bounded by 9292's rear and right wall.
    # Partition the triangles against both half-spaces. Keep interpolated
    # tints and normals and do not leave coplanar faces against 9292.
    p=neighbor['位置']
    origin=np.array(p['门面正中'])
    c,s=p['往右']
    basis=np.linalg.inv([[c,s],[s,-c]])
    limit=np.array([neighbor['宽']/2,neighbor['深']])+margin
    d=(rows[:,:,[0,2]]-origin)@basis-limit
    hit=(d.min(1)<0).all(1)
    out=[]
    for tri,dist in zip(rows[hit],d[hit]):
        remain=np.hstack([tri,dist])
        for axis in (10,11):
            if not len(remain):break
            front=[]
            back=[]
            for a,b in zip(remain,np.roll(remain,-1,0)):
                sa=a[axis]
                sb=b[axis]
                if sa>=0:front.append(a)
                if sa<=0:back.append(a)
                if sa*sb<0:
                    mid=a+(b-a)*(sa/(sa-sb))
                    front.append(mid)
                    back.append(mid)
            for i in range(1,len(front)-1):
                out.append([front[j][:10] for j in (0,i,i+1)])
            remain=np.asarray(back)
    if not out:return rows[~hit]
    append=np.asarray(out,dtype='<f4')
    a=append[:,:,:3]
    good=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)>1.e-8
    return np.concatenate([rows[~hit],append[good]])


def approach(gate,n,datum):
    _,x,y,z,c,s,w=gate[:7]
    right=np.array([c,0.,s])
    out=np.array([-s,0.,c])
    origin=np.array([x,y,z])
    rows=[]
    half=w/2+.4
    def pt(u,v,h):
        return origin+u*right+v*out+[0.,h,0.]
    def quad(a,b,c,d,tint,away):
        normal=np.cross(c-a,b-a)
        if np.linalg.norm(normal)<1.e-8:return
        normal/=np.linalg.norm(normal)
        if np.dot(normal,away)<0:
            normal*=-1
            b,d=d,b
        points=[np.r_[v,normal,tint,1.] for v in [a,b,c,d]]
        rows.extend([[points[i] for i in tri] for tri in [(0,1,2),(0,2,3)]])
    top=np.array([.765,.678,.565])
    side=top*.81
    # Keep the first 58 cm clear for the sliding door. There is no extra
    # step under the leaf. The outer edge lands on measured paving.
    foot=.58+.30*max(0,n-1) if n else 1.42
    dx=datum-y
    bottom=min(0.,dx)-.38
    rise=max(.02,-dx)/max(n,1)
    for i in range(max(1,n)):
        lo=0. if i==0 else .58+.30*(i-1)
        hi=foot if i==max(1,n)-1 else .58+.30*i
        h=-i*rise-.002
        end=h if n else dx+.008
        lip=0. if n==0 else min(.016,(hi-lo)/3)
        end1=end-lip
        a=pt(-half,lo,h);b=pt(half,lo,h)
        d=pt(-half,hi-lip,end);c1=pt(half,hi-lip,end)
        l=pt(-half,hi,end1);r=pt(half,hi,end1)
        quad(a,b,c1,d,top,[0,1.,0])
        if lip:quad(d,c1,r,l,top*.94,out)
        next_h=bottom if i==n-1 or not n else -(i+1)*rise-.002
        quad(l,r,pt(half,hi,next_h),pt(-half,hi,next_h),side,out)
        for sign,u,v,edge in ((-1,a,d,l),(1,b,c1,r)):
            quad(u,v,pt(sign*half,hi-lip,bottom),pt(sign*half,lo,bottom),side,right*sign)
            if lip:quad(v,edge,pt(sign*half,hi,bottom),pt(sign*half,hi-lip,bottom),side,right*sign)
    return np.asarray(rows,dtype='<f4')

def shell(work,lib,plans,neighbor,doors,anchors,levels):
    original={k:[g.copy()] for k,g in doors.items()}
    for k,(g,) in original.items():
        g[2]=anchors[k][1]
    _,count,leaves,_=entry.bake_region('oldcity',original,lib,work)
    catalog,patches=entry_audit.decode(work/GATE.name,True)
    assert count==leaves==len(IDS)
    for g in catalog:
        g[2]=doors[g[0]][2]
        if '往上拉' in doors[g[0]][8]:g[8]=2  # upward roll-up door, no sideways travel through masonry
    layout=json.loads((GAME/'town/oldcity/houses.json').read_bytes())
    seen=set()
    audit=[]
    for i,stream in enumerate(layout['streams']):
        path=Path(f'town/oldcity/houses{i:02}.bin')
        with (GAME/path).open('rb') as fp:
            for mat,owner in stream:
                k=str(owner)
                off=fp.tell()
                addr=(path.as_posix(),off)
                if k not in doors:
                    for _ in range(4):entry.places.read(fp,False)
                    continue
                tri=np.column_stack([entry.places.read(fp).reshape(-1,d) for d in (3,3,4)]).reshape(-1,3,10)
                assert not entry.places.read(fp,False)
                previous,parts=patches.get(addr,([],[]))
                keep=np.ones(len(tri),bool)
                for a,b in zip(previous[::2],previous[1::2]):keep[a:b]=False
                g=doors[k]
                _,x,y,z,c,s=g[:6]
                old=anchors[k][1]
                if mat=='Stone':
                    assert k not in seen
                    seen.add(k)
                    uv=(tri[:,:,[0,2]]-[x,z])@np.array([[c,s],[s,-c]])
                    heights=tri[:,:,1]-old
                    porch=(heights.max(1)<.1)&(np.abs(uv[:,:,0]).max(1)<1.86)&(uv[:,:,1].max(1)<.16)
                    assert porch.sum() in (22,30,38) and keep[porch].all(),k
                    keep[porch]=False
                faces=[(-1,tri[keep])]+parts
                for j,(part,t) in enumerate(faces):
                    H=t[:,:,1]
                    # Keep the bottom of the foundation embedded, even when
                    # the raised freight floor is a metre above the forecourt.
                    buried=(H<old-.22)
                    H+=y-old
                    if mat=='Stone' and y>old:
                        H[buried]-=(y-old)
                    if k=='3487':
                        faces[j]=(part,cut_back(t,neighbor,.335 if mat=='Roofs' else .002))
                if mat=='Stone':
                    n=plans[k]['位置']['门前台阶']
                    datum=levels[k]
                    faces.append((-1,approach(g,n,datum)))
                    audit.append([k,x,z,old,y,round(y-old,3),n,datum])
                patches[addr]=([0,len(tri)],[(j,t) for j,t in faces if len(t)])
    assert seen==set(doors)
    return catalog,patches,audit


def extend(old,catalog,patches):
    (entries,offsets),prior=read(old)
    assert set(IDS).isdisjoint(r[0] for r in entries)
    appended={}
    for addr,(spans,parts) in patches.items():
        appended[addr]=(spans,[(k+len(entries) if k>=0 else k,t) for k,t in parts])
    (_,addresses),raw=read(entry_finish.encode([],appended))
    for source,blocks in addresses.items():
        existing=offsets.setdefault(source,[])
        assert set(blocks[::2]).isdisjoint(existing[::2])
        blocks[1::2]=[v+len(prior) for v in blocks[1::2]]
        existing.extend(blocks)
    return pack([entries+catalog,offsets],prior+raw)


def spatial(data,rows,first):
    (step,index),raw=read(data)
    shard=index['oldcity']
    off,n=shard[6:8]
    assert shard[9]==first
    cells={(r[0],r[1]):r for r in json.loads(zlib.decompress(raw[off:off+n]))}
    for i,r in enumerate(rows[first:],first):
        a,b,c,d=frame(r).bounds
        low,high=r[2]-3,r[2]+5+4*r[11]
        for u in range(math.floor((a-10)/step),math.floor((c+10)/step)+1):
            for v in range(math.floor((b-10)/step),math.floor((d+10)/step)+1):
                row=cells.setdefault((u,v),[u,v,low,high,[]])
                row[2]=min(low,row[2]);row[3]=max(high,row[3]);row[4].append(i)
    values=sorted(cells.values())
    src=json.dumps(values,separators=(',',':')).encode()
    blob=zlib.compress(src,6)
    shard[:6]=[min(r[i] for r in values) for i in (0,2,1)]+[max(r[i] for r in values) for i in (0,3,1)]
    shard[7:10]=len(blob),len(src),len(rows)
    updated=raw[:off]+blob+raw[off+n:]
    for k,r in index.items():
        if k=='oldcity':continue
        start,size=r[6:8]
        if start>=off+n:r[6]+=len(blob)-n
        assert raw[start:start+size]==updated[r[6]:r[6]+size]
    return pack([step,index],updated)


def merge(game,shard):
    """Append this shard after any other non-overlapping room shard."""
    keys=(ROOM,GATE,SPATIAL,LEDGER)
    previous={k:(game/k).read_bytes() for k in keys}
    rows,body=read(previous[ROOM])
    first=len(rows)
    assert set(IDS).isdisjoint(r[0] for r in rows)
    add,raw=read((shard/'rooms.bin').read_bytes())
    assert [q[0] for q in add]==IDS
    for r in add:r[8]+=len(body)
    rows.extend(add)
    gates,patches=entry_audit.decode(shard/'gates.bin',True)
    entry_data=extend(previous[GATE],gates,patches)
    ledger=json.loads(previous[LEDGER])
    [record]=[r for r in ledger if r[0]=='oldcity']
    assert record[3]==len(previous[GATE])
    record[1]+=len(gates)
    record[2]+=len(gates)
    record[3]=len(entry_data)
    check=shard/'verify'
    check.mkdir(exist_ok=True)
    (check/'ledger.json').write_text(json.dumps([record]),encoding='utf8')
    (check/GATE.name).write_bytes(entry_data)
    print(entry.verify(check))
    outputs={ROOM:pack(rows,body+raw),GATE:entry_data,
             SPATIAL:spatial(previous[SPATIAL],rows,first),
             LEDGER:(json.dumps(ledger,indent=1)+'\n').encode()}
    assert all((game/k).read_bytes()==previous[k] for k in keys)
    for path,data in outputs.items():
        tmp=(game/path).with_suffix('.docktmp')
        tmp.write_bytes(data)
        tmp.replace(game/path)


def bake(work,clip,levels):
    plans,neighbor=sources()
    old=read((GAME/ROOM).read_bytes())[0]
    anchors=json.loads((GAME/'town/oldcity/houses.json').read_bytes())['anchors']
    rows=[]
    body=bytearray()
    doors={}
    occupied=sh.STRtree([frame(r) for r in old if r[0] not in IDS])
    for k in IDS:
        row,gate,blob=interior(plans[k],neighbor)
        zone=footprint(plans[k])
        for j in occupied.query(zone):
            overlap=(zone&occupied.geometries[j]).area
            if k=='3487' and abs(overlap-.34219)<.0001:continue
            assert overlap<.01,(k,overlap)
        row[8:10]=len(body),len(blob)
        rows.append(row)
        body.extend(blob)
        doors[k]=gate
    work.mkdir(exist_ok=True,parents=True)
    catalog,patches,audit=shell(work,ctypes.CDLL(str(clip.resolve())),plans,neighbor,doors,anchors,levels)
    (work/'rooms.bin').write_bytes(pack(rows,body))
    (work/'gates.bin').write_bytes(entry_finish.encode(catalog,patches))
    with (work/'levels.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(['编号','东','南','原外壳','设计首层','外壳升降','门前级数','街面接点'])
        writer.writerows(audit)


def check_corner(shard):
    """Measure the final shell and real interior triangles, not the culling box."""
    plans,neighbor=sources()
    h=plans['3487']
    limit=footprint(neighbor)
    _,overlay=entry_audit.decode(shard/'gates.bin',True)
    rows,raw=read((shard/'rooms.bin').read_bytes())
    r=next(row for row in rows if row[0]=='3487')
    payload=zlib.decompress(raw[r[8]:r[8]+r[9]])
    _,_,tiles,counts=indoor_stairs.decode(payload)
    slab=tiles[sum(counts[:2]):sum(counts[:3])]
    local=notch(h,neighbor)
    root=GAME/'town/oldcity'
    exterior=0.
    for i,stream in enumerate(json.loads((root/'houses.json').read_bytes())['streams']):
        path=root/f'houses{i:02}.bin'
        with path.open('rb') as f:
            for _,key in stream:
                address=path.relative_to(GAME).as_posix(),f.tell()
                for _ in range(4):entry.places.read(f,False)
                if key!=3487:continue
                for _,part in overlay[address][1]:
                    for p in part[:,:,[0,2]]:
                        triangle=sh.Polygon(p)
                        if triangle.area:
                            exterior+=triangle.intersection(limit).area
    # Actual triangle-prism primitive, columns X and minus Z based at
    # its translation. Stair boxes lie on the opposite side of the building.
    inside=0.
    for t in slab:
        a=t[[3,11]]*[1.,-1.]
        b=a+t[[0,8]]*[1.,-1.]
        c=a-t[[2,10]]*[1.,-1.]
        inside+=sh.Polygon([a,b,c]).intersection(local).area
    print('3487/9292', (footprint(h)&limit).area,'shell',exterior,'interior',inside)
    assert exterior<.00001 and inside<.00001


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('work',type=Path)
    ap.add_argument('clip',type=Path)
    ap.add_argument('--apply',type=Path,help='game directory with pre-dock data')
    args=ap.parse_args()
    with (walk.DOC/'round22/dock/levels.csv').open(encoding='utf-8-sig') as f:
        levels={r['编号']:float(r['街面接点']) for r in csv.DictReader(f)}
    bake(args.work,args.clip,levels)
    check_corner(args.work)
    if args.apply:
        merge(args.apply,args.work)


if __name__=='__main__':
    main()

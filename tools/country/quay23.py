"""Seaside open market and port watch. See round23/rooms."""
import ctypes, json, math, struct, sys, zlib
import numpy as np
import shapely as sh
from pathlib import Path
from math import sin,cos,pi,floor
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'town'))
import entry, entry_finish
import indoor_stairs as steps
import interior_bake as ib
import large_plan as lp
from public_resume19 import bridge_spiral
from facades5 import WALLS
import through_walk as w

REV='37e10e89'
KEYS=('59','2421')
LOC=Path('town/interior_data/coast.bin')
ENTRY=Path('terrain/places/entries/coast.bin')
AREAS=Path('terrain/rooms/areas.bin')
LEDGER=ENTRY.with_name('ledger.json')
def write(path,raw):
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp=path.with_suffix(path.suffix+'.part')
    tmp.write_bytes(raw)
    tmp.replace(path)

def read(path):
    with path.open('rb') as f:
        return w.header(f),bytearray(f.read())

def pack(h,b):
    blob=json.dumps(h,separators=(',',':')).encode()
    return struct.pack('<I',len(blob))+blob+b

def region(game,shard,district='coast',keys=None):
    keys=KEYS if keys is None else keys
    rooms=LOC.with_name(district+'.bin')
    doors=ENTRY.with_name(district+'.bin')
    old,raw=read(game/rooms)
    new,body=read(shard/rooms)
    assert not ({r[0]for r in old}&set(keys))
    offset=len(old)
    for rec in new:
        rec[8]+=len(raw)
        old.append(rec)
    patch={rooms:pack(old,raw+body)}
    (catalog,spans),data=read(game/doors)
    (gates,updates),blob=read(shard/doors)
    assert not ({r[0]for r in catalog}&set(keys))
    for name,blocks in updates.items():
        target=spans.setdefault(name,[])
        for key,pos in zip(blocks[::2],blocks[1::2]):
            assert key not in target[::2]
            target.extend([key,len(data)])
            size,n=struct.unpack_from('<II',blob,pos)
            payload=bytearray(zlib.decompress(blob[pos+8:pos+8+n]))
            assert len(payload)==size
            attrs=np.frombuffer(payload,'<i4',struct.unpack_from('<I',payload)[0],4)
            ids=attrs[:attrs.tolist().index(-2):2]
            ids[ids>=0]+=len(catalog)
            body=zlib.compress(payload,4)
            data.extend(struct.pack('<II',size,len(body))+body)
    patch[doors]=pack([catalog+gates,spans],data)
    ledger=json.loads((game/LEDGER).read_bytes())
    item,=[r for r in ledger if r[0]==district]
    item[1:]=[len(catalog)+len(gates),item[2]+(1 if district=='coast' else len(gates)),len(patch[doors])]
    patch[LEDGER]=(json.dumps(ledger,indent=1)+'\n').encode()
    (step,zones),src=read(game/AREAS)
    body=bytearray()
    for slug,index in zones.items():
        off,n=index[6:8]
        data=src[off:off+n]
        index[6]=len(body)
        if slug==district:
            assert index[9]==offset,(index[9],offset)
            cells={(r[0],r[1]):r for r in json.loads(zlib.decompress(data))}
            for i,rec in enumerate(new,offset):
                x,y,z,c,s=rec[1:6]
                coords=np.array([(x+c*u+s*v,z+s*u-c*v) for u in rec[15:19:2] for v in rec[16:19:2]])
                x0,z0=coords.min(0)
                x1,z1=coords.max(0)
                lo,hi=y-3,y+5+4*rec[11]
                for u in range(floor((x0-10)/step),floor((x1+10)/step)+1):
                    for v in range(floor((z0-10)/step),floor((z1+10)/step)+1):
                        r=cells.setdefault((u,v),[u,v,lo,hi,[]])
                        r[2],r[3]=min(r[2],lo),max(r[3],hi)
                        r[4].append(i)
            ordered=sorted(cells.values())
            blob=json.dumps(ordered,separators=(',',':')).encode()
            data=zlib.compress(blob,6)
            index[:6]=[min(r[j]for r in ordered) for j in (0,2,1)]+[max(r[j]for r in ordered) for j in (0,3,1)]
            index[7:10]=len(data),len(blob),len(old)
        body.extend(data)
    patch[AREAS]=pack([step,zones],body)
    return patch

def layout(h):
    lp.PAVING.setdefault('#cdb98f',('cdb98f',lp.STONE))
    h=lp.normalize(h,'coast')
    key=str(h['编号'])
    p=h['位置']
    x,z=p['门面正中'];c,s=p['往右'];level=p['一楼地板海拔']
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
    class Shore(ib.Home):
        def slab(self,polygon,z,thick,*a,**kw):
            # Existing market stone paving is authoritative and collidable.
            if key=='59' and abs(z)<.001:
                z-=.055
            return super().slab(polygon,z,thick,*a,**kw)
    home=Shore(h,'coast')
    bridge_spiral(home)
    payload,counts=home.export()
    flights,n,issues=steps.inspect(payload)
    print(key,counts,flights,n,issues)
    if issues:
        assert set(issues)=={'foot'}
        payload=steps.extend(payload,'coast',key)
        assert steps.inspect(payload)==(flights,n,[])
    base=sh.union_all([lp.footprint(vol)for vol in h['体量']])
    rec=[key,x,level,z,c,s,h['深'],h['宽'],0,0,len(payload),*counts,*base.bounds]
    gates=[]
    for u,v,a,q,style in entry.doors(h):
        b=math.radians(a)
        gates.append([key,x+u*c+v*s,level,z+u*s-v*c,c*cos(b)+s*sin(b),s*cos(b)-c*sin(b),
                     float(q['宽']),float(q['高']),style])
    return rec,gates,zlib.compress(payload,4)


def merge(game,shard):
    for rel,data in region(game,shard).items():
        write(game/rel,data)

def build(shard,lib):
    import doorway_walk as dw
    from shapely.affinity import rotate
    w.REV=REV
    db=w.Source()
    designs={str(q['编号']):q for q in db.read('海边小镇/房子设计/大房子/大房子.json') if str(q['编号'])in KEYS}
    db.close()
    body=bytearray();layouts=[];catalog=[]
    original=lp.footprint
    try:
        # The octagon has a flat front, matching its room contours.
        lp.footprint=lambda q: rotate(original(q),22.5) if q.get('圆，几条边')==8 else original(q)
        for k in KEYS:
            rec,gates,chunk=layout(designs[k])
            rec[8:10]=len(body),len(chunk)
            layouts.append(rec)
            body.extend(chunk)
            catalog.extend([[*g[:8],0] for g in gates])
    finally:
        lp.footprint=original
    write(shard/LOC,pack(layouts,body))
    streams=[]
    town=entry.base/'coast'
    for index,entries in enumerate(json.loads((town/'houses.json').read_bytes())['streams']):
        file=f'houses{index:02d}.bin'
        with (town/file).open('rb') as f:
            for material,owner in entries:
                addr='town/coast/'+file,f.tell()
                if owner!=2421:
                    for _ in range(4):
                        f.seek(int.from_bytes(f.read(8)[4:],'little'),1)
                    continue
                data=np.concatenate([np.frombuffer(dw.packet(f),'<f4').reshape(-1,3,m)
                                     for m in (3,3,4)],axis=2)
                assert not dw.packet(f)
                streams.append((owner,material,addr,data))
    assert len(streams)==6
    walls=next(t for k,m,b,t in streams if m=='Walls')
    r=walls[0,2,[0,2]]-walls[0,0,[0,2]]
    r/=np.linalg.norm(r)
    src=np.array([[r[0],r[1]],[r[1],-r[0]]])
    p=designs['2421']['位置']
    x,z=p['门面正中'];c,s=p['往右']
    dst=np.array([[c,s],[s,-c]])
    anchor=json.loads((entry.base/'coast/houses.json').read_bytes())['anchors']['2421']
    assert len(catalog)==19 and catalog[-1][0]=='2421'
    assert all(row[0]=='59' for row in catalog[:-1])
    g=catalog[-1]
    lib=ctypes.CDLL(str(lib))
    patches={}
    for k,m,addr,t in streams:
        t=t.astype('<f4',copy=True)
        t[:,:,[0,2]]=(t[:,:,[0,2]]-[anchor[0],anchor[2]])@src.T@dst*(3.79/4.5)+[x+3.5*s,z-3.5*c]
        t[:,:,[3,5]]=t[:,:,[3,5]]@src.T@dst
        if m=='Roofs':
            assert abs(t[:,:,1].max()-22.6)<.01
            t[:,:,1]=16.3+(t[:,:,1]-16.3)*(3.2/6.3)
        pos,norm,col=[np.ascontiguousarray(t[:,:,i:j],'<f4')for i,j in ((0,3),(3,6),(6,10))]
        frames=np.array([[*g[1:8],-.51,.82]],'<f8')
        cut=np.zeros(len(t),'<i4');cuts=np.empty((64000,3,10),'<f4');tags=np.empty(len(cuts),'<i4')
        ptr=lambda v:ctypes.c_void_p(v.ctypes.data)
        n=lib.clip(len(cut),ptr(pos),ptr(norm),ptr(col),1,ptr(frames),ptr(cut),len(cuts),ptr(cuts),ptr(tags))
        assert n>=0
        still=np.concatenate([t[cut==0],cuts[:n][tags[:n]==0]])
        parts=[(-1,still)] if len(still) else []
        if (tags[:n]==1).any():
            parts.append((len(catalog)-1,cuts[:n][tags[:n]==1].copy()))
        patches[addr]=([0,len(t)],parts)
    assert {i for _,parts in patches.values() for i,_ in parts if i>=0}=={18}
    write(shard/ENTRY,entry_finish.encode(catalog,patches))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Bake a seaside fragment from #740. Merge only on a pre-23 checkout.')
    parser.add_argument('shard',type=Path)
    parser.add_argument('clip',type=Path)
    parser.add_argument('--merge',type=Path)
    args=parser.parse_args()
    build(args.shard,args.clip)
    if args.merge:
        merge(args.merge,args.shard)

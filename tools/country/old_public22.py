"""Old-city 2257, 2315, 2400. Bake shards, then combine with current regional files."""
import ctypes, json, math, struct, sys, zlib
import numpy as np
import shapely as sh
from pathlib import Path
from math import sin,cos,pi,floor
import entry, entry_audit, entry_finish
import indoor_stairs as steps
import interior_bake as ib
import large_plan as lp
from public_resume19 import bridge_spiral
from facades5 import WALLS
import through_walk as w

REV='4e1b9fef'
KEYS=('2257','2315','2400')
LOC=Path('town/interior_data/oldcity.bin')
ENTRY=Path('terrain/places/entries/oldcity.bin')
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

def region(game,shard):
    old,raw=read(game/LOC)
    new,body=read(shard/LOC)
    assert not ({r[0]for r in old}&set(KEYS))
    offset=len(old)
    for rec in new:
        rec[8]+=len(raw)
        old.append(rec)
    patch={LOC:pack(old,raw+body)}
    (catalog,spans),data=read(game/ENTRY)
    (gates,updates),blob=read(shard/ENTRY)
    assert not ({r[0]for r in catalog}&set(KEYS))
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
    patch[ENTRY]=pack([catalog+gates,spans],data)
    ledger=json.loads((game/LEDGER).read_bytes())
    item,=[r for r in ledger if r[0]=='oldcity']
    item[1:]=[len(catalog)+len(gates),item[2]+len(gates),len(patch[ENTRY])]
    patch[LEDGER]=(json.dumps(ledger,indent=1)+'\n').encode()
    (step,zones),src=read(game/AREAS)
    body=bytearray()
    for slug,index in zones.items():
        off,n=index[6:8]
        data=src[off:off+n]
        index[6]=len(body)
        if slug=='oldcity':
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
    h=lp.normalize(h,'oldcity')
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
    home=ib.Home(h,'oldcity')
    if key=='2257':
        # Fill the 7 cm between the first tread and the landing edge.
        for h0 in [3.2,6.2]:
            home.z=h0
            home.box(5.165,2.25,-.072,.072,1.18,.14,'b08355',solid=True)
    bridge_spiral(home)
    payload,counts=home.export()
    flights,n,issues=steps.inspect(payload)
    print(key,counts,flights,n,issues)
    if issues:
        assert set(issues)=={'foot'}
        payload=steps.extend(payload,'oldcity',key)
        assert steps.inspect(payload)==(flights,n,[])
    base=sh.union_all([lp.footprint(vol)for vol in h['体量']])
    rec=[key,x,level,z,c,s,h['深'],h['宽'],0,0,len(payload),*counts,*base.bounds]
    gates=[]
    for u,v,a,q,style in entry.doors(h):
        b=math.radians(a)
        gates.append([key,x+u*c+v*s,level,z+u*s-v*c,c*cos(b)+s*sin(b),s*cos(b)-c*sin(b),
                     float(q['宽']),float(q['高']),style])
    return rec,gates,zlib.compress(payload,4)

def build(shard,lib):
    w.REV=REV
    db=w.Source()
    designs={str(q['编号']):q for q in db.read('旧城区/房子设计/大房子/大房子.json') if str(q['编号'])in KEYS}
    db.close()
    body=bytearray();layouts=[];gates={}
    for k in KEYS:
        rec,gates[k],chunk=layout(designs[k])
        rec[8:10]=len(body),len(chunk)
        layouts.append(rec)
        body.extend(chunk)
    write(shard/LOC,pack(layouts,body))
    gates['2257'][0][2]+=0.307
    (shard/ENTRY).parent.mkdir(exist_ok=True,parents=True)
    print(entry.bake_region('oldcity',gates,lib,(shard/ENTRY).parent))
    shell(shard/ENTRY,designs,lib)

def sight(key,m,g,anchor,site,lib):
    y=site['一楼地板海拔']
    x,z=site['门面正中'];c,s=site['往右']
    basis=np.array([[c,0,s],[s,0,-c],[0,1,0]])
    orig=np.array([x,y,z])
    g=g.copy()
    g[:,:,1]+=y-anchor[1]
    a=(g[:,:,:3]-orig)@basis.T
    if key==2257:
        if m=='Iron':
            # The former roof court was a single plate across the stairwell.
            # The new fourth floor includes the same court with its opening.
            cap=(np.ptp(a[:,:,0],axis=1)>16)&(np.ptp(a[:,:,1],axis=1)>25)
            assert cap.sum()==8
            return g[~cap]
        return g
    if key==2258:
        # School uses the actual upper stair room in the design, not the
        # exterior of a 12 m house repeated through every classroom.
        return g[a[:,:,2].min(1)>11.99]
    def band(radius,centre,edges,lo,hi,paint):
        rgb=[int(paint[j:j+2],16)/255 for j in (0,2,4)]+[1]
        top=[]
        for i in range(edges):
            angle=2*pi*i/edges
            row=np.array([centre[0]+radius*cos(angle),centre[1]+radius*sin(angle),lo])
            top.append(row@basis+orig)
        faces=[]
        for p,q in zip(top,top[1:]+top[:1]):
            d=np.array([0,hi-lo,0])
            normal=np.cross(q-p,d);normal/=np.linalg.norm(normal)
            u,v,r,t=[np.r_[point,normal,rgb]for point in (p,p+d,q+d,q)]
            faces.extend([[u,v,r],[u,r,t]])
        return np.array(faces,'<f4')
    if key==2315:
        if m=='Stone':
            # Old projecting string courses used a fan cap across the whole
            # tower. None of the fans is a real floor.
            fan=(np.ptp(a[:,:,2],axis=1)<.001)&(np.hypot(a[:,:,0],a[:,:,1]-4.5).min(1)<.03)
            assert fan.sum()==128
            return np.concatenate([g[~fan],steps2315(orig,basis),band(4.5,(.004,4.5),32,9.2,10.5,'a89d8a'),
                                    band(4.5,(.004,4.5),32,10.5,12.4,'bbaf9e')])
        if m=='Roofs':
            g[:,:,1]=y+12.4+(a[:,:,2]-9.2)*(5.1/8.1)
    if key==2400:
        if m=='Roofs':
            cone=a[:,:,0].min(1)<-14.5
            assert cone.sum()==24
            g[:,:,1][cone]=y+12.6+(a[:,:,2][cone]-6.2)*(4.6/3.054)
            for j,color in enumerate(('56616d','59636e','5a656f')):
                g[np.flatnonzero(cone)[j::3],:,6:9]=[int(color[i:i+2],16)/255 for i in (0,2,4)]
        if m=='Walls':
            return np.concatenate([g,band(3.5,(-16.6,6.45),24,6.2,12.6,'b8aa91')])
        if m=='Stone':
            # The two wings meet through the 1 m opening in the west wall.
            loc=np.array([-13.62,6.4,0.])@basis+orig
            frames=np.array([[*loc,s,-c,1.,2.15,-.6,.65]],'<f8')
            xyz,norm,rgb=[np.ascontiguousarray(q)for q in (g[:,:,:3],g[:,:,3:6],g[:,:,6:])]
            tags=np.empty(8192,'<i4')
            pieces=np.empty((len(tags),3,10),'<f4')
            cut=np.zeros(len(g),'<i4')
            ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
            n=lib.clip(len(g),ptr(xyz),ptr(norm),ptr(rgb),1,ptr(frames),ptr(cut),len(tags),ptr(pieces),ptr(tags))
            assert n>=0
            return np.concatenate([g[cut==0],pieces[:n][tags[:n]==0]])
    if m=='Roofs':
        e=g[:,2,:3]-g[:,0,:3];f=g[:,1,:3]-g[:,0,:3]
        normals=np.cross(e,f);length=np.linalg.norm(normals,axis=1)
        ok=length>1e-5
        g[ok,:,3:6]=(normals[ok]/length[ok,None])[:,None,:]
    return g

def shell(path,designs,lib):
    gates,changes=entry_audit.decode(path,True)
    for door in gates:
        if door[0]=='2257':door[2]=78.7
    raw=json.loads((entry.base/'oldcity/houses.json').read_bytes())
    for i,stream in enumerate(raw['streams']):
        name=f'town/oldcity/houses{i:02}.bin'
        with (Path('game')/name).open('rb') as f:
            for m,k in stream:
                offset=f.tell()
                if k not in (2257,2258,2315,2400):
                    for j in range(4):entry.places.read(f,False)
                    continue
                a,b,c=[entry.places.read(f) for j in range(3)]
                assert not entry.places.read(f,False)
                tri=np.column_stack([a.reshape(-1,3),b.reshape(-1,3),c.reshape(-1,4)]).reshape(-1,3,10)
                spans,parts=changes.get((name,offset),([],[]))
                kept=np.ones(len(tri),dtype=bool)
                for lo,hi in zip(spans[0::2],spans[1::2]):kept[lo:hi]=False
                keepers=[tri[kept]]+[part for idx,part in parts if idx<0]
                key=str(2257 if k==2258 else k)
                new=sight(k,m,np.concatenate(keepers),raw['anchors'][str(k)],designs[key]['位置'],lib)
                updates=[(-1,new)] if len(new) else []
                for idx,part in parts:
                    if idx<0:continue
                    part=part.copy()
                    if k==2257:part[:,:,1]-=.307
                    updates.append((idx,part))
                changes[name,offset]=([0,len(tri)],updates)
    write(path,entry_finish.encode(gates,changes))

def routes(game,work):
    w.GAME=game
    def flights(payload):
        q,keys,*rest=steps.decode(payload)
        items=[]
        for mode,ids in w.slices(q,keys):
            pts=w.points(q,ids)
            y=q[ids[:,0],7]+.5*q[ids[:,0],5]
            if y[-1]-y[0]>.55:items.append([mode,np.c_[pts[:,0],y,pts[:,1]].round(4).tolist()])
        return items
    db=w.Source()
    roads=db.roads('旧城区')
    db.close()
    records,body=read(game/LOC)
    gates=read(game/ENTRY)[0][0]
    out=[]
    for r in records:
        if r[0] not in KEYS:continue
        p=zlib.decompress(body[r[8]:r[8]+r[9]])
        points=[[g[1:8],w.starts(g,roads)]for g in gates if g[0]==r[0]]
        out.append(dict(slug='oldcity',id=r[0],name=r[0],use='public',gates=points,storeys=r[11],flights=flights(p)))
    write(work/'routes.json',json.dumps(out).encode())

def steps2315(orig,basis):
    faces=[]
    for j in range(6):
        height=-.10-.166*j
        near=.10 if j==0 else -1.1-.3*(j-1)
        far=-1.1-.30*j
        box=np.array([[u,v,y]for y in [-1.44,height]for u,v in [(-1.84,near),(-.16,near),(-.16,far),(-1.84,far)]])@basis+orig
        for fi,indices in enumerate([[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]):
            a,b,c,d=box[indices]
            n=np.cross(c-a,b-a);n/=np.linalg.norm(n)
            if n.dot((a+c)/2-box.mean(0))<0:n*=-1;b,d=d,b
            paint=[.75,.68,.57,1] if not fi else [.56,.48,.42,1]
            a,b,c,d=[np.r_[v,n,paint]for v in (a,b,c,d)]
            faces.extend([[a,b,c],[a,c,d]])
    return np.array(faces,'<f4')

def regrade_tower(game):
    # Replace only the six stone step tops in the 2315 aperture record.
    # Preserve every other patch, including concurrent dock additions.
    file=game/ENTRY
    original=file.read_bytes()
    data=json.loads((game/'town/oldcity/houses.json').read_bytes())
    anchor=data['anchors']['2315']
    assert abs(anchor[1]-79.2)<.001
    key=('town/oldcity/houses00.bin',1641001)
    header,body=read(file)
    ls=header[1][key[0]]
    pos=ls[1::2][ls[0::2].index(key[1])]
    n,m=struct.unpack_from('<II',body,pos)
    segment=bytearray(zlib.decompress(body[pos+8:pos+8+m]))
    attrs=np.frombuffer(segment,'<i4',struct.unpack_from('<I',segment)[0],4)
    assert attrs[0]==-1
    vertices=np.frombuffer(segment,'<f4',attrs[1]*9,4+len(attrs)*4).reshape(-1,3)
    hits=[]
    for index in range(6):
        match=np.flatnonzero(abs(vertices[:,1]-(79.16-.158*index))<.0001)
        assert len(match)==18,(index,len(match))
        vertices[match,1]=79.10-.166*index
        hits.extend(match.tolist())
    assert len(set(hits))==108
    del attrs,vertices
    compressed=zlib.compress(segment,4)
    body[pos:pos+8+m]=struct.pack('<II',n,len(compressed))+compressed
    for blocks in header[1].values():
        for i in range(1,len(blocks),2):
            if blocks[i]>pos:blocks[i]+=len(compressed)-m
    data=pack(header,body)
    ledger=json.loads((game/LEDGER).read_bytes())
    item,=[r for r in ledger if r[0]=='oldcity']
    assert item[3]==len(original)
    item[3]=len(data)
    assert original==file.read_bytes()
    write(file,data)
    write(game/LEDGER,(json.dumps(ledger,indent=1)+'\n').encode())


if __name__=='__main__':
    root=Path(sys.argv[1])
    shard=root/'shard'
    build(shard,ctypes.CDLL(sys.argv[2]))
    for p,b in region(Path('game'),shard).items():write(root/'game'/p,b)
    routes(root/"game",root/"doors")

"""Replay the existing rooftop rack placements, not town_traffic or utility yards.
Run at repository root with numpy and shapely 2. Keep the baked shells unchanged.
"""
from collections import Counter, defaultdict
from pathlib import Path
import csv, hashlib, json, struct, zlib
import numpy as np
import shapely as sh

ROOT=Path('game')
OUT=ROOT/'terrain/power/roofs'
DOC=Path('docs/design/godot3d/homes/power/roofs')
for path in (OUT,DOC):path.mkdir(exist_ok=True,parents=True)


def read_block(f,take):
    length,packed=struct.unpack('<II',f.read(8))
    if not take:
        f.seek(packed,1)
        return
    data=zlib.decompress(f.read(packed))
    assert len(data)==length
    return np.frombuffer(data,'<f4')


def stream(path,kinds=None,houses=None):
    for j,block in enumerate(json.loads(path.read_bytes())['streams']):
        src=path.with_name(f'{path.stem}{j:02d}.bin')
        if houses is not None and not any(h in houses for k,h in block):continue
        with src.open('rb') as f:
            for k,h in block:
                off=f.tell()
                keep=(kinds is None or k in kinds) and (houses is None or h in houses)
                v,_,c,_=[read_block(f,keep and i%2==0) for i in range(4)]
                if not keep:continue
                v=v.reshape(-1,3,3)
                rgb=(c.reshape(-1,3,4)[:,0,:3]*255).round().astype(int)@[65536,256,1]
                yield (src.relative_to(ROOT).as_posix(),off),k,h,v,rgb


def runs(mask,gap=1):
    ids=np.flatnonzero(mask)
    if len(ids):
        yield from np.split(ids,np.flatnonzero(np.diff(ids)>gap)+1)


def candidates():
    for p in sorted((ROOT/'town').glob('*/houses.json')):
        kinds={'Iron'}
        if p.parent.name=='star':kinds={'Walls','StarDetail','Paint'}
        for ref,k,h,v,rgb in stream(p,kinds):
            for col,gap in [(0x415f79,1),(0x475c73,51),(0x465a68,11),(0x405470,1)]:
                for ids in runs(rgb==col,gap):
                    if col==0x405470 and (ids[0]<48 or np.any(rgb[ids[0]-48:ids[0]]!=0x778695)):continue
                    yield ref,h,col,v,rgb,ids

def norm(p):
    return p/np.linalg.norm(p)


def north(a):
    return np.array([-a[1],a[0]])


# Existing vertical adjustments on the built city streams. Both the deck
# and its fixtures move. power_roofs_check replays the post-door geometry
# and compares the hashes after the original opening cuts.
CITY_RISE={2257:-.307,3491:.699,3507:.56}
cuts=defaultdict(lambda:defaultdict(list))
sites=defaultdict(list)
keys=defaultdict(set)
shells=defaultdict(list)


def omit(ref,v,l,r):
    path,off=ref
    cuts[path][off].append([int(l),int(r-l),*v[l,0].tolist(),hashlib.sha256(v[l:r].tobytes()).hexdigest()])
    keys[ref].update(range(l,r))


for ref,h,col,v,rgb,ids in candidates():
    start,stop=ids[0],ids[-1]+1
    prior,after,nx,ny,w,d,spacing={
        0x405470:(48,0,1,1,2.,1.1,0.),
        0x475c73:(24,48,6,1,.702,1.876,.028),
        0x415f79:(108,0,8,2,.673,1.278,.014)
    }[col]
    before=start-prior
    if h==2414:
        # Sole purpose of this ridge-spanning rack in _reg_fog.py.
        assert set(rgb[:before])=={0x677987,0x5d696e}
        before=0
    corrected=v.copy()
    corrected[:,:,1]+=CITY_RISE.get(h,0.)
    omit(ref,corrected,before,stop+after)
    p=v[ids].reshape(-1,3).astype(float)
    mid=p.mean(0)[[0,2]]
    high=p[p[:,1]>p[:,1].max()-.02][:,[0,2]]
    low=p[p[:,1]<p[:,1].min()+.02][:,[0,2]]
    along=norm(high.mean(0)-low.mean(0))
    axis=-north(along)
    y=v[before:start,:,1].min()-.035 if col==0x405470 else p[:,1].min()-(.19 if col==0x475c73 else .253892)
    sites[(ref[0].split('/')[1],h)].append((mid,axis,float(y),nx,ny,w,d,spacing))


# The 54 filter pool racks are split across two spatial batches inside
# ornaments. Each also has a redundant solid teal panel in its roof shell.
for ref,k,h,v,rgb in stream(ROOT/'town/star/ornaments.json',{'Paint'}):
    if not np.any(rgb==0x385476):continue
    assert set(rgb)=={0x385476,0xa2b3bb}
    assert np.min(v[:,:,0])>25909 and np.max(v[:,:,0])<25957
    assert np.min(v[:,:,2])>10255 and np.max(v[:,:,2])<10321
    omit(ref,v,0,len(v))
for ref,k,h,v,rgb in stream(ROOT/'town/star/houses.json',{'Walls'},{13377,13378}):
    ids=np.flatnonzero(rgb==0x3f5662)
    assert len(ids)==540 and np.ptp(ids)==539
    omit(ref,v,ids[0],ids[-1]+1)
    for x in (25914.,25920.,25926.) if h==13377 else (25940.,25946.,25952.):
        for z in range(10260,10317,7):
            sites['star',h].append((np.array([x,z]),np.array([0.,1.]),18.30,8,2,.643,1.25,.042))

for slug in sorted({s for s,h in sites}):
    for ref,k,h,v,rgb in stream(ROOT/f'town/{slug}/houses.json',houses={i for s,i in sites if s==slug}):
        keep=np.ones(len(v),bool)
        if ref in keys:keep[list(keys[ref])]=False
        shells[slug,h].append((k,v[keep].astype(float),rgb[keep]))


def footprint(shell,y):
    # Every horizontal shell triangle in the roof deck. Retain skylight
    # voids. Do not select underlying walls, ceilings or the old mounts.
    regions=[]
    objects=[]
    for k,v,rgb in shell:
        flat=(np.abs(v[:,:,1]-y)<.014).all(1)
        if flat.any():regions.extend(v[flat][:,:,[0,2]])
        if k in ('Leaves','Shrubs'):continue
        above=v[v[:,:,1].max(1)>y+.058]
        if len(above):objects.extend(above[:,:,[0,2]])
    deck=sh.union_all(sh.polygons(regions),grid_size=.001).buffer(.004).buffer(-.004)
    # Count vertical edges too, including chimneys with no top face.
    obs=sh.union_all(sh.convex_hull(sh.multipoints(objects)),grid_size=.002) if objects else sh.GeometryCollection()
    return deck.difference(obs)


def pitched(shell,mid):
    v=next(v for k,v,c in shell if k=='Roofs')
    normal=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    slopes=defaultdict(list)
    for tri,n in zip(v,normal):
        if abs(n[1])<.07:continue
        rise=-n[[0,2]]/n[1]
        if not (.3<np.linalg.norm(rise)<1.):continue
        group=tuple(np.rint(norm(rise)*20.))
        slopes[group].append(tri)
    choices=[]
    for key,tri in slopes.items():
        p=np.concatenate(tri)
        region=sh.MultiPoint(p[:,[0,2]]).convex_hull
        if region.area<8.:continue
        tn=np.array(tri)
        n=np.cross(tn[:,1]-tn[:,0],tn[:,2]-tn[:,0])
        along=norm(np.average(-n[:,[0,2]]/n[:,1:2],axis=0,weights=abs(n[:,1])))
        # Average slope across tile courses, with the contact plane on
        # the tops of the raised laps rather than through the clay.
        x=(p[:,[0,2]]-mid)@along
        rise=np.linalg.norm(np.average(-n[:,[0,2]]/n[:,1:2],axis=0,weights=abs(n[:,1]))) if len(tri)<=6 else (p[:,1].max()-p[:,1].min()+.022)/np.ptp(x)
        y=(p[:,1]-rise*x).max()
        choices.append((region.distance(sh.Point(mid)),region,along,rise,y))
    return min(choices,key=lambda x:x[0])[1:]

def place(shell,h,items,turned=False):
    assigned=[]
    slope=h in (2414,2340,3491,3507)
    base=items[0][2]
    direction=items[0][1]
    if slope:
        region,up,grade,datum=pitched(shell,items[0][0])
        direction=-north(up)
        angle=np.arctan(grade)
    else:
        region=footprint(shell,base)
        angle=np.deg2rad(12.)
    safe=region.buffer(-.406)
    sh.prepare(safe)
    for mid,axis,y,nx,ny,w,d,slot in items:
        assert slope or abs(y-base)<.016
        step=w+slot
        depth=d*ny+.026*(ny-1)
        if slope:
            axis=direction
        else:
            axis=north(direction) if turned else direction
        up=north(axis)
        # Try full racks first. On irregular or narrow roofs keep only
        # whole panels rather than cropping their edges at the parapet.
        chosen=False
        a=np.arange(-36,37)*.115
        candidates=np.array(np.meshgrid(a,a)).reshape(2,-1).T
        candidates=candidates[np.argsort(np.sum(candidates**2,axis=1))]
        for count in range(nx,0,-1):
            width=step*count-slot
            hw=width/2
            hd=depth*np.cos(angle)/2
            delta=mid+candidates[:,0,None]*axis+candidates[:,1,None]*up
            ok=np.ones(len(delta),bool)
            for center,u,otherw,otherd,*_ in assigned:
                du,dv=np.abs((delta-center)@np.stack([axis,up]).T).T
                ok&=(du>hw+otherw/2+.046)|(dv>hd+otherd*np.cos(angle)/2+1.605)
            for group in np.array_split(delta[ok],max(1,np.sum(ok)//28)):
                if not len(group):break
                corners=group[:,None,:]+hw*np.array([-1,1,1,-1])[:,None]*axis+hd*np.array([-1,-1,1,1])[:,None]*up
                masks=sh.covers(safe,sh.polygons(corners))
                if not masks.any():continue
                i=masks.argmax()
                center=group[i]
                setback=region.boundary.distance(sh.Polygon(corners[i]))
                level=datum+grade*((center-items[0][0])@up) if slope else base
                assigned.append((center,axis,width,depth,angle,level,count,ny,w,d,slot,slope,mid,setback,nx))
                chosen=True
                break
            if chosen:break
    if not turned and len(assigned)<len(items) and nx==1:
        # Both bearings are square to the eaves. Re-evaluate the full
        # household as one unit instead of rotating individual panels.
        alt=place(shell,h,items,True)
        if len(alt)>len(assigned):assigned=alt
    if not turned:
        for mid,*_ in items:
            if all(mid is not row[12] for row in assigned):
                skipped.append([h,*np.round(mid,3),nx*ny])
    return assigned


skipped=[]
plans={k:place(shells[k],k[1],v) for k,v in sites.items()}
def point(a,y):
    return np.array([a[0],y,a[1]])


UP=np.array([0.,1.,0.])


def quad(layer,p,u,v):
    corners=np.array([p-u-v,p+u-v,p+u+v,p-u+v])
    uv=np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.]])
    normal=norm(np.cross(v,u))
    order=[0,1,2,0,2,3]
    layer.append((corners[order],np.repeat(normal[None,:],6,axis=0),uv[order]))


def box(layer,p,u,v,n):
    for a,b,c in [(u,v,n),(v,n,u),(n,u,v)]:
        quad(layer,p+c,a,b)
        quad(layer,p-c,b,a)


def build(cell,metal,item):
    mid,axis,width,depth,a,y,nx,ny,w,d,step,pitch,old,margin,before=item
    cs,sn=np.cos(a),np.sin(a)
    x=point(axis,0.)
    t=point(north(axis),0.)
    v=t*cs+UP*sn
    n=norm(np.cross(v,x))
    frame=point(mid,y)+UP*(.12/cs if pitch else .30+sn*depth*.5)
    # A rigid framed assembly. The two factory sub-rows share one plane.
    box(metal,frame+n*.018,x*width*.5,v*depth*.5,n*.018)
    for i in range(nx):
        for j in range(ny):
            q=frame+x*((w+step)*(i-(nx-1)*.5))+v*((d+.026)*(j-(ny-1)*.5))
            quad(cell,q+n*.039,x*(w*.5-.018),v*(d*.5-.018))
    for i in (-1,1):
        beam=frame+v*(i*depth*.355)-n*.024
        box(metal,beam,x*(width*.48),v*.031,n*.024)
        for delta in np.linspace(-width*.39,width*.39,2 if nx<7 else 3):
            q=beam+x*delta
            height=.15 if pitch else q[1]-y+.012
            r=n if pitch else UP
            box(metal,q-r*height*.5,x*.035,(v if pitch else t)*.035,r*height*.5)
    return frame


def write_mesh(fp,surfaces,origin):
    vertices,normals,uvs=map(np.vstack,zip(*surfaces))
    color=np.ones((len(vertices),4))
    color[:,3]=(np.arange(len(vertices))//6%28+.4)/28.
    fp.write(struct.pack('<I',len(vertices)))
    for data in [vertices-origin,normals,uvs,color]:fp.write(data.astype('<f4').tobytes())


def table(name,fields,rows):
    with (DOC/name).open('w',encoding='utf8',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


report=[]
index=[]
with (OUT/'modules.bin').open('wb') as fp:
    for (slug,h),items in plans.items():
        if not items:continue
        faces=[]
        metal=[]
        points=[]
        for part in items:
            part=list(part)
            part[5]+=CITY_RISE.get(h,0.)
            center=build(faces,metal,part)
            mid,axis,width,depth,angle,level,nx,ny,w,d,slot,slope,old,margin,before=part
            assert margin>=.4
            points.append(center)
            report.append([slug,h,*np.round(old,3),*np.round(center,4),
                           *np.round(axis,5),round(float(np.rad2deg(angle)),3),
                           round(margin,3),.12 if slope else .3,nx*ny,before*ny])
        origin=np.mean(points,axis=0)
        index.append([*np.round(origin,5),fp.tell(),slug,h,len(faces)])
        write_mesh(fp,faces,origin)
        write_mesh(fp,metal,origin)
for page in cuts.values():
    for ranges in page.values():
        ranges.sort()
        assert all(a[0]+a[1]<=b[0] for a,b in zip(ranges,ranges[1:]))
for key,obj in [('sites',index),('cuts',cuts)]:
    (OUT/(key+'.json')).write_bytes((json.dumps(obj,separators=(',',':'))+'\n').encode('ascii'))
table('racks.csv','zone id source_x source_z x center_y z ux uz angle_deg margin_m stand_m panels requested',report)
table('unplaced.csv','id source_x source_z panels',skipped)
print(len(index),'roofs',len(report),'racks',sum(r[12] for r in report),'modules',len(skipped),'omitted')

"""Bake Kasa road snow from the shipped road vertices, not from a flat heightmap."""
from pathlib import Path
import json, subprocess as sp
from scipy.spatial import cKDTree
from collections import defaultdict
from collections import Counter
import numpy as np, shapely as sh
def raw(file):return sp.check_output(["git","-c","gc.auto=0","show","f26bba94:docs/design/world/codex/雪笠村/地图/"+file])
def features(file): return [(f['properties'],sh.geometry.shape(f['geometry'])) for f in json.loads(raw(file+'.geojson'))['features']]
def stream(s):return json.loads(Path('game/town/kasa',s+'.json').read_text())
import struct,zlib
def chunk(f):
 a,b=struct.unpack('<II',f.read(8))
 d=zlib.decompress(f.read(b));assert len(d)==a
 return d
def meshes(name):
 for j,stream_info in enumerate(stream(name)['streams']):
  with open(f'game/town/kasa/{name}{j:02d}.bin','rb') as f:
   for row in stream_info:
    key=f.tell()
    p,n,c,u=[np.frombuffer(chunk(f),'<f4') for _ in range(4)]
    yield row[0],key,p.reshape(-1,3,3),n.reshape(-1,3,3),c.reshape(-1,3,4),u
def rail():
 pages=json.loads(Path('game/terrain/rails/lines.json').read_text())
 found=[]
 for i,r in enumerate(pages):
    if np.hypot(r[0]-21900,r[2]-6315)>1300:continue
    with open('game/terrain/rails/line_%02d.bin'%r[3],'rb') as f:
      f.seek(r[4]);a=zlib.decompress(f.read(r[5])); sizes=struct.unpack('<6I',a[:24])
      w=np.frombuffer(a,dtype='<f4',offset=24+sum(sizes[:4]),count=sizes[4]//4).reshape(-1,16)
      if len(w)==0:continue
      xyz=w[:,[3,7,11]]+r[:3]
      dist=np.hypot(np.maximum(abs(xyz[:,0]-21900)-366,0),np.maximum(abs(xyz[:,2]-6315)-345,0))
      found.append((dist.min(),i,xyz[dist.argmin()]))
 return min(found)

OUT=Path('docs/design/godot3d/homes/close48/kasa_roads')
OUT.mkdir(exist_ok=True,parents=True)
axis=[g for d,g in features('道路')]
main=sh.LineString(list(axis[49].coords)[::-1]+list(axis[46].coords)[1:]+list(axis[51].coords)[::-1][1:])
paved=features('路面')
road=sh.union_all([g for d,g in paved if d['material'] in ('柏油','石砖','巷子')])
parking=[g for d,g in features('地块') if d['kind']=='parking']
lots=sh.union_all(parking)
doors=[]
cuts=[]
for d,g in features('房子'):
    if d.get('door'):
        p=sh.Point(d['door'])
        doors.append(sh.shortest_line(p,road).buffer(.85))
    cuts.append(g.buffer(2))
for i in (47,48,52,53):
    for j in (0,-1):cuts.append(sh.Point(axis[i].coords[j]).buffer(7))
stuff=features('小物件')
clear={'kbay':4.6,'bus':9,'bs_pole':8,'bs_snow':8,'busbox':8,'dropk':4,'dropw':4,'tactile':4,'zeb9':7,'zeb8':7,'lamp':.45,'bench':1.4}
for d,g in stuff:
    r=clear.get(d['kind'],3 if d['kind'].startswith('car') else 0)
    if r:cuts.append(g.buffer(r))
cuts.extend(g.buffer(7) for g in map(lambda c:sh.Point(c['x'],c['y']),json.loads(raw('停车和过马路.json'))['斑马线']))
cuts.extend(g.buffer(.55) for d,g in paved if d['material']=='步道红砖')
cuts.extend(g.buffer(.6) for d,g in features('地块') if d['kind'] in ['dvp','dvg','dvs','walk','pkwalk','water'])
exclude=sh.union_all(cuts+doors)
edge=road.buffer(.405).boundary.difference(sh.union_all([exclude,lots.buffer(.8)]).buffer(.43)).intersection(sh.box(21536,5972,22264,6658))
# Reconstruct exposed crests on road shoulders, terminating at entrances and plough cuts.
records=[]
for s in ['streets','earth']:
    for k,i,p,n,c,u in meshes(s):
        if s=='earth' and i>282660:break
        if k=='Kerb' and i>=333061:continue
        if k not in ('TideStone','Asphalt','Kerb','Marking','Drain','Sidewalk','Pebble','PebbleWide','SandRoad','Paving'):continue
        records.append((s,k,i,p,n))
def samples(s):
    owners=[];pts=[]
    for layer,k,i,p,n in records:
        if s!=layer or k not in ('TideStone','Asphalt','PebbleWide'):continue
        q=p[n[:,:,1].mean(1)>.5].reshape(-1,3)
        pts.append(q);owners.extend([i]*len(q))
    a=np.vstack(pts)
    return cKDTree(a[:,[0,2]]),a[:,1],np.array(owners)
banks=defaultdict(list)
audit=['layer,offset,x,z,length,peak_m,width_m,clearance_m']
def mound(s,ln):
    L=ln.length
    if L<2.25:return
    t=np.linspace(0,L,int(np.ceil(L/.55))+1)
    p=sh.get_coordinates(sh.line_interpolate_point(ln,t))
    v=np.gradient(p,axis=0)
    v=v/np.maximum(np.linalg.norm(v,axis=1)[:,None],.001)
    side=np.stack([-v[:,1],v[:,0]],1)
    dist,idx=tree.query(p,8)
    if dist[:,0].max()>3.75:return
    base=np.average(Y[idx],weights=1/(dist+.03)**2,axis=1)
    base[1:-1]=.26*base[:-2]+.48*base[1:-1]+.26*base[2:]
    taper=np.sin(np.minimum(np.minimum(t,L-t)/1.24,1)*np.pi*.5)
    a,b=p.T
    depth=.685+.105*np.sin(.92*a+.82*b)+.084*np.sin(.52*b-.33*a)
    if max(depth*taper)<.51:depth*=.52/max(depth*taper)
    w=np.array([-.40,-.365,-.269,-.11,.063,.254,.36,.40])
    profile=np.array([-.18,.39,.77,.965,1,.76,.36,-.18])
    stripe=p[:,None,:]+w[None,:,None]*side[:,None,:]*(.68+.32*taper[:,None,None])
    h=base[:,None]+(taper*depth)[:,None]*profile-.15*(1-taper[:,None])
    ring=np.stack([stripe[:,:,0],h,stripe[:,:,1]],2)
    start=np.arange(0,(len(p)-1)*8,8)[:,None,None]+np.arange(7)[None,:,None]
    faces=(start[:,:,:,None]+np.array([[0,1,8],[1,9,8]]))[..., :].reshape(-1,3)
    xyz=ring.reshape(-1,3)
    tri=xyz[faces]
    fn=np.cross(tri[:,2]-tri[:,0],tri[:,1]-tri[:,0])
    flip=fn[:,1]<0
    faces[flip]=faces[flip,::-1];fn[flip]*=-1
    nor=np.zeros_like(xyz)
    for j in range(3):np.add.at(nor,faces[:,j],fn)
    nor/=np.maximum(.000001,np.linalg.norm(nor,axis=1))[:,None]
    owners=np.repeat(ids[idx[:-1,0]],14)
    for owner in np.unique(owners):
        f=faces[owners==owner]
        banks[s,owner].append(np.stack([xyz[f],nor[f]]))
    assert not ln.buffer(.402).intersects(exclude)
    audit.append(f'{s},{owners[0]},{a[0]:.3f},{b[0]:.3f},{L:.3f},{max(depth*taper):.3f},0.80,{ln.distance(exclude)-.40:.3f}')
tree,Y,ids=samples('streets')
for ln in sh.get_parts(edge):mound('streets',ln)
tree,Y,ids=samples('earth')
for lot in parking:
    # Snow goes outside the paved corner on the side away from traffic.
    perimeter=lot.buffer(.41).boundary
    allowed=perimeter.difference(sh.union_all([exclude,road.buffer(1.6)]).buffer(.46))
    segments=sorted(sh.get_parts(allowed),key=lambda g:g.length,reverse=True)
    for ln in segments[:2]:
        from shapely.ops import substring
        mound('earth',substring(ln,0,min(ln.length,5.2)))
(OUT/'banks.csv').write_text('\n'.join(audit)+'\n',encoding='utf8')
print(len(audit)-1, 'windrows',len(banks),'batches')

def frame(paths,xy,points):
    nearest=sh.STRtree(paths).nearest(sh.points(xy))
    axis=np.repeat(np.asarray(paths)[nearest],3)
    t=sh.line_locate_point(axis,points)
    v=sh.get_coordinates(sh.line_interpolate_point(axis,t+.16))-sh.get_coordinates(sh.line_interpolate_point(axis,np.maximum(0,t-.16)))
    delta=sh.get_coordinates(points)-sh.get_coordinates(sh.line_interpolate_point(axis,t))
    x=(v[:,0]*delta[:,1]-v[:,1]*delta[:,0])/np.maximum(.0001,np.linalg.norm(v,axis=1))
    return np.stack([x,t],axis=1)
def fields(s,k,p):
    x=p[:,0];z=p[:,2]
    fade=np.clip(1-np.hypot(np.maximum(0,abs(x-21900)-366),np.maximum(0,abs(z-6315)-345))/150,0,1)
    pts=sh.points(x,z)
    d=sh.distance(pts,main)
    bus=sh.distance(pts,sh.union_all([axis[52],axis[53]]))
    snow=(.024+.036*np.clip(np.minimum(d-4.3,bus-3.7)/1.1,0,1))
    xy=p[:,[0,2]].reshape(-1,3,2).mean(1)
    mode=np.zeros(len(x))
    uv=np.zeros((len(x),2))
    if s=='earth':
        snow=np.where(sh.distance(pts,lots)<.2,.012,.03)
        if k=='Asphalt':snow[:]=.012
        mode[:]=3
    elif k in ('Asphalt','TideStone','PebbleWide'):
        uv=frame([main],xy,pts)
        lane=(sh.distance(sh.points(xy),main)>4.32)&(sh.distance(sh.points(xy),sh.union_all([axis[52],axis[53]]))>3.74)
        mode[:]=np.repeat(lane,3)
        if lane.any():
            mask=np.repeat(lane,3)
            uv[mask]=frame([axis[47],axis[48]],xy[lane],pts[mask])
    elif k in ('Pebble','Sidewalk','SandRoad'):
        uv=frame(axis[:46] if k=='Pebble' else [main,axis[47],axis[48]],xy,pts)
        mode[:]=2
        if k=='Pebble':
            near=sh.distance(pts,sh.union_all(doors))
            snow=np.minimum(snow,.03+.03*np.clip(near,0,1))
            # Under no.298's eaves the first two strides cross a raised threshold.
            # Keep the dry landing on the original pavers.
            snow*=np.clip((np.hypot(x-21731.6,z-6330.8)-1.62)/.86,0,1)
        if k=='Sidewalk':uv[:,0]-=np.sign(uv[:,0])*5.34
    else:
        mode[:]=5
    return snow*fade,uv,np.stack([mode,fade],1)
header={};body=bytearray()
for s,k,i,p,n in records:
    xyz=p.copy().reshape(-1,3)
    dh,uv,info=fields(s,k,xyz)
    if dh.max()<=0:continue
    xyz[:,1]+=dh
    if (s,i)==('streets',935440):
        # Fill the 2 mm notch beside 298's raised sill with the dry landing.
        # Its outside corner moved 7 cm under the step, well within the eave.
        corner=(np.abs(xyz[:,0]-21732.922)<.004)&(np.abs(xyz[:,2]-6330.953)<.004)
        assert corner.any()
        xyz[corner,2]-=.07
    extra=banks.get((s,i),[])
    parts=[xyz,uv,info]
    if extra:
        pos,norm=np.concatenate(extra,axis=1)
        parts.extend([pos,norm])
    data=b''.join(x.astype('<f4').tobytes() for x in parts)
    assert all(np.isfinite(x).all() for x in parts)
    packet=zlib.compress(data,6)
    header.setdefault('town/kasa/'+s+'00.bin',{})[str(i)]=[len(body),len(packet),len(data),len(xyz),k in ['Marking','Drain']]
    body+=packet
meta=json.dumps(header,separators=(',',':')).encode()
Path('game/terrain/places/kasa_roads.bin').write_bytes(struct.pack('<I',len(meta))+meta+body)
print(len(body),'bytes;',sum(len(x) for x in header.values()),'patches;',rail())

# Probes are interior triangle points, so physics must hit the exact imported plane.
spots={'snowway':[21816,6161],'shui':[21794,6161],'lane':[21980,6200],
       'terminal':[21822,6089],'parking':[22026,6202],'entrance':[21732.03,6330.849]}
tests={}
for name,spot in spots.items():
    group='earth' if name in ('terminal','parking') else 'streets'
    kind={'terminal':'Asphalt','parking':'Asphalt','entrance':'Pebble'}.get(name,'TideStone')
    best=1e9
    for s,k,i,p,n in records:
        if s!=group or k!=kind:continue
        center=p.astype(np.float64).mean(1)
        d=np.linalg.norm(center[:,[0,2]]-spot,axis=1)
        j=d.argmin()
        if d[j]>=best:continue
        best=d[j]
        row=header['town/kasa/'+group+'00.bin'][str(i)]
        data=zlib.decompress(body[row[0]:row[0]+row[1]])
        test=np.frombuffer(data,'<f4',count=row[3]*3).reshape(-1,3,3)[j].astype(np.float64).mean(0)
        tests[name]=[*test,center[j,1]]
for (s,i),groups in banks.items():
    for pos,norm in groups:
        if len(pos)<36:continue
        center=pos.mean(1)
        j=norm[:, :, 1].mean(1).argmax()
        if norm[j,:,1].mean()<.95:continue
        tests.setdefault('bank_'+s,[*center[j],None])
(OUT/'probes.json').write_text(json.dumps(tests,indent=2)+'\n')

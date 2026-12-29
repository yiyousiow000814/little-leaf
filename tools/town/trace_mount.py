"""Check support planes in actual loaded interior geometry, including stair overlays.
Correct near-coplanar wall and floor details without touching the survey or old rows.
"""
from collections import Counter
from functools import lru_cache
import json
from math import sin,cos
from pathlib import Path
import zlib
import numpy as np

DIR=Path(__file__).resolve().parents[2]/'game/town'


def block(data):
    n=int.from_bytes(data[:4],'little')
    return json.loads(data[4:n+4]),n+4


@lru_cache(2)
def region(slug):
    data=(DIR/'interior_data'/(slug+'.bin')).read_bytes()
    plans,start=block(data)
    return data,start,{str(p[0]):p for p in plans}


@lru_cache(2)
def fixes(name):
    data=(DIR/name).read_bytes()
    index,start=block(data)
    return data,start,index


def room(slug,uid):
    data,start,index=region(slug)
    plan=index[uid]
    offset,size=plan[8:10]
    layers=['stair_fixes.bin']
    if slug in ('snow','star'):layers.insert(0,'entry_rooms.bin')
    for name in layers:
        patch,begin,lookup=fixes(name)
        extra=lookup.get(slug+'/'+uid)
        if extra and extra[3:5]==[plan[10],plan[9]]:
            data,start,offset,size=patch,begin,*extra[:2]
            break
    raw=zlib.decompress(data[start+offset:start+offset+size])
    head,pos=block(raw)
    boxes=np.frombuffer(raw,dtype='<f4',count=head[0][0]*20,offset=pos).reshape(-1,20)
    return head,boxes


def geometry(folder):
    bank=(folder/'marks.bin').read_bytes()
    index=json.loads((folder/'marks.json').read_bytes())
    models={}
    for key,(o,n,_,size) in index.items():
        tri=np.frombuffer(zlib.decompress(bank[o:o+n]),dtype='<f4',count=size*3).reshape(-1,3,3)
        limits=tri.min(axis=(0,1)),tri.max(axis=(0,1))
        # Only faces parallel to the supporting wall can fight for depth.
        flat=tri[np.ptp(tri[:,:,2],axis=1)<.00002]
        projected=np.stack((flat[:,:,0],flat[:,:,1]),axis=2)
        e=projected[:,1]-projected[:,0]
        u=projected[:,2]-projected[:,0]
        flat=flat[abs(e[:,0]*u[:,1]-e[:,1]*u[:,0])>.000025]
        # Positive depth extends into the room, Godot mesh Z points out.
        models[key]=(*limits,-flat[:,:,2].mean(1),flat[:,:,:2].min(1),flat[:,:,:2].max(1))
    return models


def nearest_wall(models,key,x,y,z,a,boxes):
    lo,hi,depth,uv,high=models[key]
    if not len(depth) or y<.35 or not len(boxes):return 0.
    c,s=cos(a),sin(a)
    dx,dz=boxes[:,3]-x,boxes[:,11]-z
    span=np.abs(c*boxes[:,0]-s*boxes[:,8])+np.abs(c*boxes[:,2]-s*boxes[:,10])
    wall=np.abs(s*boxes[:,0]+c*boxes[:,8])+np.abs(s*boxes[:,2]+c*boxes[:,10])
    px=c*dx-s*dz
    py=boxes[:,7]-y
    face=-s*dx-c*dz+wall/2
    axis=np.minimum(abs(c*boxes[:,0]-s*boxes[:,8]),abs(c*boxes[:,2]-s*boxes[:,10]))
    hits=(abs(face)<.073)&(wall<.71)&(span>.16)&(axis<.00008)&(boxes[:,5]>.14)
    hits &= (px+span/2>lo[0])&(px-span/2<hi[0])&(py+boxes[:,5]/2>lo[1])&(py-boxes[:,5]/2<hi[1])
    distances=[]
    for j in np.flatnonzero(hits):
        ok=(high[:,0]>px[j]-span[j]/2)&(uv[:,0]<px[j]+span[j]/2)
        ok &= (high[:,1]>py[j]-boxes[j,5]/2)&(uv[:,1]<py[j]+boxes[j,5]/2)
        distances.extend(depth[ok]-face[j])
    if not distances:return 0.
    gap=np.array(distances)
    if min(abs(gap))>.0018:return 0.
    for mm in (4,5,6,7,8,9,10,11,12):
        if min(abs(gap+mm*.001))>=.0035:return mm*.001
    return 0.


@lru_cache(1)
def furniture():
    return json.loads((DIR/'indoor_fit.json').read_bytes())


@lru_cache(1)
def layout(slug):
    base=DIR/'furnish'/slug
    return json.loads(base.with_suffix('.json').read_bytes()),base.with_suffix('.bin').read_bytes()


def moved(slug,uid):
    # Read the same local fit deltas as furnish.gd. Only rigid translations
    # are eligible. Scaling a prop also changes its available surface.
    plan=furniture().get(slug,{}).get(uid)
    if not plan or not plan[1]:return []
    index,pack=layout(slug)
    if uid not in index:return []
    o,n=index[uid][:2]
    rows=json.loads(zlib.decompress(pack[o:o+n]))[0]
    result=[]
    for i,dx,dz,name,*extra in plan[1]:
        if extra or i>=len(rows) or rows[i][0]!=name or not (dx or dz):continue
        row=rows[i]
        if not any(word in name for word in ('桌','台','凳','椅','柜','架','床','箱')):continue
        if len(row)>5 and row[5:7]!=[1.,1.]:continue
        result.append((name,*row[1:5],dx,dz))
    return result


def support(model,x,y,z,changes):
    if not changes:return 0.,0.
    import trace_seat as seat
    import traces
    if not hasattr(traces,'catalog'):
        traces.catalog=json.loads((DIR/'furnish/catalog.json').read_bytes())
    low,high,*_=model
    if high[1]-low[1]>.42 or low[1]<-.012 or y<.15:return 0.,0.
    candidates=[]
    for name,tx,ty,tz,angle,dx,dz in changes:
        if abs(tx-x)>2 or abs(tz-z)>2 or not .19<y-ty<2.34:continue
        c,s=cos(angle),sin(angle)
        u=c*(x-tx)-s*(z-tz)
        v=s*(x-tx)+c*(z-tz)
        a,b,*_=seat.mesh_data(traces,name)
        if not a[0]<=u<=b[0] or not a[2]<=v<=b[2]:continue
        height=seat.top(traces,name,round(u,5),round(v,5))
        if height is None:continue
        if -.003<=y+low[1]-ty-height<=.009:
            candidates.append((dx,dz))
    return candidates[0] if len(candidates)==1 else (0.,0.)


def build(folder,slugs):
    models=geometry(folder)
    count=Counter()
    corrections={}
    for slug in slugs:
        houses={}
        for uid,rows in json.loads((folder/(slug+'.json')).read_bytes()).items():
            head,boxes=room(slug,uid)
            changes=moved(slug,uid)
            shifts=[]
            for i,(key,x,y,z,a) in enumerate(rows):
                if key.startswith('Z/grip'):
                    assert int(x)<len(head[3]),(slug,uid,key)
                    count['grips']+=1
                    continue
                # Match interiors.gd's +4 mm flush floor finish, which covers
                # some thin wear patterns originally set on the slab at y=0.
                lo,hi=models[key][:2]
                lift=0.
                if -.004<y+lo[1]<.0057 and y+hi[1]<.013:
                    slab=(abs(boxes[:,5]-.17)<.0001)&(abs(boxes[:,7]+.085)<.0001)
                    if slab.any():
                        b=boxes[slab]
                        if np.any((abs(b[:,3]-x)<abs(b[:,0])*.5)&(abs(b[:,11]-z)<abs(b[:,10])*.5)):
                            lift=.007-y-lo[1]
                            count['floor']+=1
                tx,tz=support(models[key],x,y,z,changes)
                if tx or tz:count['table']+=1
                x,z=x+tx,z+tz
                dy=nearest_wall(models,key,x,y,z,a,boxes)
                if dy:
                    count['wall']+=1
                    assert nearest_wall(models,key,x-sin(a)*dy,y,z-cos(a)*dy,a,boxes)==0
                if dy or lift or tx or tz:
                    shifts.append([i,key,round(float(dy),5),round(float(lift),5)]+([tx,tz] if tx or tz else []))
            if shifts:houses[uid]=shifts
        if houses:corrections[slug]=houses
    return corrections,count


def save(folder,slugs):
    data,count=build(folder,slugs)
    raw=json.dumps(data,separators=(',',':')).encode()
    (folder/'mounts.bin').write_bytes(len(raw).to_bytes(4,'little')+zlib.compress(raw))
    print('Anchors:',dict(count),flush=True)


def overlaps(folder,slugs,corrections):
    """Check the new room-space groups against all previous details.
    Moving handles are tested separately in the Godot scene.
    """
    import trace_lived as tl
    models=geometry(folder)
    count=Counter()
    conflicts=[]
    for slug in slugs:
        for uid,rows in json.loads((folder/(slug+'.json')).read_bytes()).items():
            shifts=corrections.get(slug,{}).get(uid,[])
            earlier=[]
            for i,(key,x,y,z,a) in enumerate(rows):
                if key.startswith('Z/grip'):continue
                for move in shifts:
                    if i!=move[0]:continue
                    x-=sin(a)*move[2]
                    y+=move[3]
                    z-=cos(a)*move[2]
                    if len(move)==6:
                        x+=move[4]
                        z+=move[5]
                lo,hi=models[key][:2]
                rect=tl._rect(x,-z,a,(lo[0],-hi[2]),(hi[0],-lo[2]))
                kind=key.removeprefix('R/')
                if kind.startswith(('J/','K/','Y/','Z/')):
                    count[kind[0]]+=1
                    for prev,shape,high,low in earlier:
                        if y+lo[1]>=high-.005 or y+hi[1]<=low+.005:continue
                        if rect.intersection(shape).area>.001:
                            conflicts.append((slug,uid,key,prev))
                earlier.append((key,rect,y+hi[1],y+lo[1]))
    return count,conflicts


if __name__=='__main__':
    import traces
    folder=DIR/'traces'
    data,count=build(folder,list(traces.PLACES)+['star'])
    assert data==json.loads(zlib.decompress((folder/'mounts.bin').read_bytes()[4:]))
    print('Anchors verified:',dict(count))
    instances,conflicts=overlaps(folder,list(traces.PLACES)+['star'],data)
    print('Room-space checks:',dict(instances))
    assert not conflicts,conflicts[:16]

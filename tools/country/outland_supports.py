"""Find actual exposed support planes, including round room faces and imported furniture."""
from functools import lru_cache
from math import atan2,cos,sin,hypot,pi
import json
import struct
import zlib

import numpy as np
import shapely as sh


def around(m,w,d,z,high,near,room,floor,back,NoPlace):
    """Fallback for the small, window-filled and polygonal buildings."""
    from large_plan import polygon
    opts=[]
    if m.bands is None:
        m.bands=[(b['底'],b['顶'],sh.union_all([polygon(q['形']) for q in b['块']])) for b in m.f['墙']]
    gates=[q for q in m.doors if q[2].get('大门')]
    if near and not gates:raise NoPlace
    for r in m.f['房间']:
        if any(word in r['名']+r['类'] for word in ('厕所','洗澡','淋浴','洗手间','挑空','露天院子')):continue
        if room and room not in r['名']+r['类']:continue
        shape='形状' in r
        region=polygon(r['形状']) if shape else sh.box(*r['范围'])
        for piece in sh.get_parts(region):
            pts=sh.get_coordinates(piece.exterior)
            if not sh.is_ccw(piece.exterior):pts=pts[::-1]
            for (x,y),(u,v) in zip(pts,pts[1:]):
                L=hypot(x-u,y-v)
                if L<w+.012:continue
                a=atan2(v-y,u-x)
                if back and cos(a)>-.99:continue
                for k in np.linspace(.5*w+.005,L-.5*w-.005,max(2,int((L-w)*16))):
                    px=x+cos(a)*k
                    py=y+sin(a)*k
                    dist=min((hypot(px-i,py-j)-q['宽']/2 for i,j,q in gates),default=0.) if near else abs(k-L/2)
                    if near and dist>1.8:continue
                    opts.append((dist,px,py,a,r['名'],shape,r['净高'],piece))
    for delta in ((0.,) if floor or z<.1 else (0.,.22,-.2,.43,-.36,.65,.88)):
        for _,x,y,a,name,shape,h,region in sorted(opts,key=lambda q:q[0]):
            base=z+delta
            if base<0 or base+high>h-.18:continue
            shift=.003 if shape else m.projection(round(a*2/pi)%4,x,y,base)
            m.frame(x-shift*sin(a),y+shift*cos(a),a,base,name+('墙脚' if floor else '墙面'))
            corners=[m.p(i*w/2,j,0)[:2] for i,j in ((1,0),(1,d),(-1,d),(-1,0))]
            box=sh.Polygon(corners)
            l,f,u,v=box.bounds
            volume=(l,f,base,u,v,base+high)
            if not m.check(volume) or not region.covers(box):continue
            line=sh.LineString([m.p(i*w/2,-shift-.027,0)[:2] for i in (-1,1)])
            bands=[q for low,top,q in m.bands if low<base+high and top>base]
            if not bands or not all(q.covers(line) for q in bands):continue
            m.obstacles.append(volume)
            return
    raise NoPlace


@lru_cache(None)
def catalog():
    from outland_rooms import STORE
    return json.loads((STORE/'catalog.json').read_bytes())


@lru_cache(96)
def triangles(name):
    from outland_rooms import STORE
    offset,n,size,*rest=catalog()[name]
    part=rest[4] if len(rest)>4 else ''
    with (STORE/f'meshes{part or ""}.bin').open('rb') as f:
        f.seek(offset)
        raw=zlib.decompress(f.read(n))
    out=[]
    pos=0
    assert len(raw)==size
    while pos<size:
        _,verts,count=struct.unpack_from('<III',raw,pos)
        points=np.frombuffer(raw,'<f4',count=verts*3,offset=pos+12).reshape(-1,3)
        ix=np.frombuffer(raw,'<u4',count=count,offset=pos+12+40*verts)
        out.append(points[ix].reshape(-1,3,3))
        pos+=12+40*verts+4*count
    assert pos==size
    return np.concatenate(out).astype(float)


def models(m,names):
    m.check((0,0,-1,0,0,-.5))
    for i,q in enumerate(m.home.mark_layout):
        if q[2]>.3:continue
        if q[0].split('_')[0] in names:yield i,q


def place(m,names,width,depth,high,NoPlace,lo=.30,hi=1.21):
    """Find a continuous flat patch, excluding all parts extending above it."""
    from outland_marks import blocked
    candidates=[]
    for i,q in models(m,names):
        key,x,z,v,a,*extra=q
        ax,ay=extra[:2] or (1.,1.)
        f=triangles(key)
        uv=f[:,:,(0,2)]*[ax,-ay]
        h=f[:,:,1]
        planes=np.round(h[:,0],4)
        lower=max(.52,lo) if '桌' in key and '矮' not in key else lo
        horizontal=(np.ptp(h,axis=1)<.0001)&(planes>lower)&(planes<hi)
        for plane in np.unique(planes[horizontal]):
            faces=uv[horizontal&(planes==plane)]
            # Reject tiny faces before boolean operations.
            if np.ptp(faces[:,:,0])<width or np.ptp(faces[:,:,1])<depth:continue
            shape=sh.union_all(sh.polygons(faces))
            if shape.area<width*depth:continue
            cover=uv[(h.max(axis=1)>plane+.002)&(h.min(axis=1)<plane+max(.14,high)+.01)]
            if len(cover):
                aa=np.floor(cover.min(axis=1)*100)/100-.003
                bb=np.ceil(cover.max(axis=1)*100)/100+.003
                boxes=sh.box(*np.unique(np.column_stack([aa,bb]),axis=0).T)
                shape=shape-sh.union_all(boxes)
            for piece in sh.get_parts(shape):
                if piece.area<width*depth:continue
                l,b,r,t=piece.bounds
                if r-l<width or t-b<depth:continue
                uvals=np.linspace(l+width*.5,r-width*.5,13)
                vvals=np.linspace(b+depth*.5,t-depth*.5,11)
                us,vs=[p.flatten() for p in np.meshgrid(uvals,vvals)]
                free=sh.covers(piece,sh.box(us-width*.5,vs-depth*.5,us+width*.5,vs+depth*.5))
                if not np.any(free):continue
                score=np.square(us-(l+r)/2)+np.square(vs-(b+t)/2)
                index=np.argmin(np.where(free,score,np.inf))
                u,y=us[index],vs[index]
                candidates.append((names.index(key.split('_')[0]),-piece.area,i,key,x+u*cos(a)-y*sin(a),-v+u*sin(a)+y*cos(a),a,z+plane))
    for _,_,i,key,x,y,a,z in sorted(candidates):
        m.frame(x,y,a,z+.001,key+'表面')
        bounds=sh.MultiPoint([m.p(j*width/2,k*depth/2,0)[:2] for j in (-1,1) for k in (-1,1)]).bounds
        rect=(*bounds[:2],z,*bounds[2:],z+high)
        if any(j!=i and blocked(rect,vol) for j,vol in enumerate(m.volumes)):continue
        if any(blocked(rect,vol) for vol in m.obstacles if vol not in map(tuple,m.volumes)):continue
        m.obstacles.append(rect)
        return
    raise NoPlace

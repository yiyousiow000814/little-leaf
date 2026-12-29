"""Open the two surveyed station lift shafts in the Star archive, keeping the
original geometry outside the bores. Rebuild after changing the station meshes.
"""
from pathlib import Path
import json
import struct
import zlib
import numpy as np
import shapely as sh
from shapely.ops import triangulate
import places

DEST=places.OUT/'star_lift.bin'
centres=(27.75,32.23)
shafts=sh.union_all([sh.box(x-1.08,14.08,x+1.08,16.93) for x in centres])
ports=sh.union_all([sh.box(x-.88,17.40,x+.88,18.54) for x in centres])
# Work in local station u, v, height axes. The two lower floors and
# the glass tower share this exact frame.
axes=np.array([[.0004,1.,0],[0.,0.,1.],[1.,-.0004,0.]])
pivot=np.array([25732.,12.8,10350.])
bore=[]
for center in centres:
    bore.append(([center-1.08,14.08,.05],[center+1.08,16.93,28.8]))
    bore.append(([center-.88,16.91,25.91],[center+.88,18.54,28.38]))
    # Remove the old static cabin in the middle of each shaft.
    bore.append(([center-1.65,13.43,13.30],[center+1.65,17.39,17.25]))


def split(poly,axis,sign,cut):
    pos=[];neg=[]
    a=poly[-1];v=sign*(a[axis]-cut)
    for b in poly:
        w=sign*(b[axis]-cut)
        if (v>0)!=(w>0):
            c=a+(b-a)*(v/(v-w))
            pos.append(c);neg.append(c)
        (pos if w>0 else neg).append(b)
        a,v=b,w
    return pos,neg


def outside(tri,lo,hi):
    keep=list(tri)
    for j in range(3):
        for sign,value in ((1,lo[j]),(-1,hi[j])):
            if not keep:return
            keep,out=split(keep,j,sign,value)
            for i in range(2,len(out)):
                yield [out[0],out[i-1],out[i]]


def shell(streams,tower):
    v,n,c=streams
    if tower:
        # Top face of the monolithic plinth was 40 cm above the lobby
        # floor over the entire tower, clipping the first row of chairs.
        v=v.copy()
        v[np.abs(v[:,1]-39.2)<.002,1]=38.76
    local=(v-pivot)@axes
    data=np.column_stack((local,v,n,c)).reshape(-1,3,13)
    for lo,hi in bore:
        mask=((data[:,:,:3].min(1)<hi)&(data[:,:,:3].max(1)>lo)).all(1)
        if not mask.any():continue
        extra=[t for tri in data[mask] for t in outside(tri,lo,hi)]
        data=np.concatenate([data[~mask],np.asarray(extra).reshape(-1,3,13)])
    flat=data.reshape(-1,13)
    return b''.join(np.asarray(f,'<f4').tobytes() for f in (flat[:,3:6],flat[:,6:9],flat[:,9:]))


def qrect(q):
    x,y=-q[11],q[3]
    r,t=abs(q[10])/2,abs(q[0])/2
    for part in sh.get_parts(sh.box(y-t,x-r,y+t,x+r).difference(shafts)):
        # Triangular decomposition into axis-aligned strips keeps all floor
        # collision entries in the same primitive format as the bake.
        cuts=np.unique(sh.get_coordinates(part)[:,0])
        for a,b in zip(cuts,cuts[1:]):
            for strip in sh.get_parts(sh.intersection(part,sh.box(a,0,b,30))):
                if strip.area<1e-6:continue
                u,v,x1,y1=strip.bounds
                assert abs((x1-u)*(y1-v)-strip.area)<1e-5
                yield [u,v,x1,y1]


def opening(q):
    a=q[[3,11]]*[1,-1]
    b=a+q[[0,8]]*[1,-1]
    c=a-q[[2,10]]*[1,-1]
    p=sh.Polygon([a,b,c])
    if not p.intersects(ports) or p.area<1e-6:
        yield q
        return
    for t in triangulate(p.difference(ports)):
        if not p.difference(ports).covers(t.representative_point()):continue
        a,b,c=sh.get_coordinates(t)[:3]
        if t.exterior.is_ccw!=p.exterior.is_ccw:b,c=c,b
        r=q.copy()
        r[[3,11]]=a*[1,-1]
        r[[0,8]]=(b-a)*[1,-1]
        r[[2,10]]=(c-a)*[-1,1]
        yield r


def adjust(q,kind,upper):
    x,y,z=q[3],-q[11],q[7]
    if upper and kind==2 and 26<z<28.5 and 17.86<y<18.49:
        yield from opening(q)
        return
    if not upper:
        if kind==0 and 4.85<z<9.89 and 14.<y<16.9 and 26<x<34:
            for a,b,c,d in qrect(q):
                t=q.copy()
                t[[3,11,0,10]]=[(a+c)/2,-(b+d)/2,c-a,d-b]
                yield t
            return
        if kind in (1,3,4) and 3.8<z<9.9 and 14.<y<16.9 and any(abs(x-u)<1.13 for u in centres):
            return
    yield q


def inside(blob,upper):
    end=4+struct.unpack_from('<I',blob)[0]
    counts,hits,lights,leaves=json.loads(blob[4:end])
    mapping={};parts=[]
    for kind,n in enumerate(counts):
        rows=np.frombuffer(blob,'<f4',n*20,end).reshape(-1,20)
        end+=n*80
        changed=[]
        for ix,q in enumerate(rows):
            start=len(changed)
            changed.extend(adjust(q,kind,upper))
            mapping[kind,ix]=range(start,len(changed))
        parts.append(np.asarray(changed,'<f4').tobytes())
        counts[kind]=len(changed)
    contacts=[]
    for pair in hits:
        if len(pair)==2:
            contacts.extend([[pair[0],i] for i in mapping[tuple(pair)]])
        else:contacts.append(pair)
    if not upper:
        lights=[v for v in lights if not any(abs(v[0]-x)<1.1 and 14.<-v[2]<17. for x in centres)]
    head=json.dumps([counts,contacts,lights,leaves],separators=(',',':')).encode()
    return struct.pack('<I',len(head))+head+b''.join(parts)


def bake():
    index={};parts=bytearray()
    path=places.ROOT/'town/star'
    for i,items in enumerate(places.read_json(path/'houses.json')['streams']):
        with (path/f'houses{i:02}.bin').open('rb') as f:
            for material,ref in items:
                pos=f.tell()
                if ref not in (13307,1330702) or material!='Walls':
                    for _ in range(4):places.read(f,False)
                    continue
                blocks=[places.read(f).reshape(-1,j) for j in (3,3,4)]
                places.read(f,False)
                raw=shell(blocks,ref==1330702)
                index[str(pos)]=[len(parts),len(raw)//120,len(blocks[0])//3,i]
                parts.extend(places.compress(raw))
    with (places.ROOT/'town/stair_fixes.bin').open('rb') as fp:
        entries=json.loads(fp.read(struct.unpack('<I',fp.read(4))[0]))
        initial=fp.tell()
        for key in ('13307','1330702'):
            start,n,_,*_=entries['star/'+key]
            fp.seek(initial+start)
            data=inside(zlib.decompress(fp.read(n)),key=='1330702')
            index[key]=[len(parts)]
            parts.extend(places.compress(data))
    assert len(index)==4,index
    head=json.dumps(index).encode()
    DEST.write_bytes(struct.pack('<I',len(head))+head+parts)
    print(index)


if __name__=='__main__':bake()

"""Clip thermoplastic markings to the triangulated lane crown, in world metres."""
from pathlib import Path
import json,struct,zlib
import numpy as np
import shapely as sh
from shapely.affinity import rotate,translate
from shapely.geometry import box

root=Path(__file__).resolve().parents[2]/'game/shell'
meta=json.loads((root/'island.json').read_bytes())
crossings=json.loads((root/'crossings.json').read_bytes())
def chunk():
    n,b=struct.unpack('<II',f.read(8))
    return zlib.decompress(f.read(b))
with (root/'island.bin').open('rb') as f:
    for _ in range(3):chunk()
    blocks=[]
    for name,size in meta['groups']:
        pos=chunk()
        if name.startswith('Lane_'):
            blocks.append(np.frombuffer(pos,'<f4').reshape(-1,3,3))
        chunk();chunk()
lanes=np.concatenate(blocks).astype(float)
patch=sh.polygons(lanes[:,:,[0,2]])
ids=sh.STRtree(patch)
out=[]
# Tooth tips face approaching traffic. Divider checks exclude transverse yield rows.
def offset(line,s,v=0.):
    # Increasing stations point away from the junction. In XZ the
    # incoming lane of a left-driving vehicle is on the positive normal.
    a,b=line.interpolate(s-.18),line.interpolate(s+.18)
    t=np.subtract(b.coords[0],a.coords[0])
    return np.array(line.interpolate(s).coords[0])+v*np.array([-t[1],t[0]])/np.linalg.norm(t)

def approach(line,priority,width,length):
    # Find the give-way edge in each track across the approach. A skew
    # intersection needs staggered stations to follow the kerb.
    def limit(side):
        lo,hi=.25,13.
        for _ in range(17):
            s=(lo+hi)*.5
            if priority.covers(sh.Point(offset(line,s,side))):lo=s
            else:hi=s
        assert .3<hi<12.9
        return hi
    for v in np.linspace(.46,width-.48,6):
        yield sh.Polygon([offset(line,limit(t),t) for t in (v-.142,v+.142)]+[offset(line,limit(v)+.36,v)])
    # Separate the guide from the yield row. Follow the full lane bend.
    start=limit(0)+.75
    yield stripe(line,start,start+length)

def stripe(line,start,end):
    from scipy.ndimage import gaussian_filter1d
    # Extend the sample well past both caps for a continuous tangent.
    station=np.linspace(start,end,51)
    step=station[1]-station[0]
    k=int(3.6/step)
    samples=np.r_[start-step*np.arange(k,0,-1),station,end+step*np.arange(1,k+1)]
    xz=sh.get_coordinates(sh.line_interpolate_point(line,np.clip(samples,0,line.length)))
    curve=gaussian_filter1d(xz,.89/step,axis=0)[k:-k]
    return sh.LineString(curve).simplify(.003).buffer(.061,cap_style=2,quad_segs=3)

def paints(stations=None,dividers_only=False):
    from frontage import tee,west_curve
    links={int(i):sh.LineString(pts) for i,pts in json.loads((root/'street_links.json').read_bytes())['axes'].items()}
    pts,_=json.loads((root/'centreline.json').read_bytes())
    main=sh.LineString(pts)
    quay=sh.LineString([(5872.6,15884.0),(5857.5,15857.4),(5851.3,15843.9),(5847.3,15830.0),(5841.8,15801.9)])
    bend=west_curve(links[19])
    through=main.buffer(4.39,quad_segs=16)
    arms=[(sh.reverse(links[11]),bend.buffer(4.31),3.1,6.3),
          (links[10],through,3.1,5.6),(links[11],through,3.1,5.7),
          (links[12],through,3.1,6.6),(links[13],quay.buffer(5.13),3.1,5.6),
          (sh.reverse(links[10]),through,3.1,6.6),(quay,through,4.28,6.1)]
    for line,priority,width,length in arms:
        pieces=list(approach(line,priority,width,length))
        yield from (pieces[-1:] if dividers_only else pieces)
    # Re-phase complete runs between junction mouths instead of clipping a
    # pre-spaced dash or leaving a lone stub inside the intersection.
    def dashed(axis,start,end,interruptions):
        cursor=start
        for a,b in sorted(interruptions)+[(end,end)]:
            gap=a-cursor
            if gap>3.8:
                count=max(1,round(gap/5.65))
                for i in range(count):
                    mid=cursor+gap*(i+.5)/count
                    if stations is not None and axis is main:stations.append(mid)
                    yield stripe(axis,mid-1.17,mid+1.17)
            cursor=max(cursor,b)
    avoid=[]
    for lane,_,_,_ in arms[1:]:
        d=main.project(sh.Point(lane.coords[0]))
        if lane is not links[13]:avoid.append((d-4.5,d+4.5))
    for a,b,_,_ in crossings:
        q=sh.Point(a,b)
        if main.distance(q)<1.:
            d=main.project(q)
            avoid.append((d-2.25,d+2.25))
    yield from dashed(bend,1.4,bend.project(sh.Point(tee))-4.5,[])
    yield from dashed(main,main.project(sh.Point(tee))+4.5,main.length-9.,avoid)
    t=quay.project(sh.Point(links[13].coords[0]))
    # Re-phase complete dashes between the three driveway crossing envelopes.
    yield from dashed(quay,t+4.7,quay.length-11.,[(36.7,40.15),(43.85,47.12),(61.58,65.12)])
def marks(stations=None):
    for x,z,a,n in crossings:
        bars=[]
        for j in range(-(n//2-1),n//2):
            b=box(.7*j-.159,-1.088,.7*j+.159,1.088).buffer(.026,quad_segs=3)
            bars.append(translate(rotate(b,a,origin=(0,0),use_radians=True),x,z))
        yield x,bars
    yield 5708.55,list(paints(stations))
if __name__=="__main__":
    stations=[]
    for x,bars in marks(stations):
        coverage=0.
        for b in bars:
            previous=coverage
            for idx in ids.query(b,predicate='intersects'):
                piece=b.intersection(patch[idx])
                if piece.area<.00001:continue
                coverage+=piece.area
                p,q,r=lanes[idx]
                normal=np.cross(q-p,r-p)
                if abs(normal[1])<1.e-7:continue
                def point(u,v,h):
                    return [u,p[1]+h-((u-p[0])*normal[0]+(v-p[2])*normal[2])/normal[1],v]
                for face in sh.get_parts(sh.constrained_delaunay_triangles(piece)):
                    pts=list(face.exterior.coords)[:3]
                    out.extend(point(u,v,.0055) for u,v in pts)
                    for j in range(3):
                        u,v=pts[j-1],pts[j]
                        if b.boundary.distance(sh.Point(np.mean([u,v],axis=0)))>.00001:continue
                        l,h=point(*u,-.001),point(*u,.0055)
                        m,t=point(*v,-.001),point(*v,.0055)
                        out.extend([l,m,h,m,t,h])
            assert abs(coverage-previous-b.area)<max(.00015,b.area*.003),(b.centroid,coverage-previous,b.area)
        print(round(x,1),len(bars),'bars',round(coverage/sum(b.area for b in bars),3))
        assert coverage>sum(b.area for b in bars)*.94
    np.asarray(out,'<f4').tofile(root/'markings.bin')

if __name__=='__main__':
    centre=root/'centreline.json'
    centre.write_text(json.dumps([json.loads(centre.read_bytes())[0],stations]))

"""Continuous crowned carriageway and raised footways. The source survey stays in metres."""
import math
import shapely as sh
import numpy as np
from shapely.geometry import box
from shapely.affinity import rotate,translate

def construct(frame,ground,paving,features,collision,thresholds,entries,crosscuts,road,walk):
    joins=sh.union_all([g for p,g in paving() if p['material']=='步道红砖']+[thresholds])
    ramps=entries.union(crosscuts)
    rear=joins.difference(road.buffer(1.65))
    from functools import lru_cache
    boundary=road.boundary
    sh.prepare(road)
    @lru_cache(None)
    def levels(x,y):
        pt=sh.Point(x,y)
        dr=pt.distance(boundary)
        ramp=min(1.,pt.distance(ramps)/3.12,pt.distance(rear)/1.87)
        ramp=ramp*ramp*(3-2*ramp)
        return (.034+.039*min(1.,dr/2.55),.034+.01*min(1.,dr/1.92)+.115*ramp)
    def mat(name,x,y):
        return frame(key=name+'_%d_%d'%(x//32,y//32))
    for kind,geo in enumerate([road,walk]):
        surface='Walk' if kind else 'Lane'
        segments=sh.get_parts(geo)
        for poly in segments:
            if poly.area<.004:continue
            x,y,X,Y=poly.bounds
            gy,gx=np.mgrid[math.floor(y):math.ceil(Y),math.floor(x):math.ceil(X)]
            if kind:
                gy,gx=np.mgrid[math.floor(y):math.ceil(Y):.5,math.floor(x):math.ceil(X):.5]
            size=.5 if kind else 1.
            grid=sh.box(gx,gy,gx+size,gy+size).ravel()
            grid=grid[sh.intersects(grid,poly)]
            cells=sh.get_parts(sh.intersection(grid,poly))
            cells=cells[sh.area(cells)>.00002]
            tris=sh.get_parts(sh.constrained_delaunay_triangles(cells))
            for pts in sh.get_coordinates(tris).reshape(-1,4,2):
                vs=[(a,b,ground(a,b)+levels(a,b)[kind]) for a,b in pts[:3]]
                mat(surface,*pts[0]).tri(*vs,'ffffff',True)
            # Include holes and islands. Offset parallel ridges inward on the
            # pedestrian side, using a continuous mitre around each corner.
            for ring in sh.get_rings(sh.orient_polygons(poly)):
                raw=list(ring.coords)
                nodes=[]
                for p,q in zip(raw,raw[1:]):
                    # Split at the same grid lines as the walk and road triangles.
                    ts={0.}
                    for a,b in zip(p,q):
                        if abs(b-a)<1.e-8:continue
                        for n in range(math.floor(min(a,b)/size)+1,math.ceil(max(a,b)/size)):
                            ts.add(round((n*size-a)/(b-a),8))
                    for t in sorted(ts):
                        pt=(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)
                        if not nodes or math.dist(pt,nodes[-1])>1.e-6:nodes.append(pt)
                rows=[]
                for i,(a,b) in enumerate(nodes):
                    def unit(v,w):
                        d=max(math.dist(v,w),1.e-6)
                        return ((v[1]-w[1])/d,(w[0]-v[0])/d)
                    m=unit(nodes[i-1],(a,b));n=unit((a,b),nodes[(i+1)%len(nodes)])
                    k=max(.87,1+m[0]*n[0]+m[1]*n[1])
                    u,v=(m[0]+n[0])/k,(m[1]+n[1])/k
                    def at(t,d):
                        x,y=a+u*t,b+v*t
                        return (x,y,ground(x,y)+levels(x,y)[kind]+d)
                    # Taper the raised stones into a flush, traversable channel.
                    # Its cap follows the grade of the pavement behind it.
                    drop=max(0.,1.-sh.Point(a,b).distance(entries)/.77) if kind else 0.
                    crown=.016-.012*drop
                    rows.append([at(0,-.215),at(0,.001),at(.024,crown),at(.163,crown),at(.179,-.002),at(-.49,-.201)])
                travel=0.
                for i,row in enumerate(rows):
                    prev=rows[i-1]
                    a,b=row[1][:2]
                    side=mat('Trim',a,b)
                    face='b5a387' if kind else '696b64'
                    side.q(prev[0],row[0],row[1],prev[1],face)
                    mid=sh.Point((a+prev[1][0])*.5,(b+prev[1][1])*.5)
                    travel+=math.dist(row[1],prev[1])
                    if kind and mid.distance(boundary)<.002 and mid.distance(entries)<=.095:
                        sill=mat('Sill',a,b)
                        for j,tint in enumerate(['bfae91','d7c7aa' if int(travel/.86)%3 else 'd1c2a6','bbaa8a'],1):
                            sill.q(prev[j],row[j],row[j+1],prev[j+1],tint)
                    elif kind and mid.distance(boundary)<.002 and mid.distance(ramps)>.095:
                        for j,tint in enumerate(['e7d4ad','ecdbbb' if int(travel/.86)%3 else 'dfceae','bba788'],1):
                            side.q(prev[j],row[j],row[j+1],prev[j+1],tint)
                        if travel>=.86 and math.dist(row[2],prev[2])>.18:
                            travel%=.86
                            def edge(k):
                                return tuple(.975*b+.025*a+(.004 if t==2 else 0.) for t,(a,b) in enumerate(zip(prev[k],row[k])))
                            side.q(edge(2),row[2],row[3],edge(3),'ad9878')
                    # A non-rendered bevel lets the player step off grass and
                    # onto the sidewalk without hitting a vertical collider.
                    if kind:
                        collision.extend([(prev[5],row[5],row[1]),(prev[5],row[1],prev[1])])
    sh.prepare(walk)
    sh.prepare(road)
    def lift(a,b):
        if sh.intersects_xy(walk,a,b):return levels(a,b)[1]
        if sh.intersects_xy(road,a,b):return levels(a,b)[0]
        return 0.
    return lift

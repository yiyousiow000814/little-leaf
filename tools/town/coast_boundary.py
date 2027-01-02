"""Transition across the six metre survey overhang at two edges of the preview."""
import csv
import numpy as np
from scipy.spatial import Delaunay
from mesh import Frame

def extend(folder,topo):
    x,y,X,Y=topo.bounds
    with (folder/'野树.csv').open(encoding='utf-8-sig') as file:
        survey=list(csv.DictReader(file))
    for side in (0,1):
        low,high,edge=(y,Y,X) if side==0 else (x,X,Y)
        def point(i,d):
            return (edge+d,i) if side==0 else (i,edge+d)
        samples={point(i,d) for i in range(low,high+1) for d in (0,3,7,10)}
        values={p:v for p,v in zip(sorted(samples),topo.ground(*np.array(sorted(samples)).T))}
        for tree in survey:
            a,b=float(tree['x']),float(tree['y'])
            if (a,b)[side]<=edge:continue
            z=float(tree['地面海拔'])
            values[a,b]=z
            for i in (-1,1):
                for j in (-1,1):
                    values[a+.41*i,b+.41*j]=z-.018
        points=np.array(list(values))
        f=Frame(key='Paint')
        for face in Delaunay(points).simplices:
            corners=[(*points[i],values[tuple(points[i])]) for i in face]
            height=sum(p[2] for p in corners)/3
            f.tri(*corners,'eed4a4' if height<1.03 else 'a7ba72')

def fishponds(topo):
    """Flat individual bowls with coping and a retaining edge on the downhill side."""
    import shapely as sh
    from mesh import shade
    from math import sin
    water=Frame(key='Water')
    stone=Frame(key='Stone')
    stats=[]
    for g in topo.garden_pools:
        x,y=g.centroid.coords[0]
        coords=sh.get_coordinates(g.segmentize(.52).exterior)
        bed=topo.ground(*coords.T)
        H=round(max(topo.ground(x,y)+.37,np.percentile(bed,65)+.035),3)
        bounds=sh.get_coordinates(g.buffer(1.7))
        stats.append([round(x,2),round(y,2),H,round(float(np.ptp(topo.water(*bounds.T))),3)])
        water.flat(g,H,'63a7a2')
        for i,(a,b) in enumerate(zip(coords,coords[1:])):
            d=b-a
            if np.linalg.norm(d)<.002:continue
            r=d/np.linalg.norm(d)
            n=np.array([r[1],-r[0]])*(1 if g.exterior.is_ccw else -1)
            mid=(a+b)/2
            low=min(bed[i],bed[i+1],topo.ground(*(mid+n*.34)))-.45
            q=stone.sub(*mid,0.,np.arctan2(d[1],d[0]))
            height=H+.135
            q.b(0,0,(height+low)*.5,np.linalg.norm(d)+.108,.31,height-low,shade('a79883',1+.043*sin(i)))
            q.b(0,0,height+.042,np.linalg.norm(d)+.067,.41,.104,shade('dbc99e',1+.033*sin(i*2.44)))
    # Anchor the pine beside the highest retaining edge with a stone planting pocket.
    x,y=6811.3,11416.6
    h=topo.z(x,y)
    f=Frame(x,y,h,0.,'Stone')
    f.rod((0,0,-3.35),(0,0,-.11),.92,'a4957b',.71,15)
    f.rod((0,0,-.15),(0,0,-.047),.718,'c6b395',.72,15)
    f.sub(0,0,key='Paint').rod((0,0,-.05),(0,0,-.015),.63,'988060',n=15)
    return stats
